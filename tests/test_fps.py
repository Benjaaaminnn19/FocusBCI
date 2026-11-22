"""Hardware-free tests for FpsMeter."""

import unittest

from src.vision.fps import FpsMeter


class FakeClock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class FpsMeterTests(unittest.TestCase):
    def test_no_value_before_a_full_window_is_measured(self) -> None:
        clock = FakeClock()
        meter = FpsMeter(window_s=1.0, clock=clock)
        self.assertIsNone(meter.tick())
        for _ in range(10):
            clock.advance(0.05)
            self.assertIsNone(meter.tick())
        self.assertIsNone(meter.fps)

    def test_measures_constant_rate(self) -> None:
        clock = FakeClock()
        meter = FpsMeter(window_s=0.5, smoothing=0.0, clock=clock)
        meter.tick()
        for _ in range(60):
            clock.advance(1 / 30)
            meter.tick()
        self.assertIsNotNone(meter.fps)
        self.assertAlmostEqual(meter.fps, 30.0, places=6)

    def test_smoothing_moves_gradually_towards_new_rate(self) -> None:
        clock = FakeClock()
        meter = FpsMeter(window_s=1.0, smoothing=0.5, clock=clock)
        meter.tick()
        # Intervals are exact in binary floating point so each window closes exactly at 1.0 s.
        for _ in range(32):  # one window at 32 FPS
            clock.advance(1 / 32)
            meter.tick()
        self.assertAlmostEqual(meter.fps, 32.0, places=6)
        for _ in range(8):  # one window at 8 FPS
            clock.advance(1 / 8)
            meter.tick()
        self.assertAlmostEqual(meter.fps, 20.0, places=6)  # 0.5*32 + 0.5*8

    def test_rejects_invalid_parameters(self) -> None:
        with self.assertRaises(ValueError):
            FpsMeter(window_s=0)
        with self.assertRaises(ValueError):
            FpsMeter(smoothing=1.0)
        with self.assertRaises(ValueError):
            FpsMeter(smoothing=-0.1)


if __name__ == "__main__":
    unittest.main()
