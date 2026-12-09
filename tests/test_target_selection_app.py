"""Hardware-free tests for the Phase 2 target-selection app.

No camera, window or git is used: OpenCV GUI calls, the Camera class and git are faked, and every
session file is synthetic and written to a temporary repository root. Every run's file is checked
for schema-exact records and scanned for identifiers. A module-level check makes sure no file is
added to, removed from or changed in the real data/sessions folder (only names and sizes are
compared; no content is read).
"""

import errno
import getpass
import hashlib
import io
import json
import os
import re
import socket
import tempfile
import threading
import unittest
import uuid
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

import cv2

from src import target_selection as app
from src.detection.result import ModelLoadError
from src.detection.target import TargetChoice, format_target
from src.detection.worker import BackgroundDetection
from src.session import event_log, schema, summary
from src.ui import overlay
from src.vision.camera import CameraNotFoundError, CameraOpenError, CameraReadError
from tests.fakes import (
    ESC,
    F,
    FakeCamera,
    FakeClock,
    FakeDetectionRunner,
    FakeDetector,
    FakeGitRunner,
    FakeGui,
    FaultyWriter,
    LockedClock,
    Q,
    f,
    make_detection,
    synthetic_model_spec,
)

REAL_SESSIONS = Path(__file__).resolve().parents[1] / "data" / "sessions"
SECRET = "Fake Person Camera"
_real_snapshot = None


def _snapshot():
    if not REAL_SESSIONS.exists():
        return None
    return {entry.name: (entry.stat().st_size, entry.stat().st_mtime_ns) for entry in os.scandir(REAL_SESSIONS)}


def setUpModule():
    global _real_snapshot
    _real_snapshot = _snapshot()


def tearDownModule():
    if _snapshot() != _real_snapshot:
        raise AssertionError("tests modified the real data/sessions folder")


def _forbidden_texts(root: Path) -> list[str]:
    texts = [str(Path.home()), "/Users/", SECRET, str(root)]
    for value in (socket.gethostname(), getpass.getuser()):
        if len(value) >= 4 and not all(c in "0123456789abcdef" for c in value.lower()):
            texts.append(value)
    return texts


@dataclass
class Run:
    code: int | None
    out: str
    err: str
    root: Path
    camera: FakeCamera | None
    git: FakeGitRunner
    gui: FakeGui
    files: list = field(default_factory=list)

    @property
    def raw(self) -> bytes:
        return self.files[0].read_bytes() if self.files else b""

    @property
    def records(self) -> list:
        return [json.loads(line) for line in self.raw.split(b"\n") if line.endswith(b"}")]

    def of(self, rtype):
        return [r for r in self.records if r["type"] == rtype]


class AppTestCase(unittest.TestCase):
    def run_app(self, argv=(), *, keys=(Q,), visible=(), git=None, with_git=True, camera=None, gui=None,
                clock=None, patches=(), expect_exception=None, setup_root=None, seams=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name) / "repo"
        root.mkdir()
        if with_git:
            (root / ".git").mkdir()
        if setup_root is not None:
            setup_root(root)
        seams = dict(seams or {})
        clock = clock or FakeClock(step=0.0001)
        FakeCamera.setup(clock, **(camera or {}))
        gui = gui or FakeGui(keys=keys, visible=visible, clock=clock, wait_cost_s=0.001)
        git = git or FakeGitRunner()
        base, start = datetime(2026, 11, 23, 4, 0, 0, tzinfo=timezone.utc), clock.now

        def wall_clock():  # synthetic wall clock that follows the fake monotonic clock
            return (base + timedelta(seconds=clock.now - start)).replace(microsecond=0)

        out, err = io.StringIO(), io.StringIO()
        code = None
        with gui.patch(), mock.patch.object(app, "Camera", FakeCamera), redirect_stdout(out), redirect_stderr(err):
            started = [patcher.start() for patcher in patches]
            try:
                if expect_exception is not None:
                    with self.assertRaises(expect_exception):
                        app.main(list(argv), repo_root=root, clock=clock, wall_clock=wall_clock, git_runner=git, **seams)
                else:
                    code = app.main(list(argv), repo_root=root, clock=clock, wall_clock=wall_clock, git_runner=git, **seams)
            finally:
                for patcher in patches[: len(started)]:
                    patcher.stop()
        sessions = root / "data" / "sessions"
        files = sorted(sessions.glob("*.jsonl")) if sessions.exists() else []
        run = Run(code, out.getvalue(), err.getvalue(), root, FakeCamera.last, git, gui, files)
        self.check_file(run)
        return run

    def check_file(self, run):
        """Applied to every run: exact field sets per record type and no identifiers in the bytes.

        Detector-off files must match the Phase 2 field sets exactly; detector-on files may also
        carry the optional Phase 3 fields (and nothing else).
        """
        for text in _forbidden_texts(run.root):
            self.assertNotIn(text.encode(), run.raw, f"identifier leaked: {text!r}")
        detector_on = bool(run.records) and "detector" in run.records[0]
        for record in run.records:
            expected = set(schema.REQUIRED_FIELDS[record["type"]]) | schema.RESERVED_KEYS
            if detector_on:
                optional = set(schema.OPTIONAL_FIELDS.get(record["type"], {}))
                self.assertTrue(expected <= set(record) <= expected | optional, record["type"])
            else:
                self.assertEqual(set(record), expected, record["type"])

    def assert_complete(self, run, *, no_warnings=True):
        report = summary.read_session(run.files[0])
        self.assertEqual(report.status, "complete", report.issues)
        if no_warnings:
            self.assertEqual(report.issues, [])
        return report


