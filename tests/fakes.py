"""Shared fakes for the Phase 2 tests.

Everything here is synthetic: no camera, no window, no real git, no real session data. Files
written by tests go to temporary directories only.
"""

from __future__ import annotations

import errno
import subprocess
from unittest import mock

import cv2
import numpy as np

F, f, Q, ESC = ord("F"), ord("f"), ord("q"), 27


class FakeClock:
    """Monotonic fake that starts at 1e6 s, so a forgotten t0 subtraction shows up as a huge value.

    Every call advances the time by ``step`` (0 by default).
    """

    def __init__(self, start: float = 1e6, step: float = 0.0) -> None:
        self.now = start
        self.step = step

    def __call__(self) -> float:
        self.now += self.step
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class FakeGui:
    """Scripted replacement for the cv2 GUI calls.

    ``keys`` are returned by successive ``waitKeyEx`` calls (including the extra calls of a key
    pass), then -1 forever. ``visible`` scripts ``getWindowProperty`` (1.0 when exhausted).
    """

    def __init__(self, keys=(), visible=(), clock=None, wait_cost_s=0.0, imshow_error=None, named_window_error=None,
                 wait_error_at=None):
        self.wait_error_at = wait_error_at  # 1-based waitKeyEx call number that raises cv2.error
        self.keys = list(keys)
        self.visible = list(visible)
        self.clock = clock
        self.wait_cost_s = wait_cost_s
        self.imshow_error = imshow_error
        self.named_window_error = named_window_error
        self.frames_shown = 0
        self.destroyed = 0
        self.wait_calls = 0

    def namedWindow(self, name, flags=None):
        if self.named_window_error:
            raise self.named_window_error

    def imshow(self, name, frame):
        if self.imshow_error:
            raise self.imshow_error
        self.frames_shown += 1

    def waitKeyEx(self, delay):
        self.wait_calls += 1
        if self.wait_error_at is not None and self.wait_calls == self.wait_error_at:
            raise cv2.error("waitKeyEx failed for Fake Person Camera at /Users/someone")
        if self.clock is not None:
            self.clock.advance(self.wait_cost_s)
        return self.keys.pop(0) if self.keys else -1

    def waitKey(self, delay):
        return -1

    def getWindowProperty(self, name, prop):
        return self.visible.pop(0) if self.visible else 1.0

    def destroyAllWindows(self):
        self.destroyed += 1

    def patch(self):
        names = ("namedWindow", "imshow", "waitKeyEx", "waitKey", "getWindowProperty", "destroyAllWindows")
        return mock.patch.multiple(cv2, **{n: getattr(self, n) for n in names})


class FakeCamera:
    """Stands in for ``Camera`` inside ``target_selection.main()``. Configure with :meth:`setup`.

    ``events`` maps a 1-based read number to an exception to raise, a ``("size", (w, h))`` change,
    a ``("stall", seconds)`` extra read cost or ``("fail", n)`` failed read attempts before the frame.
    ``release_error`` is raised by ``release()`` (after the camera is marked closed).
    """

    clock: FakeClock | None = None
    size = (64, 48)
    read_cost_s = 0.033
    open_error: BaseException | None = None
    release_error: BaseException | None = None
    events: dict = {}
    last: FakeCamera | None = None

    @classmethod
    def setup(cls, clock, *, size=(64, 48), read_cost_s=0.033, open_error=None, events=None, release_error=None):
        cls.clock, cls.size, cls.read_cost_s = clock, size, read_cost_s
        cls.open_error, cls.events, cls.last = open_error, dict(events or {}), None
        cls.release_error = release_error

    def __init__(self, config):
        self.config = config
        self.is_open = False
        self.resolution = None
        self.backend_name = "fake"
        self.failed_reads = 0
        self.reads = 0
        self.release_count = 0
        self._size = type(self).size
        FakeCamera.last = self

    def open(self):
        if FakeCamera.open_error is not None:
            raise FakeCamera.open_error
        self.is_open = True
        self.resolution = self._size

    def read(self):
        self.reads += 1
        cost = FakeCamera.read_cost_s
        event = FakeCamera.events.get(self.reads)
        if isinstance(event, BaseException):
            raise event
        if isinstance(event, tuple) and event[0] == "size":
            self._size = event[1]
        if isinstance(event, tuple) and event[0] == "stall":
            cost += event[1]
        if isinstance(event, tuple) and event[0] == "fail":
            self.failed_reads += event[1]
        if FakeCamera.clock is not None:
            FakeCamera.clock.advance(cost)
        width, height = self._size
        return np.zeros((height, width, 3), dtype=np.uint8)

    def release(self):
        self.release_count += 1
        self.is_open = False
        if FakeCamera.release_error is not None:
            raise FakeCamera.release_error


class FakeGitRunner:
    """Replacement for ``subprocess.run`` limited to the git calls of ``src.session.metadata``."""

    def __init__(self, *, ignored=True, commit="0123456789abcdef0123456789abcdef01234567", porcelain="", error=None,
                 returncodes=None):
        self.returncodes = dict(returncodes or {})  # e.g. {"status": 128}: that subcommand fails
        self.ignored = ignored
        self.commit = commit
        self.porcelain = porcelain
        self.error = error
        self.calls: list[tuple[list[str], dict]] = []

    def __call__(self, args, **kwargs):
        self.calls.append((list(args), kwargs))
        if self.error is not None:
            raise self.error
        subcommand = args[2]
        if subcommand in self.returncodes:
            return subprocess.CompletedProcess(args, self.returncodes[subcommand], "", "fatal: Fake Person Camera")
        if subcommand == "rev-parse":
            return subprocess.CompletedProcess(args, 0, self.commit + "\n", "")
        if subcommand == "status":
            return subprocess.CompletedProcess(args, 0, self.porcelain, "")
        if subcommand == "check-ignore":
            code = {True: 0, False: 1, None: 128}[self.ignored]
            return subprocess.CompletedProcess(args, code, "", "")
        raise AssertionError(f"unexpected git call {args}")


class FaultyWriter:
    """``os.write`` replacement: short writes of ``chunk`` bytes, ENOSPC from call number ``fail_at``."""

    def __init__(self, fail_at=None, chunk=None):
        import os

        self._write = os.write
        self.fail_at = fail_at
        self.chunk = chunk
        self.calls = 0

    def __call__(self, fd, data):
        self.calls += 1
        if self.fail_at is not None and self.calls >= self.fail_at:
            raise OSError(errno.ENOSPC, "No space left on device", "/Users/someone/Fake Person Camera/path.jsonl")
        if self.chunk is not None:
            data = data[: self.chunk]
        return self._write(fd, data)
