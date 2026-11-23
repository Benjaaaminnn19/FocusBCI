"""Tests for the JSON Lines session writer. Every file is synthetic and lives in a temporary folder."""

import json
import os
import re
import stat
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from src.session.event_log import (
    NullSessionLog,
    SessionLog,
    SessionLogError,
    format_utc,
    prepare_sessions_dir,
    session_file_name,
)
from src.session.schema import SCHEMA_ID
from tests.fakes import FakeClock, FaultyWriter

WALL = datetime(2026, 11, 23, 4, 5, 6, tzinfo=timezone.utc)
NAME_PATTERN = re.compile(r"^session_\d{8}T\d{6}Z_[0-9a-f]{6}\.jsonl$")


class _TempDirTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)

    def create(self, **kwargs):
        kwargs.setdefault("clock", FakeClock(step=0.001))
        kwargs.setdefault("wall_clock", lambda: WALL)
        kwargs.setdefault("fsync", lambda fd: None)
        log = SessionLog.create(self.dir, start_fields={"app": "test"}, **kwargs)
        self.addCleanup(log.close)
        return log

    def lines(self, log):
        return (self.dir / Path(log.display_path).name).read_bytes().split(b"\n")


class CreateTests(_TempDirTest):
    def test_name_mode_and_session_start(self):
        log = self.create(new_id=lambda: "abcdef" + "0" * 26)
        name = Path(log.display_path).name
        self.assertEqual(name, "session_20261123T040506Z_abcdef.jsonl")
        self.assertRegex(name, NAME_PATTERN)
        self.assertTrue(log.display_path.startswith("data/sessions/"))
        self.assertEqual(stat.S_IMODE(os.stat(self.dir / name).st_mode), 0o600)
        start = json.loads(self.lines(log)[0])
        self.assertEqual((start["seq"], start["type"], start["schema"]), (0, "session_start", SCHEMA_ID))
        self.assertEqual(start["wall_clock_utc"], "2026-11-23T04:05:06Z")
        self.assertEqual(start["app"], "test")

    def test_mode_is_0600_under_any_umask(self):
        for umask in (0o022, 0o277, 0o000):
            with self.subTest(umask=oct(umask)):
                previous = os.umask(umask)
                try:
                    log = self.create()
                finally:
                    os.umask(previous)
                mode = stat.S_IMODE(os.stat(self.dir / Path(log.display_path).name).st_mode)
                self.assertEqual(mode, 0o600)

    def test_existing_name_is_never_overwritten(self):
        ids = iter(["aaaaaa" + "0" * 26, "bbbbbb" + "0" * 26])
        existing = self.dir / session_file_name(WALL, "aaaaaa")
        existing.write_bytes(b"keep")
        log = self.create(new_id=lambda: next(ids))
        self.assertIn("bbbbbb", log.display_path)
        self.assertEqual(existing.read_bytes(), b"keep")

    def test_default_session_id_is_random_uuid4(self):
        import uuid

        log = SessionLog.create(self.dir, start_fields={}, clock=FakeClock(), wall_clock=lambda: WALL, fsync=lambda fd: None)
        self.addCleanup(log.close)
        self.assertRegex(log.session_id, r"^[0-9a-f]{32}$")
        self.assertEqual(uuid.UUID(log.session_id).version, 4)

    def test_three_collisions_raise(self):
        (self.dir / session_file_name(WALL, "cccccc")).write_bytes(b"")
        with self.assertRaises(SessionLogError):
            SessionLog.create(self.dir, start_fields={}, clock=FakeClock(), wall_clock=lambda: WALL, new_id=lambda: "cccccc" + "0" * 26)

    def test_utc_format_has_trailing_z(self):
        self.assertEqual(format_utc(WALL), "2026-11-23T04:05:06Z")