class SelectionLoggingTests(AppTestCase):
    def test_accepted_f_is_logged_committed_then_frame(self):
        run = self.run_app(keys=[-1, F, -1, -1, Q])
        self.assertEqual(run.code, app.EXIT_OK)
        report = self.assert_complete(run)
        types = [r["type"] for r in run.records]
        i = types.index("focus_key")
        self.assertEqual(types[i:i + 3], ["focus_key", "selection_commit", "frame"])
        key, commit, frame = run.records[i:i + 3]
        self.assertTrue(key["accepted"])
        self.assertEqual((key["selection_index"], commit["selection_index"]), (1, 1))
        self.assertEqual(key["frame_index"], frame["frame_index"])
        self.assertEqual(key["frame_index"], 2)
        self.assertEqual(key["roi_box_px"], [27, 19, 37, 29])
        # t_key is the clock reading right after the waitKeyEx call that returned F (rank 0: the
        # frame's own t_poll), and the logged latency is exactly t_commit_s - t_key_s.
        self.assertEqual(key["t_key_s"], frame["t_poll_s"])
        self.assertAlmostEqual(commit["system_latency_s"], commit["t_commit_s"] - key["t_key_s"], places=12)
        # The fake clock advances 0.1 ms per reading: exactly two readings (the focus_key write
        # time and t_commit) happen between t_key and t_commit, so only one write lies in between.
        self.assertAlmostEqual(commit["system_latency_s"], 0.0002, places=9)
        self.assertEqual(report.records[-1]["type"], "session_end")

    def test_poll_timestamps_follow_the_key_pass(self):
        a = ord("a")
        run = self.run_app(keys=[a, a, -1, F, -1, Q])
        frames, key = run.of("frame"), run.of("focus_key")[0]
        self.assertEqual(key["frame_index"], 2)
        # Frame 1's pass made three waitKeyEx calls (a, a, -1); t_prev_poll is after the last one.
        self.assertGreater(key["t_prev_poll_s"], frames[0]["t_poll_s"] + 2 * 0.001)
        self.assertLess(key["t_prev_poll_s"], frames[1]["t_read_start_s"])
        end = run.of("session_end")[0]
        self.assertEqual(end["t_first_poll_s"], frames[0]["t_poll_s"])
        self.assertEqual(end["t_last_poll_s"], frames[-1]["t_poll_s"])  # Q ended the last pass at rank 0

    def test_held_key_gives_one_selection_and_logs_every_raw_event(self):
        keys = []
        for _ in range(60):  # one auto-repeat event per frame (~35 ms apart), then the pass ends
            keys += [f, -1]
        run = self.run_app(keys=keys + [Q])
        end = run.of("session_end")[0]
        self.assertEqual((end["focus_key_events"], end["accepted_selections"], end["rejected_focus_key_events"]), (60, 1, 59))
        self.assertEqual(len(run.of("focus_key")), 60)
        self.assertTrue(all(r["reject_reason"] == "refractory" for r in run.of("focus_key")[1:]))
        self.assert_complete(run)

    def test_queued_keys_are_handled_in_the_same_iteration(self):
        run = self.run_app(["--refractory-ms", "0"], keys=[F, F, Q])
        keys = run.of("focus_key")
        self.assertEqual([k["poll_rank"] for k in keys], [0, 1])
        self.assertEqual({k["frame_index"] for k in keys}, {1})
        self.assertTrue(all(k["accepted"] for k in keys))
        self.assertEqual(run.of("session_end")[0]["reason"], "quit_key")
        self.assertEqual(len(run.of("frame")), 1)

    def test_key_pass_is_capped_at_eight_keys(self):
        run = self.run_app(["--refractory-ms", "0"], keys=[F] * 10 + [-1, Q])
        ranks = [(k["frame_index"], k["poll_rank"]) for k in run.of("focus_key")]
        self.assertEqual(ranks, [(1, r) for r in range(8)] + [(2, 0), (2, 1)])
        self.assertEqual(app.MAX_KEYS_PER_POLL, 8)

    def test_other_key_codes_are_counted_never_stored(self):
        run = self.run_app(keys=[ord("a"), -1, ord("1"), -1, ord(" "), -1, 0x171, -1, Q])
        self.assertEqual(run.of("focus_key"), [])
        self.assertEqual(run.of("session_end")[0]["other_key_events"], 4)
        for code in (ord("a"), ord("1"), ord(" "), 0x171):
            self.assertNotIn(f":{code},".encode(), run.raw.replace(b'"phase":2,', b""))

    def test_quit_keys(self):
        for key in (Q, ord("Q"), ESC):
            with self.subTest(key=key):
                run = self.run_app(keys=[-1, key])
                self.assertEqual(run.code, app.EXIT_OK)
                self.assertEqual(run.of("session_end")[0]["reason"], "quit_key")

    def test_failed_read_attempts_are_logged(self):
        run = self.run_app(keys=[-1, -1, -1, Q], camera={"events": {2: ("fail", 3), 4: ("fail", 2)}})
        self.assertEqual([r["failed_read_attempts_total"] for r in run.of("frame")], [0, 3, 3, 5])
        self.assertEqual(run.of("session_end")[0]["failed_read_attempts_total"], 5)


class FeedbackTests(AppTestCase):
    def highlighted(self, run):
        return [r["highlighted"] for r in run.of("frame")]

    def test_frame_after_an_accepted_f_is_highlighted(self):
        run = self.run_app(keys=[-1, F, -1, -1] + [-1] * 20 + [Q])
        flags = self.highlighted(run)
        self.assertEqual(flags[:2], [False, False])
        self.assertTrue(flags[2])
        self.assertFalse(flags[-1])  # the 0.4 s feedback ended

    def test_camera_stall_still_shows_one_highlighted_frame(self):
        run = self.run_app(keys=[F, -1, -1, Q], camera={"events": {2: ("stall", 1.0)}})
        self.assertTrue(self.highlighted(run)[1])

    def test_new_acceptance_extends_the_highlight(self):
        keys = [F, -1] + [-1] * 9 + [F, -1] + [-1] * 25 + [Q]  # second F ~0.35 s after the first
        run = self.run_app(["--refractory-ms", "0"], keys=keys)
        second_t_key = run.of("focus_key")[1]["t_key_s"]
        frames = [r for r in run.of("frame") if r["frame_index"] > run.of("focus_key")[0]["frame_index"]]
        inside = [r["highlighted"] for r in frames if r["t_read_end_s"] < second_t_key + app.FEEDBACK_S]
        after = [r["highlighted"] for r in frames if r["t_read_end_s"] >= second_t_key + app.FEEDBACK_S]
        first_window_end = run.of("focus_key")[0]["t_key_s"] + app.FEEDBACK_S
        self.assertTrue(any(r["t_read_end_s"] > first_window_end and r["highlighted"] for r in frames))
        self.assertTrue(all(inside))
        self.assertFalse(after[0])

    def test_status_label_shows_count_and_logging_state(self):
        for argv, state in (([], "on"), (["--no-log"], "off")):
            with self.subTest(state=state):
                spy = mock.Mock(wraps=overlay.draw_hud)
                with mock.patch.object(app, "draw_hud", spy):
                    self.run_app(argv, keys=[-1, F, -1, Q])
                statuses = [c.kwargs["status"] for c in spy.call_args_list]
                self.assertEqual(statuses[0], f"Selections: 0 | Log: {state}")
                self.assertEqual(statuses[-1], f"Selections: 1 | Log: {state}")


class GeometryTests(AppTestCase):
    def test_session_start_describes_the_reticle(self):
        run = self.run_app(["--lighting", "typical"], keys=[Q], camera={"size": (640, 480)})
        start = run.records[0]
        self.assertEqual(start["reticle"]["roi_box_px"], [272, 192, 368, 288])
        self.assertEqual(start["camera"]["delivered_resolution"], [640, 480])
        self.assertEqual(start["config"]["lighting"], "typical")
        self.assertEqual(start["config"]["refractory_s"], 0.5)

    def test_frame_size_change_writes_a_reticle_record(self):
        run = self.run_app(keys=[-1, -1, F, Q], camera={"size": (64, 48), "events": {3: ("size", (640, 480))}})
        reticle = run.of("reticle")
        self.assertEqual(len(reticle), 1)
        self.assertEqual(reticle[0]["frame_index"], 3)
        self.assertEqual(run.of("focus_key")[0]["frame_size_px"], [640, 480])
        self.assert_complete(run)


