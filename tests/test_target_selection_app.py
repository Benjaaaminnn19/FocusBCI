"""Hardware-free tests for the Phase 2 target-selection app.

No camera, window or git is used: OpenCV GUI calls, the Camera class and git are faked, and every
session file is synthetic and written to a temporary repository root. Every run's file is checked
for schema-exact records and scanned for identifiers. A module-level check makes sure no file is
added to, removed from or changed in the real data/sessions folder (only names and sizes are
compared; no content is read).
"""

import errno
import getpass
import io
import json
import os
import socket
import tempfile
import unittest
import uuid
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

import cv2

from src import target_selection as app
from src.session import event_log, schema, summary
from src.ui import overlay
from src.vision.camera import CameraNotFoundError, CameraReadError
from tests.fakes import ESC, F, FakeCamera, FakeClock, FakeGitRunner, FakeGui, FaultyWriter, Q, f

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
                clock=None, patches=(), expect_exception=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name) / "repo"
        root.mkdir()
        if with_git:
            (root / ".git").mkdir()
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
                        app.main(list(argv), repo_root=root, clock=clock, wall_clock=wall_clock, git_runner=git)
                else:
                    code = app.main(list(argv), repo_root=root, clock=clock, wall_clock=wall_clock, git_runner=git)
            finally:
                for patcher in patches[: len(started)]:
                    patcher.stop()
        sessions = root / "data" / "sessions"
        files = sorted(sessions.glob("*.jsonl")) if sessions.exists() else []
        run = Run(code, out.getvalue(), err.getvalue(), root, FakeCamera.last, git, gui, files)
        self.check_file(run)
        return run

    def check_file(self, run):
        """Applied to every run: exact field sets per record type and no identifiers in the bytes."""
        for text in _forbidden_texts(run.root):
            self.assertNotIn(text.encode(), run.raw, f"identifier leaked: {text!r}")
        for record in run.records:
            expected = set(schema.REQUIRED_FIELDS[record["type"]]) | schema.RESERVED_KEYS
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
                 app.EXIT_SESSION_LOG_ERROR, app.EXIT_INTERRUPTED}
        self.assertEqual(len(codes), 7)


if __name__ == "__main__":
    unittest.main()
