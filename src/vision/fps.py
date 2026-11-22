"""Real frame-rate measurement based on a monotonic clock."""

from __future__ import annotations

import time
from collections.abc import Callable


class FpsMeter:
    """Measures the real rate at which `tick()` is called.

    Frames are counted over a measurement window; when the window has
    elapsed, the measured rate is ``frames / elapsed_seconds`` using a
    monotonic clock. The displayed value is optionally smoothed with an
    exponential moving average across windows.

    Until the first full window has been measured, :attr:`fps` is ``None``:
    no frame rate is reported before it has actually been measured.
    """

    def __init__(
        self,
        window_s: float = 0.5,
        smoothing: float = 0.5,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if window_s <= 0:
            raise ValueError("window_s must be > 0")
        if not 0.0 <= smoothing < 1.0:
            raise ValueError("smoothing must be in [0, 1)")
        self._window_s = window_s
        self._smoothing = smoothing
        self._clock = clock
        self._window_start: float | None = None
        self._frames_in_window = 0
        self._fps: float | None = None

    @property
    def fps(self) -> float | None:
        """Latest measured (smoothed) frame rate, or ``None`` if not yet measured."""
        return self._fps

    def tick(self) -> float | None:
        """Register one frame and return the current FPS estimate."""
        now = self._clock()
        if self._window_start is None:
            # First frame only marks the start of the measurement window.
            self._window_start = now
            self._frames_in_window = 0
            return self._fps

        self._frames_in_window += 1
        elapsed = now - self._window_start
        if elapsed >= self._window_s:
            measured = self._frames_in_window / elapsed
            if self._fps is None:
                self._fps = measured
            else:
                self._fps = self._smoothing * self._fps + (1.0 - self._smoothing) * measured
            self._window_start = now
            self._frames_in_window = 0
        return self._fps