class SessionStartTests(AppTestCase):
    def test_exact_nested_keys_and_values(self):
        run = self.run_app(keys=[Q])
        start = run.records[0]
        self.assertEqual(set(start["config"]), {
            "camera_index", "requested_resolution", "refractory_s", "refractory_rule", "feedback_s",
            "wait_key_delay_ms", "max_keys_per_poll", "roi_fraction", "lighting", "logging",
        })
        self.assertEqual(set(start["camera"]), {"backend", "delivered_resolution"})
        self.assertEqual(start["protocol"], {"research_plan_version": schema.RESEARCH_PLAN_VERSION, "protocol_id": None, "protocol_version": None})
        self.assertRegex(start["session_id"], r"^[0-9a-f]{32}$")
        self.assertEqual(uuid.UUID(start["session_id"]).version, 4)  # random; uuid1 would embed a MAC address
        self.assertEqual(start["focus_keys"], [70, 102])
        self.assertFalse(any(start["privacy"].values()))
        self.assertEqual(start["definitions"], schema.DEFINITIONS)


class ExitPathTests(AppTestCase):
    def test_window_closed(self):
        run = self.run_app(keys=[], visible=[1.0, 1.0, 0.0])
        self.assertEqual(run.code, app.EXIT_OK)
        self.assertEqual(run.of("session_end")[0]["reason"], "window_closed")
        self.assert_complete(run)

    def test_gui_errors_keep_counts_consistent(self):
        cases = {
            "named_window": FakeGui(named_window_error=cv2.error(f"no display for {SECRET}")),
            "imshow": FakeGui(imshow_error=cv2.error(f"boom {SECRET} /Users/x")),
            "first_poll": FakeGui(keys=[-1, -1], wait_error_at=3),
            "drain_call": FakeGui(keys=[-1, ord("a")], wait_error_at=3),
        }
        for name, gui in cases.items():
            with self.subTest(case=name):
                run = self.run_app(gui=gui)
                self.assertEqual(run.code, app.EXIT_GUI_ERROR)
                end = run.of("session_end")[0]
                self.assertEqual((end["reason"], end["error_class"]), ("gui_error", "GuiError"))
                self.assertEqual(run.camera.release_count, 1)
                if name != "named_window":  # a window existed, so it must be closed
                    self.assertGreaterEqual(run.gui.destroyed, 1)
                self.assert_complete(run)  # no count-mismatch warning: aborted frames are not counted

    def test_lost_camera(self):
        run = self.run_app(keys=[-1] * 10, camera={"events": {3: CameraReadError(f"lost: {SECRET} at /Users/x")}})
        self.assertEqual(run.code, app.EXIT_CAMERA_ERROR)
        end = run.of("session_end")[0]
        self.assertEqual((end["reason"], end["error_class"], end["exit_code"]), ("camera_error", "CameraReadError", 4))
        self.assertIn("Camera released.", run.out)
        self.assert_complete(run)

    def test_ctrl_c_during_the_session(self):
        for where, kwargs in (("read", {"camera": {"events": {2: KeyboardInterrupt()}}}),
                              ("drawing", {"patches": [mock.patch.object(app, "draw_reticle", side_effect=[None, KeyboardInterrupt()])]})):
            with self.subTest(where=where):
                run = self.run_app(keys=[-1] * 10, **kwargs)
                self.assertEqual(run.code, app.EXIT_INTERRUPTED)
                self.assertEqual(run.of("session_end")[0]["reason"], "interrupted")
                self.assertEqual(run.camera.release_count, 1)
                self.assert_complete(run)

    def test_second_ctrl_c_while_releasing_still_finishes_the_log(self):
        run = self.run_app(keys=[-1, Q], camera={"release_error": KeyboardInterrupt()})
        self.assertEqual(run.code, app.EXIT_INTERRUPTED)
        self.assertNotIn("Camera released.", run.out)
        self.assertIn("To delete this session: rm data/sessions/", run.out)
        self.assertEqual(run.of("session_end")[0]["reason"], "quit_key")
        self.assert_complete(run)

    def test_failed_release_is_not_reported_as_released(self):
        run = self.run_app(keys=[-1, Q], camera={"release_error": RuntimeError(SECRET)})
        self.assertEqual(run.code, app.EXIT_OK)
        self.assertIn("[camera warning]", run.err)
        self.assertNotIn("Camera released.", run.out)
        self.assertNotIn(SECRET, run.err)

    def test_ctrl_c_during_preflight(self):
        git = FakeGitRunner(error=KeyboardInterrupt())
        run = self.run_app(git=git)
        self.assertEqual(run.code, app.EXIT_INTERRUPTED)
        self.assertIsNone(run.camera)

    def test_unexpected_error_is_logged_then_reraised(self):
        run = self.run_app(keys=[-1] * 10, camera={"events": {2: ValueError(f"bug near {SECRET}")}}, expect_exception=ValueError)
        end = run.of("session_end")[0]
        self.assertEqual((end["reason"], end["error_class"], end["exit_code"]), ("unexpected_error", "ValueError", 1))
        self.assertEqual(run.camera.release_count, 1)

    def test_camera_open_failure_leaves_no_file(self):
        run = self.run_app(camera={"open_error": CameraNotFoundError(f"No camera found at index 0. Cameras available: 1: {SECRET}.")})
        self.assertEqual(run.code, app.EXIT_CAMERA_ERROR)
        self.assertEqual(run.files, [])
        self.assertNotIn("Camera released.", run.out)

    def _faulty_create(self, *, fail_at=None, fsync=None):
        real_create = event_log.SessionLog.create.__func__

        def create(cls, directory, **kwargs):
            kwargs["writer"] = FaultyWriter(fail_at=fail_at)
            if fsync is not None:
                kwargs["fsync"] = fsync
            return real_create(cls, directory, **kwargs)

        return mock.patch.object(event_log.SessionLog, "create", classmethod(create))

    def test_disk_full_mid_session(self):
        run = self.run_app(keys=[-1] * 20, patches=[self._faulty_create(fail_at=5)])
        self.assertEqual(run.code, app.EXIT_SESSION_LOG_ERROR)
        self.assertEqual(run.camera.release_count, 1)
        self.assertGreaterEqual(run.gui.destroyed, 1)
        self.assertIn("ENOSPC", run.err)
        self.assertNotIn("/Users/someone", run.err)
        report = summary.read_session(run.files[0])
        self.assertEqual(report.status, "incomplete")
        self.assertEqual(len(report.records), 4)

    def test_camera_error_keeps_its_exit_code_when_the_end_record_fails(self):
        closed = []
        real_close = event_log.SessionLog.close

        def spy_close(log):
            closed.append(log.display_path)
            return real_close(log)

        camera = {"events": {3: CameraReadError("lost")}}
        patches = [self._faulty_create(fail_at=4), mock.patch.object(event_log.SessionLog, "close", spy_close)]
        run = self.run_app(keys=[-1] * 10, camera=camera, patches=patches)
        self.assertEqual(run.code, app.EXIT_CAMERA_ERROR)
        self.assertIn("[log error] secondary", run.err)
        self.assertEqual(len(closed), 1)  # the file is closed even though session_end failed

    def test_session_start_write_failure_prints_the_delete_command(self):
        run = self.run_app(patches=[self._faulty_create(fail_at=1)])
        self.assertEqual(run.code, app.EXIT_SESSION_LOG_ERROR)
        self.assertEqual(run.camera.release_count, 1)
        self.assertIn("rm data/sessions/session_", run.err)
        self.assertNotIn("Traceback", run.err)

    def test_session_file_cannot_be_created(self):
        def refuse(*args, **kwargs):
            raise PermissionError(errno.EACCES, "Permission denied", f"/Users/x/{SECRET}")

        run = self.run_app(patches=[mock.patch.object(event_log.os, "open", refuse)])
        self.assertEqual(run.code, app.EXIT_SESSION_LOG_ERROR)
        self.assertEqual(run.camera.release_count, 1)
        self.assertIn("EACCES", run.err)
        self.assertNotIn(SECRET, run.err)
        self.assertEqual(run.files, [])

    def test_final_sync_failure_exits_5(self):
        def failing_sync(fd):
            raise OSError(errno.EIO, "I/O error")

        run = self.run_app(keys=[-1, Q], patches=[self._faulty_create(fsync=failing_sync)])
        self.assertEqual(run.code, app.EXIT_SESSION_LOG_ERROR)
        self.assertIn("EIO", run.err)
        self.assertEqual(run.of("session_end")[0]["exit_code"], 0)  # decided before the sync (see definitions)