class WriteTests(_TempDirTest):
    def test_lines_are_ascii_json_with_contiguous_seq_and_relative_times(self):
        log = self.create()
        log.write("frame", value="ñ — snowman ☃")
        log.end(reason="quit_key")
        self.assertIsNone(log.close())
        raw = self.lines(log)
        self.assertEqual(raw[-1], b"")  # the file ends with a newline
        records = [json.loads(line) for line in raw[:-1]]
        self.assertEqual([r["seq"] for r in records], [0, 1, 2])
        self.assertTrue(all(line.isascii() for line in raw))
        self.assertEqual(records[1]["value"], "ñ — snowman ☃")
        self.assertTrue(all(0 <= r["t_s"] < 1e3 for r in records))  # fake clock starts at 1e6
        self.assertEqual(records[2]["wall_clock_utc_end"], "2026-11-23T04:05:06Z")

    def test_rel_uses_the_same_t0(self):
        clock = FakeClock(start=500.0)
        log = self.create(clock=clock)
        self.assertAlmostEqual(log.rel(clock.now + 2.5), 2.5)

    def test_reserved_and_non_strict_values_raise_but_log_stays_usable(self):
        log = self.create()
        for bad in ({"seq": 1}, {"t_s": 0.0}, {"value": float("nan")}, {"value": np.int64(3)}):
            with self.subTest(bad=bad), self.assertRaises((ValueError, TypeError)):
                log.write("x", **bad)
        log.write("x", value=1)
        records = [json.loads(line) for line in self.lines(log)[:-1]]
        self.assertEqual([r["seq"] for r in records], [0, 1])

    def test_readable_from_another_handle_while_open(self):
        log = self.create()
        log.write("frame", frame_index=1)
        self.assertEqual(len(self.lines(log)) - 1, 2)

    def test_short_writes_complete_the_line(self):
        log = self.create(writer=FaultyWriter(chunk=7))
        log.write("frame", frame_index=123456789)
        records = [json.loads(line) for line in self.lines(log)[:-1]]
        self.assertEqual(records[-1]["frame_index"], 123456789)

    def test_io_error_breaks_the_log_without_leaking_paths(self):
        writer = FaultyWriter(fail_at=3)
        log = self.create(writer=writer)
        log.write("frame", frame_index=1)
        with self.assertRaises(SessionLogError) as caught:
            log.write("frame", frame_index=2)
        self.assertEqual(caught.exception.errno_name, "ENOSPC")
        self.assertNotIn("/Users/", str(caught.exception))
        self.assertTrue(log.broken)
        calls = writer.calls
        with self.assertRaises(SessionLogError):
            log.write("frame", frame_index=3)
        self.assertEqual(writer.calls, calls)  # never touches the file again
        self.assertIsNone(log.close())

    def test_close_is_idempotent_and_syncs_once(self):
        synced = []
        log = self.create(fsync=synced.append)
        self.assertIsNone(log.close())
        self.assertIsNone(log.close())
        self.assertEqual(len(synced), 1)
        with self.assertRaises(SessionLogError):
            log.write("frame")

    def test_sync_failure_is_returned_not_raised(self):
        def failing_sync(fd):
            raise OSError(5, "I/O error")

        log = self.create(fsync=failing_sync)
        error = log.close()
        self.assertIsInstance(error, SessionLogError)
        self.assertEqual(error.errno_name, "EIO")


class NullLogTests(_TempDirTest):
    def test_null_log_creates_nothing(self):
        log = NullSessionLog(FakeClock())
        log.write("frame", frame_index=1)
        log.end(reason="quit_key")
        self.assertIsNone(log.close())
        self.assertIsNone(log.display_path)
        self.assertEqual(list(self.dir.iterdir()), [])


class PrepareSessionsDirTests(_TempDirTest):
    def test_creates_missing_folder_with_private_mode(self):
        sessions = prepare_sessions_dir(self.dir, check_ignored=lambda rel: True)
        self.assertEqual(sessions, (self.dir / "data" / "sessions").resolve())
        self.assertEqual(stat.S_IMODE(os.stat(sessions).st_mode) & 0o077, 0)

    def test_existing_folder_mode_is_left_alone(self):
        (self.dir / "data" / "sessions").mkdir(parents=True, mode=0o755)
        os.chmod(self.dir / "data" / "sessions", 0o755)
        prepare_sessions_dir(self.dir, check_ignored=lambda rel: True)
        self.assertEqual(stat.S_IMODE(os.stat(self.dir / "data" / "sessions").st_mode), 0o755)

    def test_symlinks_are_refused(self):
        outside = tempfile.TemporaryDirectory()
        self.addCleanup(outside.cleanup)
        (self.dir / "data").mkdir()
        os.symlink(outside.name, self.dir / "data" / "sessions")
        with self.assertRaises(SessionLogError):
            prepare_sessions_dir(self.dir, check_ignored=lambda rel: True)
        self.assertEqual(os.listdir(outside.name), [])

    def test_git_ignore_check_is_fail_closed_inside_a_work_tree(self):
        (self.dir / ".git").mkdir()
        for answer in (False, None):
            with self.subTest(answer=answer), self.assertRaises(SessionLogError):
                prepare_sessions_dir(self.dir, check_ignored=lambda rel: answer)
        self.assertFalse((self.dir / "data").exists())  # refused before creating anything
        asked = []
        prepare_sessions_dir(self.dir, check_ignored=lambda rel: asked.append(rel) or True)
        self.assertEqual(asked, ["data/sessions/session_00000000T000000Z_000000.jsonl"])

    def test_without_git_the_check_is_skipped(self):
        prepare_sessions_dir(self.dir, check_ignored=lambda rel: self.fail("git must not be asked"))


if __name__ == "__main__":
    unittest.main()
