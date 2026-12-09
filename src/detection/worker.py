"""Background detection: one worker thread, submit when idle, a single completed-result slot. Standard library only.

Ownership: after the runner starts, only its worker thread calls ``detector.detect``. The main
thread submits frames and takes results; all shared state is swapped under one condition lock and
there is no frame queue. Idle means no inference in flight AND no completed result waiting, so a
result is never replaced before the main thread has taken it. A frame is copied only when it is
accepted for inference, and the worker drops its reference when ``detect`` returns. A worker
exception is stored (with the locals of every traceback in its chain cleared), the worker exits, and
:meth:`raise_if_failed` re-raises it as :class:`InferenceError` on the main thread.
"""

from __future__ import annotations

import sys
import threading
import traceback
from collections.abc import Callable
from typing import Any, Protocol

from src.detection.result import DetectionResult, Detector, InferenceError

SCHEDULING = "background_submit_when_idle"
DEFAULT_CLOSE_TIMEOUT_S = 5.0


class DetectionRunner(Protocol):
    def start(self) -> None: ...

    def raise_if_failed(self) -> None: ...

    def take_new_result(self) -> DetectionResult | None: ...

    def submit_if_idle(self, frame_index: int, frame: Any, t_read_end: float) -> bool: ...

    def close(self, timeout_s: float = DEFAULT_CLOSE_TIMEOUT_S) -> bool: ...


class BackgroundDetection:
    """Creates its daemon worker thread; :meth:`start` it only once it is stored where a ``finally`` will :meth:`close` it."""

    SCHEDULING = SCHEDULING

    def __init__(self, detector: Detector, clock: Callable[[], float]) -> None:
        self._detector = detector
        self._clock = clock
        self._cond = threading.Condition()
        self._job: tuple[int, Any, tuple[int, int], float] | None = None
        self._result: DetectionResult | None = None
        self._error: BaseException | None = None
        self._stop = False
        self._completed = 0
        self._thread = threading.Thread(target=self._run, name="focusbci-detection", daemon=True)

    def start(self) -> None:
        """Start the worker thread. Call it only after this runner is stored where a ``finally`` closes it."""
        try:
            self._thread.start()
        except BaseException:  # e.g. Ctrl-C inside start(): stop the worker if it did start
            with self._cond:
                self._stop = True
                self._cond.notify_all()
            raise

    def raise_if_failed(self) -> None:
        with self._cond:
            error = self._error
        if error is not None:
            raise InferenceError(f"The detection worker failed ({type(error).__name__}).") from error

    def take_new_result(self) -> DetectionResult | None:
        """The completed result not yet taken, or None. Taking empties the slot."""
        with self._cond:
            result, self._result = self._result, None
        return result

    def submit_if_idle(self, frame_index: int, frame: Any, t_read_end: float) -> bool:
        """Copy ``frame`` and start an inference only if idle; otherwise copy nothing and return False."""
        with self._cond:
            if self._stop or self._error is not None or self._job is not None or self._result is not None:
                return False
            height, width = frame.shape[:2]
            self._job = (frame_index, frame.copy(), (int(width), int(height)), t_read_end)
            self._cond.notify_all()
        return True

    def wait_for_result(self, timeout_s: float | None = None) -> bool:
        """Block until a result is waiting, the worker failed or stopped, or the timeout; True if a result is waiting."""
        with self._cond:
            self._cond.wait_for(
                lambda: self._result is not None or self._error is not None or self._stop or not self._thread.is_alive(),
                timeout_s,
            )
            return self._result is not None

    def is_alive(self) -> bool:
        return self._thread.is_alive()

    def close(self, timeout_s: float = DEFAULT_CLOSE_TIMEOUT_S) -> bool:
        """Stop and join the worker; True if it ended. On a timeout, warn on stderr (the thread is a daemon)."""
        with self._cond:
            self._stop = True
            self._job = None
            self._cond.notify_all()
        if self._thread.ident is not None and self._thread is not threading.current_thread():  # never started: no join
            self._thread.join(timeout_s)
        if self._thread.is_alive():
            print(
                f"[detector warning] The detection worker did not stop within {timeout_s:g} s; it is left as a daemon thread.",
                file=sys.stderr,
            )
            return False
        return True

    def _run(self) -> None:
        while True:
            with self._cond:
                while self._job is None and not self._stop:
                    self._cond.wait()
                if self._stop:
                    return
                frame_index, frame, frame_size, t_read_end = self._job
            try:
                t_start = self._clock()
                detections = self._detector.detect(frame)
                frame = None
                t_end = self._clock()
                result = DetectionResult(
                    self._completed + 1, frame_index, frame_size, t_read_end, t_start, t_end, detections
                )
            except BaseException as exc:
                frame = None
                _clear_traceback_chain(exc)
                with self._cond:
                    self._error = exc
                    self._job = None
                    self._cond.notify_all()
                return
            with self._cond:
                self._completed += 1
                self._result = result
                self._job = None
                self._cond.notify_all()


def _clear_traceback_chain(error: BaseException) -> None:
    """Clear the frame locals of every traceback in the cause/context chain, so no frame or blob outlives ``detect``."""
    pending, seen = [error], set()
    while pending:
        current = pending.pop()
        if current is None or id(current) in seen:
            continue
        seen.add(id(current))
        traceback.clear_frames(current.__traceback__)
        pending += [current.__cause__, current.__context__]