class PreflightTests(AppTestCase):
    def test_not_ignored_or_unknown_refuses_before_the_camera(self):
        for git in (FakeGitRunner(ignored=False), FakeGitRunner(ignored=None), FakeGitRunner(error=FileNotFoundError("git"))):
            with self.subTest(git=git.ignored):
                run = self.run_app(git=git)
                self.assertEqual(run.code, app.EXIT_SESSION_LOG_ERROR)
                self.assertIsNone(run.camera)
                self.assertFalse((run.root / "data").exists())

    def test_symlinked_sessions_folder_refuses(self):
        outside = tempfile.TemporaryDirectory()
        self.addCleanup(outside.cleanup)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "data").mkdir()
        os.symlink(outside.name, root / "data" / "sessions")
        FakeCamera.setup(FakeClock())
        with FakeGui(keys=[Q]).patch(), mock.patch.object(app, "Camera", FakeCamera), \
                redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            code = app.main([], repo_root=root, clock=FakeClock(), git_runner=FakeGitRunner())
        self.assertEqual(code, app.EXIT_SESSION_LOG_ERROR)
        self.assertIsNone(FakeCamera.last)
        self.assertEqual(os.listdir(outside.name), [])

    def test_without_git_folder_logging_proceeds(self):
        run = self.run_app(with_git=False, keys=[Q])
        self.assertEqual(run.code, app.EXIT_OK)
        self.assertEqual(len(run.files), 1)
        self.assertFalse(any(call[0][2] == "check-ignore" for call in run.git.calls))

    def test_no_log_writes_nothing_and_runs_no_git(self):
        run = self.run_app(["--no-log"], keys=[-1, F, Q])
        self.assertEqual(run.code, app.EXIT_OK)
        self.assertEqual(run.git.calls, [])
        self.assertFalse((run.root / "data").exists())
        self.assertIn("Logging OFF", run.out)
        self.assertIn("Selections: 1 accepted", run.out)

    def test_logging_notice_lists_the_wall_clock(self):
        run = self.run_app(keys=[Q])
        self.assertIn("UTC start and end time", run.out)
        self.assertIn("not written: images", run.out.lower())


class PrivacyTests(AppTestCase):
    def test_every_time_is_relative_to_the_session_start(self):
        run = self.run_app(keys=[-1, F, -1, F, Q])  # the fake clock starts at 1e6 s
        for record in run.records:
            for name, value in record.items():
                if name.endswith("_s") and isinstance(value, float):
                    self.assertLess(value, 1e3, name)


class CliTests(unittest.TestCase):
    def parse(self, argv):
        with redirect_stderr(io.StringIO()):
            return app.parse_args(argv)

    def test_defaults(self):
        args = self.parse([])
        self.assertEqual((args.camera_index, args.refractory_ms, args.lighting, args.no_log), (0, 500, "unspecified", False))

    def test_valid_values(self):
        args = self.parse(["--refractory-ms", "0", "--lighting", "dim", "--width", "640", "--height", "480"])
        self.assertEqual((args.refractory_ms, args.lighting, args.width, args.height), (0, "dim", 640, 480))

    def test_invalid_values(self):
        for argv in (["--refractory-ms", "-1"], ["--refractory-ms", "5001"], ["--width", "640"],
                     ["--lighting", "sunny"], ["--participant", "P01"], ["--camera-index", "-1"]):
            with self.subTest(argv=argv), self.assertRaises(SystemExit):
                self.parse(argv)

    def test_exit_codes_are_distinct(self):
        codes = {app.EXIT_OK, app.EXIT_UNEXPECTED, 2, app.EXIT_GUI_ERROR, app.EXIT_CAMERA_ERROR,
                 app.EXIT_SESSION_LOG_ERROR, app.EXIT_DETECTOR_ERROR, app.EXIT_INTERRUPTED}
        self.assertEqual(len(codes), 8)



# -- Phase 3: detector off stays pixel-identical; detector on through the main() seams -----------
# SHA-256 over the concatenated per-frame SHA-256 hex digests of every frame passed to imshow, recorded
# from the Phase 2 code BEFORE any Phase 3 edit (320x240 fake camera, keys [-1] * 5 + [F] + [-1] * 20 + [Q],
# FakeClock(step=0.0001), waitKeyEx cost 1 ms; opencv-python 5.1.0.95, numpy 2.5.5).
PHASE2_RUN_DIGESTS = {
    ("--no-log",): "ba37fe53d802a38b21ac76ffc865155cb938c9d5c94c8419cf47e34a0497a327",
    (): "e71636f914f276c0ff6461a6aec35131ddde4b382897d5953f69e12d5d553699",
}
# SHA-256 of the stdout of a detector-off run (keys [-1, F, -1, Q], defaults of run_app; the random part of the
# session file name replaced by "<id>"), recorded by running the Phase 2 code of the last commit (HEAD 6f07b27).
PHASE2_STDOUT_DIGESTS = {
    ("--no-log",): "fc47d0bc52a8611edc4aeab6ef67b69810c7ec7d10bd608cfb32aa61ae6c98f7",
    (): "ba62af23a495064e8fd571fdab2e6ca8742a312336dc6097c373b6014812e24e",
}
# The fields of session_start.detector approved in the Phase 3 spec v2, section 7.
APPROVED_DETECTOR_FIELDS = {
    "model_name", "model_file", "model_sha256", "model_size_bytes", "model_source_url", "model_license",
    "runtime", "engine", "backend", "target", "num_threads", "input_size_px", "preprocessing", "postprocessing",
    "score_threshold", "candidate_floor", "pre_nms_top_k", "nms_iou_threshold", "max_detections",
    "class_count", "class_list_sha256", "excluded_classes", "target_rule", "max_result_age_s", "scheduling",
    "warmup_duration_s", "definitions", "privacy",
}

