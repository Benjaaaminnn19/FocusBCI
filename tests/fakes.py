"""Shared fakes for the Phase 2 and Phase 3 tests.

Everything here is synthetic: no camera, no window, no real git, no real session data, no model
file. Files written by tests go to temporary directories only.
"""

from __future__ import annotations

import dataclasses
import errno
import hashlib
import subprocess
import threading
import weakref
from unittest import mock

import cv2
import numpy as np

from src.detection.model_file import ModelSpec
from src.detection.registry import YOLOX_S
from src.detection.result import Detection, DetectionResult, InferenceError
from src.session.detection_schema import COCO80_CLASS_NAMES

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
                 returncodes=None, ignored_paths=None):
        self.returncodes = dict(returncodes or {})  # e.g. {"status": 128}: that subcommand fails
        self.ignored = ignored
        self.ignored_paths = dict(ignored_paths or {})  # path prefix -> answer, e.g. {"models/": True}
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
            answer = next((v for prefix, v in self.ignored_paths.items() if args[-1].startswith(prefix)), self.ignored)
            code = {True: 0, False: 1, None: 128}[answer]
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


class LockedClock:
    """Thread-safe fake monotonic clock for tests with a real worker thread: each call adds ``step`` under a lock."""

    def __init__(self, start: float = 1e6, step: float = 0.25) -> None:
        self._lock = threading.Lock()
        self.now = start
        self.step = step
        self.calls = 0

    def __call__(self) -> float:
        with self._lock:
            self.now += self.step
            self.calls += 1
            return self.now


def make_detection(label: str = "cup", box_px=(0, 0, 10, 10), score: float = 0.9, class_id: int | None = None) -> Detection:
    """A synthetic detection; ``class_id`` defaults to the label's COCO index."""
    if class_id is None:
        class_id = COCO80_CLASS_NAMES.index(label)
    return Detection(class_id, label, float(score), tuple(int(v) for v in box_px))


def make_result(detections=(), *, inference_index: int = 1, frame_index: int = 0, frame_size_px=(64, 48),
                t_frame_read_end: float = 1e6, t_infer_start: float = 1e6 + 0.01,
                t_infer_end: float = 1e6 + 0.06) -> DetectionResult:
    """A synthetic completed inference (raw clock times)."""
    return DetectionResult(inference_index, frame_index, tuple(frame_size_px), t_frame_read_end, t_infer_start,
                           t_infer_end, tuple(detections))


def synthetic_model_spec(data: bytes, *, file_name: str = "synthetic_model.onnx", **overrides) -> ModelSpec:
    """The registered YOLOX-S spec with the size and SHA-256 of synthetic ``data`` (not a model)."""
    return dataclasses.replace(YOLOX_S, file_name=file_name, size_bytes=len(data),
                               sha256=hashlib.sha256(data).hexdigest(), **overrides)


class FakeDetector:
    """Scripted detector. ``outputs`` are returned by successive ``detect`` calls (then ``()``).

    With ``gated=True`` each call signals entry and blocks until :meth:`release` (threading
    semaphores, 10 s safety timeout), so tests with a real worker thread need no sleeps. Only a weak
    reference and the pixel sum of each frame are kept, never the frame.
    """

    def __init__(self, outputs=(), *, gated: bool = False, error: BaseException | None = None) -> None:
        self.outputs = list(outputs)
        self.gated = gated
        self.error = error
        self._lock = threading.Lock()
        self._entered = threading.Semaphore(0)
        self._permits = threading.Semaphore(0)
        self.frame_refs: list = []
        self.frame_sums: list[int] = []
        self.calls = 0

    def detect(self, frame):
        with self._lock:
            self.calls += 1
            self.frame_refs.append(weakref.ref(frame))
        if self.gated:
            self._entered.release()
            if not self._permits.acquire(timeout=10):
                raise AssertionError("FakeDetector was never released")
        with self._lock:
            self.frame_sums.append(int(np.asarray(frame).sum()))
            if self.error is not None:
                raise self.error
            return self.outputs.pop(0) if self.outputs else ()

    def wait_entered(self, timeout: float = 10) -> bool:
        return self._entered.acquire(timeout=timeout)

    def release(self, count: int = 1) -> None:
        for _ in range(count):
            self._permits.release()

    def runtime_info(self) -> dict:
        return {"runtime": "fake_detector", "engine": None, "backend": None, "target": None, "num_threads": None}


class FakeDetectionRunner:
    """Synchronous ``DetectionRunner`` for app tests: no thread, so the app's ``FakeClock`` stays deterministic.

    A submitted frame is copied; ``detector.detect`` runs on the main thread during the
    ``delay_takes``-th ``take_new_result`` call after the submit, which returns that result (with
    ``delay_takes=1`` every result is shown from the next frame on). Inference times are
    ``(t_end - infer_s, t_end)`` with ``t_end`` one clock reading at completion. A detector
    exception is stored and re-raised by the next :meth:`raise_if_failed` as ``InferenceError``.
    Build one with :meth:`factory`, which also records every runner it creates.
    """

    SCHEDULING = "synchronous_fake_for_tests"

    def __init__(self, detector, clock, *, delay_takes: int = 1, infer_s: float = 0.002) -> None:
        self.detector = detector
        self.clock = clock
        self.delay_takes = delay_takes
        self.infer_s = infer_s
        self.job = None
        self.result: DetectionResult | None = None
        self.error: BaseException | None = None
        self.completed = 0
        self.submitted: list[int] = []
        self.start_calls = 0
        self.close_calls = 0

    @classmethod
    def factory(cls, created: list, **options):
        def make(detector, clock):
            runner = cls(detector, clock, **options)
            created.append(runner)
            return runner

        make.SCHEDULING = cls.SCHEDULING
        return make

    def start(self) -> None:
        self.start_calls += 1  # no thread to start; counted so tests can check the app calls it

    def raise_if_failed(self) -> None:
        if self.error is not None:
            raise InferenceError(f"The detection worker failed ({type(self.error).__name__}).") from self.error

    def take_new_result(self) -> DetectionResult | None:
        if self.result is None and self.job is not None and self.error is None:
            self.job[0] -= 1
            if self.job[0] <= 0:
                _, frame_index, frame, size, t_read_end = self.job
                self.job = None
                try:
                    detections = self.detector.detect(frame)
                    t_end = self.clock()
                    self.result = DetectionResult(self.completed + 1, frame_index, size, t_read_end,
                                                  max(t_read_end, t_end - self.infer_s), t_end, detections)
                    self.completed += 1
                except Exception as exc:
                    self.error = exc
        result, self.result = self.result, None
        return result

    def submit_if_idle(self, frame_index: int, frame, t_read_end: float) -> bool:
        if self.close_calls or self.error is not None or self.job is not None or self.result is not None:
            return False
        height, width = frame.shape[:2]
        self.job = [self.delay_takes, frame_index, frame.copy(), (int(width), int(height)), t_read_end]
        self.submitted.append(frame_index)
        return True

    def close(self, timeout_s: float = 5.0) -> bool:
        self.close_calls += 1
        self.job = None
        return True