MODEL_DATA = b"synthetic bytes standing in for a model file; this is not a model"
MODEL_SPEC = synthetic_model_spec(MODEL_DATA)
MODEL_ARG = f"models/{MODEL_SPEC.file_name}"
CUP_AT_CENTER = make_detection("cup", (20, 10, 44, 40), 0.9)  # 64x48 frame: centre (32, 24), ROI (27, 19, 37, 29)
TEXTS = {"none_at_center": "Object: none", "no_result_yet": "Object: --", "stale_result": "Object: -- (stale)"}


class CapturingGui(FakeGui):
    """FakeGui that keeps the SHA-256 of every frame passed to imshow (never the frame)."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.hashes = []

    def imshow(self, name, frame):
        super().imshow(name, frame)
        self.hashes.append(hashlib.sha256(frame.tobytes()).hexdigest())


def install_model(data=MODEL_DATA, name=MODEL_SPEC.file_name, *, link=False):
    def setup(root):
        models = root / "models"
        models.mkdir()
        if link:
            (root / "elsewhere.bin").write_bytes(data)
            os.symlink(root / "elsewhere.bin", models / name)
        else:
            (models / name).write_bytes(data)
    return setup


class InterruptedCloseRunner(FakeDetectionRunner):
    """Stops like FakeDetectionRunner, then raises KeyboardInterrupt: a Ctrl+C while close() joins the worker."""

    def close(self, timeout_s: float = 5.0) -> bool:
        super().close(timeout_s)
        raise KeyboardInterrupt


class FailDuringCloseRunner(FakeDetectionRunner):
    """Stops like FakeDetectionRunner, then stores a failure: an in-flight inference that fails during the final join."""

    def close(self, timeout_s: float = 5.0) -> bool:
        result = super().close(timeout_s)
        self.error = ValueError("synthetic failure during the final stop")
        return result


def drawn_text(commit):
    if commit["target_status"] == "target":
        return f"Object: {commit['target']['label']}"
    return TEXTS[commit["target_status"]]


class DetectorOffRegressionTests(AppTestCase):
    def test_frames_are_pixel_identical_to_phase2(self):
        for argv, expected in PHASE2_RUN_DIGESTS.items():
            with self.subTest(argv=argv):
                clock = FakeClock(step=0.0001)
                gui = CapturingGui(keys=[-1] * 5 + [F] + [-1] * 20 + [Q], clock=clock, wait_cost_s=0.001)
                spy = mock.Mock(wraps=overlay.draw_target_label)
                with mock.patch.object(app, "draw_target_label", spy):
                    run = self.run_app(list(argv), gui=gui, clock=clock, camera={"size": (320, 240)})
                self.assertEqual(run.code, app.EXIT_OK)
                self.assertEqual(hashlib.sha256("".join(gui.hashes).encode()).hexdigest(), expected)
                spy.assert_not_called()

    def test_file_has_no_phase3_additions(self):
        run = self.run_app(keys=[-1, F, -1, Q])
        start = run.records[0]
        self.assertEqual(start["phase"], 2)
        self.assertNotIn("detector", start)
        self.assertEqual(run.of("detection"), [])
        self.assertNotIn("detection_results", run.of("session_end")[0])
        self.assertEqual(set(run.of("selection_commit")[0]) - schema.RESERVED_KEYS,
                         {"selection_index", "t_commit_s", "system_latency_s"})

    def test_console_output_is_unchanged_from_phase2(self):
        for argv, expected in PHASE2_STDOUT_DIGESTS.items():
            with self.subTest(argv=argv):
                run = self.run_app(list(argv), keys=[-1, F, -1, Q])
                self.assertEqual(run.code, app.EXIT_OK)
                for text in ("Object detector ON", "Detector:", "Detector ready", "Logging is OFF, so no detector"):
                    self.assertNotIn(text, run.out)
                self.assertNotIn("detector", run.out.lower() + run.err.lower())
                out = re.sub(r"session_\d{8}T\d{6}Z_[0-9a-f]{6}", "session_<id>", run.out)
                self.assertEqual(hashlib.sha256(out.encode()).hexdigest(), expected)


class DetectorAppTestCase(AppTestCase):
    def run_detector(self, argv=(), *, outputs=None, spec=MODEL_SPEC, detector=None, setup_root=None,
                     factory_error=None, runner_factory=None, runner_options=None, model_arg=MODEL_ARG, **kwargs):
        self.runners, self.factory_calls = [], []

        def detector_factory(model_spec, data):
            self.factory_calls.append((model_spec, data))
            if factory_error is not None:
                raise factory_error
            return detector or FakeDetector(list(outputs if outputs is not None else [(CUP_AT_CENTER,)] * 300))

        seams = {
            "models": {spec.file_name: spec},
            "detector_factory": detector_factory,
            "runner_factory": runner_factory or FakeDetectionRunner.factory(self.runners, **(runner_options or {})),
        }
        return self.run_app(["--model", model_arg, *argv], setup_root=setup_root or install_model(), seams=seams, **kwargs)

    def commits(self, run):
        return run.of("selection_commit")


class DetectorSessionTests(DetectorAppTestCase):
    def test_file_is_complete_with_exact_keys(self):
        run = self.run_detector(keys=[-1, -1, -1, F, -1, -1, Q])
        self.assertEqual(run.code, app.EXIT_OK)
        self.assert_complete(run)
        start = run.records[0]
        self.assertEqual(start["phase"], 3)
        detector = start["detector"]
        self.assertEqual(set(detector), set(schema.DETECTOR_FIELDS))
        self.assertEqual(detector["privacy"], schema.DETECTOR_PRIVACY)
        self.assertEqual(detector["definitions"], schema.DETECTOR_DEFINITIONS)
        self.assertEqual(detector["model_file"], MODEL_SPEC.file_name)
        self.assertEqual((detector["model_sha256"], detector["model_size_bytes"]), (MODEL_SPEC.sha256, len(MODEL_DATA)))
        self.assertEqual((detector["runtime"], detector["scheduling"]), ("fake_detector", FakeDetectionRunner.SCHEDULING))
        self.assertEqual((detector["class_count"], detector["excluded_classes"]), (80, ["person"]))
        self.assertEqual(set(detector), APPROVED_DETECTOR_FIELDS)
        self.assertIn(app.DETECTOR_LOGGING_NOTICE, run.out)
        self.assertIn(f"Detector: {len(run.of('detection'))} completed inferences were picked up and logged.", run.out)
        self.assertEqual(set(start["config"]), {
            "camera_index", "requested_resolution", "refractory_s", "refractory_rule", "feedback_s",
            "wait_key_delay_ms", "max_keys_per_poll", "roi_fraction", "lighting", "logging",
        })
        self.assertFalse(any(start["privacy"].values()))
        detections = run.of("detection")
        for record in detections:
            self.assertEqual(set(record), set(schema.REQUIRED_FIELDS["detection"]) | schema.RESERVED_KEYS)
        self.assertEqual([d["inference_index"] for d in detections], list(range(1, len(detections) + 1)))
        self.assertTrue(all(d["shown_from_frame_index"] == d["frame_index"] + 1 for d in detections))
        self.assertTrue(all(d["n_detections"] == 1 for d in detections))
        (commit,) = self.commits(run)
        self.assertTrue(set(schema.SELECTION_TARGET_FIELDS) <= set(commit))
        self.assertGreater(len(detections), 0)
        self.assertEqual(run.of("session_end")[0]["detection_results"], len(detections))
        self.assertEqual(len(self.runners), 1)
        self.assertEqual(self.runners[0].close_calls, 1)
        self.assertEqual(len(self.factory_calls), 1)
        self.assertEqual(self.factory_calls[0][1], MODEL_DATA)  # the detector gets exactly the verified bytes

    def test_detector_block_fields_are_exactly_the_approved_ones(self):
        self.assertEqual(set(schema.DETECTOR_FIELDS), APPROVED_DETECTOR_FIELDS)
        self.assertIn("not queried from OpenCV", schema.DETECTOR_DEFINITIONS["engine_backend_target"])

    def test_the_detector_gets_the_frame_before_anything_is_drawn_on_it(self):
        detector = FakeDetector([(CUP_AT_CENTER,)] * 50)
        run = self.run_detector(keys=[-1] * 6 + [Q], detector=detector)
        self.assertEqual(run.code, app.EXIT_OK)
        self.assertGreater(detector.calls, 0)
        self.assertEqual(detector.frame_sums, [0] * detector.calls)  # FakeCamera frames are all zeros

    def test_logged_target_equals_the_label_drawn_on_the_same_frame(self):
        outputs = [(CUP_AT_CENTER,)] * 10 + [()] * 100
        keys = [F, -1] + [-1, -1] + [F, -1] + [-1] * 25 + [F, -1] + [Q]  # F on frames 1, 4 and 30
        spy = mock.Mock(wraps=overlay.draw_target_label)
        with mock.patch.object(app, "draw_target_label", spy):
            run = self.run_detector(["--refractory-ms", "0"], keys=keys, outputs=outputs)
        texts = [c.args[2] for c in spy.call_args_list]
        self.assertEqual(len(texts), len(run.of("frame")))  # one label per displayed frame
        keys_by_selection = {k["selection_index"]: k for k in run.of("focus_key") if k["accepted"]}
        statuses = []
        for commit in self.commits(run):
            frame_index = keys_by_selection[commit["selection_index"]]["frame_index"]
            self.assertEqual(texts[frame_index - 1], drawn_text(commit))
            statuses.append(commit["target_status"])
        self.assertEqual(statuses, ["no_result_yet", "target", "none_at_center"])
        target = self.commits(run)[1]
        self.assertEqual(target["target"], {"class_id": 41, "label": "cup", "score": 0.9, "box_px": [20, 10, 44, 40]})
        self.assertEqual(target["candidates"], [{**target["target"], "intersection_px": 100, "hits_center": True}])
        self.assertEqual((target["inference_index"], target["result_frame_index"]), (3, 3))
        self.assert_complete(run)

    def test_no_result_yet_logs_nulls_and_no_candidates(self):
        run = self.run_detector(keys=[F, -1, Q])
        (commit,) = self.commits(run)
        self.assertEqual(commit["target_status"], "no_result_yet")
        self.assertEqual([commit[name] for name in ("target", "inference_index", "result_frame_index",
                                                    "result_age_at_frame_s", "result_age_at_key_s")], [None] * 5)
        self.assertEqual(commit["candidates"], [])
        self.assert_complete(run)

    def test_stale_result_by_age(self):
        spec = synthetic_model_spec(MODEL_DATA, max_result_age_s=0.01)  # one frame (~35 ms) is already too old
        run = self.run_detector(keys=[-1] * 4 + [F, -1, Q], spec=spec)
        (commit,) = self.commits(run)
        self.assertEqual(commit["target_status"], "stale_result")
        self.assertIsNone(commit["target"])
        self.assertGreater(commit["result_age_at_frame_s"], 0.01)
        self.assertGreaterEqual(commit["result_age_at_key_s"], commit["result_age_at_frame_s"])
        self.assertEqual(len(commit["candidates"]), 1)  # same frame size: candidates are still listed
        self.assertEqual(run.records[0]["detector"]["max_result_age_s"], 0.01)
        self.assert_complete(run)

    def test_stale_result_after_a_frame_size_change(self):
        run = self.run_detector(keys=[-1, -1, F, -1, Q], camera={"events": {3: ("size", (640, 480))}})
        (commit,) = self.commits(run)
        self.assertEqual(commit["target_status"], "stale_result")
        self.assertEqual(commit["candidates"], [])
        self.assertEqual(run.of("reticle")[0]["frame_index"], 3)
        self.assert_complete(run)

    def test_system_latency_is_measured_exactly_as_in_phase2(self):
        clock = FakeClock(step=0.0001)
        build_fields = TargetChoice.selection_fields

        def slow_fields(choice, t_key):
            clock.advance(1.0)  # building the target fields costs a (fake) second, which must not count
            return build_fields(choice, t_key)

        with mock.patch.object(TargetChoice, "selection_fields", slow_fields):
            run = self.run_detector(keys=[-1, F, -1, -1, Q], clock=clock)
        self.assertIn("target_status", self.commits(run)[0])
        types = [r["type"] for r in run.records]
        i = types.index("focus_key")
        self.assertEqual(types[i:i + 3], ["focus_key", "selection_commit", "frame"])
        key, commit = run.records[i:i + 2]
        self.assertEqual(key["t_key_s"], run.of("frame")[1]["t_poll_s"])
        self.assertAlmostEqual(commit["system_latency_s"], 0.0002, places=9)  # target fields come after t_commit
        self.assertAlmostEqual(commit["system_latency_s"], commit["t_commit_s"] - key["t_key_s"], places=12)

    def test_hide_target_label_runs_and_logs_without_drawing(self):
        spy = mock.Mock(wraps=overlay.draw_target_label)
        with mock.patch.object(app, "draw_target_label", spy):
            run = self.run_detector(["--hide-target-label"], keys=[-1, -1, F, -1, Q])
        spy.assert_not_called()
        self.assertEqual(set(run.records[0]["detector"]), APPROVED_DETECTOR_FIELDS)
        self.assertEqual(self.commits(run)[0]["target_status"], "target")
        self.assertGreater(len(run.of("detection")), 0)
        self.assert_complete(run)

    def test_no_log_with_model_writes_nothing_and_only_checks_the_model_with_git(self):
        spy = mock.Mock(wraps=overlay.draw_target_label)
        with mock.patch.object(app, "draw_target_label", spy):
            run = self.run_detector(["--no-log"], keys=[-1, F, -1, Q])
        self.assertEqual(run.code, app.EXIT_OK)
        self.assertFalse((run.root / "data").exists())
        self.assertEqual([call[0][2:] for call in run.git.calls], [["check-ignore", "-q", MODEL_ARG]])
        self.assertGreater(spy.call_count, 0)
        self.assertIn(app.LOGGING_OFF_NOTICE, run.out)
        self.assertIn(app.DETECTOR_NO_LOG_NOTICE, run.out)
        self.assertNotIn(app.DETECTOR_LOGGING_NOTICE, run.out)
        self.assertNotIn("picked up and logged", run.out)
        self.assertRegex(run.out, r"Detector: [1-9]\d* completed inferences were picked up \(logging off: nothing was written\)\.")

    def test_mid_session_inference_error(self):
        detector = FakeDetector(error=ValueError(f"inference failed near {SECRET} in /Users/x"))
        run = self.run_detector(keys=[-1] * 10 + [Q], detector=detector)  # Q is never reached when the error propagates
        self.assertEqual(run.code, app.EXIT_DETECTOR_ERROR)
        end = run.of("session_end")[0]
        self.assertEqual((end["reason"], end["error_class"], end["exit_code"]), ("detector_error", "InferenceError", 6))
        self.assertEqual(end["detection_results"], 0)
        self.assertEqual(run.camera.release_count, 1)
        self.assertGreaterEqual(run.gui.destroyed, 1)
        self.assertEqual(self.runners[0].close_calls, 1)
        self.assertIn("[detector error]", run.err)
        self.assertNotIn(SECRET, run.err)
        self.assertNotIn("/Users/", run.err)
        self.assert_complete(run)

    def test_inference_error_stored_in_the_last_iteration_still_exits_6(self):
        cases = {"quit_key": {"keys": [-1, Q]}, "window_closed": {"keys": [], "visible": [1.0, 0.0]}}
        for path, kwargs in cases.items():
            with self.subTest(path=path):
                # The fake runs detect() inside the take of iteration 2, after that iteration's raise_if_failed.
                run = self.run_detector(detector=FakeDetector(error=ValueError("synthetic")), **kwargs)
                self.assertEqual(run.code, app.EXIT_DETECTOR_ERROR)
                end = run.of("session_end")[0]
                self.assertEqual((end["reason"], end["error_class"], end["exit_code"]),
                                 ("detector_error", "InferenceError", 6))
                self.assertIn("[detector error]", run.err)
                self.assertNotIn("Quit requested by keyboard.", run.out)
                self.assertNotIn("Window closed.", run.out)
                self.assertEqual(run.camera.release_count, 1)
                self.assertGreaterEqual(run.gui.destroyed, 1)
                self.assertEqual(self.runners[0].close_calls, 1)
                self.assert_complete(run)

    def test_an_inference_failing_during_the_final_stop_still_exits_6(self):
        cases = {
            "quit_key": ({"keys": [-1, F, -1, Q]}, "Quit requested by keyboard."),
            "window_closed": ({"keys": [], "visible": [1.0, 1.0, 0.0]}, "Window closed."),
        }
        for path, (kwargs, printed) in cases.items():
            with self.subTest(path=path):
                created = []
                run = self.run_detector(runner_factory=FailDuringCloseRunner.factory(created), **kwargs)
                self.assertEqual(run.code, app.EXIT_DETECTOR_ERROR)
                end = run.of("session_end")[0]
                self.assertEqual((end["reason"], end["error_class"], end["exit_code"]),
                                 ("detector_error", "InferenceError", 6))
                self.assertIn("[detector error]", run.err)
                self.assertIn(printed, run.out)
                self.assertEqual(created[0].close_calls, 1)
                self.assertEqual(run.camera.release_count, 1)
                self.assertGreaterEqual(run.gui.destroyed, 1)
                self.assert_complete(run)

    def test_a_failure_during_the_final_stop_does_not_replace_an_earlier_failure(self):
        created = []
        run = self.run_detector(runner_factory=FailDuringCloseRunner.factory(created), keys=[-1] * 20,
                                camera={"events": {4: CameraReadError("lost")}})
        self.assertEqual(run.code, app.EXIT_CAMERA_ERROR)
        end = run.of("session_end")[0]
        self.assertEqual((end["reason"], end["error_class"]), ("camera_error", "CameraReadError"))
        self.assertIn("[camera error] lost", run.err)
        self.assertNotIn("[detector error]", run.err)
        self.assert_complete(run, no_warnings=False)

    def test_the_app_starts_the_runner_once_after_creating_it(self):
        run = self.run_detector(keys=[-1, F, -1, Q])
        self.assertEqual(run.code, app.EXIT_OK)
        (runner,) = self.runners
        self.assertEqual((runner.start_calls, runner.close_calls), (1, 1))
        self.assert_complete(run)

    def test_ctrl_c_while_stopping_the_worker_keeps_the_first_failure(self):
        cases = {
            "camera": ({"keys": [-1] * 20, "camera": {"events": {4: CameraReadError("lost")}}},
                       (app.EXIT_CAMERA_ERROR, "camera_error", "CameraReadError"), "[camera error] lost"),
            "inference": ({"keys": [-1] * 20, "detector": FakeDetector(error=ValueError("synthetic"))},
                          (app.EXIT_DETECTOR_ERROR, "detector_error", "InferenceError"), "[detector error]"),
            "window": ({"gui": FakeGui(keys=[-1, -1], wait_error_at=3)},
                       (app.EXIT_GUI_ERROR, "gui_error", "GuiError"), "[window error]"),
        }
        for name, (kwargs, expected, message) in cases.items():
            with self.subTest(case=name):
                created = []
                run = self.run_detector(runner_factory=InterruptedCloseRunner.factory(created), **kwargs)
                self.assertEqual(run.code, expected[0])
                end = run.of("session_end")[0]
                self.assertEqual((end["exit_code"], end["reason"], end["error_class"]), expected)
                self.assertIn(message, run.err)
                self.assertIn("Interrupted (Ctrl+C) while stopping the detection worker.", run.out)
                self.assertEqual(created[0].close_calls, 1)
                self.assertGreaterEqual(run.gui.destroyed, 1)
                self.assertEqual(run.camera.release_count, 1)
                self.assert_complete(run)

    def test_plain_ctrl_c_while_stopping_the_worker_exits_130(self):
        cases = {
            "after quit": {"keys": [-1, Q]},
            "during a first ctrl-c": {"keys": [-1] * 10, "patches": [
                mock.patch.object(app, "draw_reticle", side_effect=[None, None, KeyboardInterrupt()])]},
        }
        for name, kwargs in cases.items():
            with self.subTest(case=name):
                created = []
                run = self.run_detector(runner_factory=InterruptedCloseRunner.factory(created), **kwargs)
                self.assertEqual(run.code, app.EXIT_INTERRUPTED)
                end = run.of("session_end")[0]
                self.assertEqual((end["exit_code"], end["reason"], end["error_class"]), (130, "interrupted", None))
                self.assertIn("Interrupted (Ctrl+C).", run.out)
                self.assertEqual(created[0].close_calls, 1)
                self.assertGreaterEqual(run.gui.destroyed, 1)
                self.assert_complete(run)

    def test_ctrl_c_mid_session_closes_the_runner(self):
        patches = [mock.patch.object(app, "draw_reticle", side_effect=[None, None, KeyboardInterrupt()])]
        run = self.run_detector(keys=[-1] * 10, patches=patches)
        self.assertEqual(run.code, app.EXIT_INTERRUPTED)
        self.assertEqual(run.of("session_end")[0]["reason"], "interrupted")
        self.assertEqual(self.runners[0].close_calls, 1)
        self.assert_complete(run)

    def test_window_error_starts_no_runner(self):
        run = self.run_detector(gui=FakeGui(named_window_error=cv2.error("no display")))
        self.assertEqual(run.code, app.EXIT_GUI_ERROR)
        self.assertEqual(self.runners, [])
        self.assert_complete(run)


class DetectorStartupTests(DetectorAppTestCase):
    def assert_nothing_created(self, run):
        self.assertEqual(run.code, app.EXIT_DETECTOR_ERROR)
        self.assertIsNone(run.camera)
        self.assertFalse((run.root / "data").exists())
        self.assertEqual(run.files, [])
        self.assertEqual(self.runners, [])
        self.assertIn("[detector error]", run.err)
        self.assertNotIn("/Users/", run.err)
        self.assertNotIn(str(run.root), run.err + run.out)
        self.assertNotIn("Traceback", run.err)

    def test_bad_model_files_exit_6_before_anything_is_created(self):
        other = bytes(len(MODEL_DATA))
        cases = {
            "missing": {"setup_root": lambda root: (root / "models").mkdir()},
            "no models folder": {"setup_root": lambda root: None},
            "size mismatch": {"setup_root": install_model(MODEL_DATA + b"x")},
            "symlinked file": {"setup_root": install_model(link=True)},
            "unregistered name": {"model_arg": "models/other.onnx"},
            "outside models": {"model_arg": MODEL_SPEC.file_name},
            "dot-dot": {"model_arg": f"models/../models/{MODEL_SPEC.file_name}"},
            "not ignored": {"git": FakeGitRunner(ignored_paths={"models/": False})},
            "git unknown": {"git": FakeGitRunner(ignored_paths={"models/": None})},
        }
        for name, kwargs in cases.items():
            with self.subTest(case=name):
                run = self.run_detector(**kwargs)
                self.assert_nothing_created(run)
                self.assertEqual(self.factory_calls, [])
        run = self.run_detector(setup_root=install_model(other))
        self.assert_nothing_created(run)
        self.assertIn(MODEL_SPEC.sha256, run.err)
        self.assertIn(hashlib.sha256(other).hexdigest(), run.err)
        self.assertIn("NOT loaded", run.err)
        self.assertEqual(self.factory_calls, [])

    def test_load_error_exits_6(self):
        run = self.run_detector(factory_error=ModelLoadError("OpenCV could not parse the verified model bytes (cv2.error)."))
        self.assert_nothing_created(run)
        self.assertEqual(len(self.factory_calls), 1)

    def test_model_check_runs_before_the_logging_preflight(self):
        run = self.run_detector(git=FakeGitRunner(ignored_paths={"models/": False}, ignored=False))
        self.assert_nothing_created(run)
        self.assertEqual([call[0][-1] for call in run.git.calls], [MODEL_ARG])

    def test_ctrl_c_during_the_model_load(self):
        run = self.run_detector(factory_error=KeyboardInterrupt())
        self.assertEqual(run.code, app.EXIT_INTERRUPTED)
        self.assertIsNone(run.camera)
        self.assertFalse((run.root / "data").exists())
        self.assertEqual(self.runners, [])


class DetectorThreadTests(DetectorAppTestCase):
    """A real BackgroundDetection worker with its own lock-protected clock: only joins and thread counts are asserted."""

    def run_with_worker(self, **kwargs):
        self.workers = []

        def runner_factory(detector, clock):  # ignores the app's FakeClock, which is not thread-safe
            runner = BackgroundDetection(detector, LockedClock())
            self.workers.append(runner)
            return runner

        before = threading.active_count()
        run = self.run_detector(runner_factory=runner_factory, **kwargs)
        return run, before

    def test_startup_failures_start_no_thread(self):
        cases = {
            app.EXIT_CAMERA_ERROR: {"camera": {"open_error": CameraOpenError("not authorized")}},
            app.EXIT_SESSION_LOG_ERROR: {"git": FakeGitRunner(ignored=False, ignored_paths={"models/": True})},
            app.EXIT_INTERRUPTED: {"camera": {"open_error": KeyboardInterrupt()}},
        }
        for code, kwargs in cases.items():
            with self.subTest(code=code):
                run, before = self.run_with_worker(**kwargs)
                self.assertEqual(run.code, code)
                self.assertEqual(self.workers, [])
                self.assertEqual(threading.active_count(), before)
                self.assertEqual(run.files, [])

    def test_the_worker_is_joined_after_quit(self):
        run, before = self.run_with_worker(keys=[-1] * 5 + [Q])
        self.assertEqual(run.code, app.EXIT_OK)
        (worker,) = self.workers
        self.assertFalse(worker.is_alive())
        self.assertEqual(threading.active_count(), before)

    def test_ctrl_c_right_after_the_runner_is_created_leaves_no_thread(self):
        made = []

        def interrupted_factory(detector, clock):
            runner = BackgroundDetection(detector, LockedClock())
            made.append(runner)
            self.addCleanup(runner.close)
            raise KeyboardInterrupt  # a SIGINT handled after the constructor returned, before run_session stores it

        before = threading.active_count()
        run = self.run_detector(runner_factory=interrupted_factory, keys=[Q])
        self.assertEqual(run.code, app.EXIT_INTERRUPTED)
        self.assertEqual(run.of("session_end")[0]["reason"], "interrupted")
        self.assertFalse(made[0].is_alive())
        self.assertEqual(threading.active_count(), before)
        self.assert_complete(run)

    def test_the_worker_is_joined_after_ctrl_c(self):
        patches = [mock.patch.object(app, "draw_reticle", side_effect=[None, None, KeyboardInterrupt()])]
        run, before = self.run_with_worker(keys=[-1] * 10, patches=patches)
        self.assertEqual(run.code, app.EXIT_INTERRUPTED)
        self.assertFalse(self.workers[0].is_alive())
        self.assertEqual(threading.active_count(), before)


class DetectorCliTests(unittest.TestCase):
    def parse(self, argv):
        with redirect_stderr(io.StringIO()):
            return app.parse_args(argv)

    def test_defaults_keep_the_detector_off(self):
        args = self.parse([])
        self.assertEqual((args.model, args.hide_target_label), (None, False))

    def test_model_options(self):
        args = self.parse(["--model", MODEL_ARG, "--hide-target-label"])
        self.assertEqual((args.model, args.hide_target_label), (MODEL_ARG, True))
        with self.assertRaises(SystemExit):
            self.parse(["--hide-target-label"])

    def test_status_texts_used_above_are_the_overlay_texts(self):
        for status, text in TEXTS.items():
            with self.subTest(status=status):
                self.assertEqual(format_target(TargetChoice(status, None, None, None, ())), text)


if __name__ == "__main__":
    unittest.main()
