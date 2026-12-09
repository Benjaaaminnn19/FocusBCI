"""Hardware-free tests for BackgroundDetection with a real worker thread.

Synchronisation uses semaphores and the runner's condition (no sleeps, no duration assertions);
times come from a lock-protected fake clock, so every value is deterministic.
"""

import io
import threading
import unittest
import weakref
from contextlib import redirect_stderr
from unittest import mock

import numpy as np

from src.detection.result import DetectionResult, InferenceError
from src.detection.worker import SCHEDULING, BackgroundDetection
from tests.fakes import FakeDetector, LockedClock, make_detection

WAIT_S = 10.0  # safety limit for a handshake; never reached when the code is correct
SECRET = "Fake Person Camera"


def _fail_holding(pixels):
    blob = pixels  # a deeper frame that keeps the pixels, like preprocess() or _forward() in opencv_dnn
    raise ValueError(f"synthetic failure with {blob.dtype}")


class ChainedErrorDetector(FakeDetector):
    """Raises InferenceError from a cause whose traceback holds the frame, as OpenCvDnnDetector.detect does."""

    def detect(self, frame):
        with self._lock:
            self.calls += 1
            self.frame_refs.append(weakref.ref(frame))
        try:
            _fail_holding(frame)
        except ValueError as exc:
            raise InferenceError("Inference failed (ValueError).") from exc


class CountingFrame:
    """Frame stand-in that counts copies (made on the main thread only)."""

    def __init__(self, width=64, height=48, fill=0):
        self.shape = (height, width, 3)
        self.fill = fill
        self.copies = 0

    def copy(self):
        self.copies += 1
        return np.full(self.shape, self.fill, dtype=np.uint8)


class WorkerTests(unittest.TestCase):
    def setUp(self):
        self.threads_before = threading.active_count()

    def start(self, detector, clock=None):
        runner = BackgroundDetection(detector, clock or LockedClock())
        runner.start()

        def cleanup():
            detector.release(10)
            self.assertTrue(runner.close())

        self.addCleanup(cleanup)
        return runner

    def test_submit_while_busy_skips_the_copy(self):
        detector = FakeDetector(gated=True)
        runner = self.start(detector)
        first, second = CountingFrame(), CountingFrame()
        self.assertTrue(runner.submit_if_idle(0, first, 10.0))
        self.assertTrue(detector.wait_entered(WAIT_S))
        self.assertFalse(runner.submit_if_idle(1, second, 10.1))
        self.assertEqual((first.copies, second.copies), (1, 0))
        self.assertIsNone(runner.take_new_result())

    def test_result_completing_between_take_and_submit_makes_the_submit_skip(self):
        detector = FakeDetector([(make_detection(),)], gated=True)
        runner = self.start(detector)
        self.assertTrue(runner.submit_if_idle(0, CountingFrame(), 10.0))
        self.assertTrue(detector.wait_entered(WAIT_S))
        self.assertIsNone(runner.take_new_result())  # step 3 of the loop: still in flight
        detector.release()
        self.assertTrue(runner.wait_for_result(WAIT_S))  # completes before step 4
        late = CountingFrame()
        self.assertFalse(runner.submit_if_idle(1, late, 10.1))
        self.assertEqual(late.copies, 0)
        result = runner.take_new_result()  # arrives on the next take
        self.assertEqual((result.inference_index, result.frame_index, len(result.detections)), (1, 0, 1))
        self.assertIsNone(runner.take_new_result())
        self.assertTrue(runner.submit_if_idle(2, CountingFrame(), 10.2))

    def test_inference_index_is_consecutive_and_times_come_from_the_clock(self):
        clock = LockedClock(start=500.0, step=0.25)
        runner = self.start(FakeDetector(), clock)
        results = []
        for frame_index in (3, 9, 10):
            self.assertTrue(runner.submit_if_idle(frame_index, CountingFrame(32, 24), 100.0 + frame_index))
            self.assertTrue(runner.wait_for_result(WAIT_S))
            results.append(runner.take_new_result())
        self.assertEqual([r.inference_index for r in results], [1, 2, 3])
        self.assertEqual([r.frame_index for r in results], [3, 9, 10])
        self.assertEqual([r.t_frame_read_end for r in results], [103.0, 109.0, 110.0])
        self.assertEqual([(r.t_infer_start, r.t_infer_end) for r in results],
                         [(500.25, 500.5), (500.75, 501.0), (501.25, 501.5)])
        self.assertTrue(all(type(r) is DetectionResult and r.frame_size_px == (32, 24) for r in results))

    def test_changing_the_frame_after_submit_does_not_change_what_the_detector_saw(self):
        detector = FakeDetector(gated=True)
        runner = self.start(detector)
        frame = np.zeros((48, 64, 3), np.uint8)
        self.assertTrue(runner.submit_if_idle(0, frame, 10.0))
        frame[:] = 255  # in-place drawing on the displayed frame
        self.assertTrue(detector.wait_entered(WAIT_S))
        detector.release()
        self.assertTrue(runner.wait_for_result(WAIT_S))
        self.assertEqual(detector.frame_sums, [0])

    def test_the_worker_drops_its_frame_copy(self):
        detector = FakeDetector()
        runner = self.start(detector)
        self.assertTrue(runner.submit_if_idle(0, CountingFrame(), 10.0))
        self.assertTrue(runner.wait_for_result(WAIT_S))
        self.assertIsNone(detector.frame_refs[0]())
        failing = FakeDetector(error=ValueError("boom"))
        runner = self.start(failing)
        self.assertTrue(runner.submit_if_idle(0, CountingFrame(), 10.0))
        self.assertFalse(runner.wait_for_result(WAIT_S))
        self.assertIsNone(failing.frame_refs[0]())

    def test_a_chained_failure_keeps_no_frame_in_the_stored_tracebacks(self):
        detector = ChainedErrorDetector()
        runner = self.start(detector)
        self.assertTrue(runner.submit_if_idle(0, CountingFrame(), 10.0))
        self.assertFalse(runner.wait_for_result(WAIT_S))
        self.assertIsNone(detector.frame_refs[0]())  # the cause's traceback no longer holds the pixels
        with self.assertRaises(InferenceError) as caught:
            runner.raise_if_failed()
        self.assertIsInstance(caught.exception.__cause__.__cause__, ValueError)

    def test_an_interrupted_thread_start_stops_the_worker(self):
        real_start = threading.Thread.start

        def interrupted_start(thread):
            real_start(thread)
            raise KeyboardInterrupt  # Ctrl-C while start() waits for the new thread

        with mock.patch.object(threading.Thread, "start", interrupted_start):
            with self.assertRaises(KeyboardInterrupt):
                BackgroundDetection(FakeDetector(), LockedClock()).start()
        workers = [t for t in threading.enumerate() if t.name == "focusbci-detection"]
        for worker in workers:
            worker.join(WAIT_S)
        self.assertFalse(any(worker.is_alive() for worker in workers))
        self.assertEqual(threading.active_count(), self.threads_before)

    def test_a_worker_exception_becomes_an_inference_error_on_the_main_thread(self):
        runner = self.start(FakeDetector(error=ValueError(f"detail {SECRET}")))
        runner.raise_if_failed()  # nothing stored yet
        self.assertTrue(runner.submit_if_idle(0, CountingFrame(), 10.0))
        self.assertFalse(runner.wait_for_result(WAIT_S))
        with self.assertRaises(InferenceError) as caught:
            runner.raise_if_failed()
        self.assertIsInstance(caught.exception.__cause__, ValueError)
        self.assertIn("ValueError", str(caught.exception))
        self.assertNotIn(SECRET, str(caught.exception))
        later = CountingFrame()
        self.assertFalse(runner.submit_if_idle(1, later, 10.1))
        self.assertEqual(later.copies, 0)
        self.assertIsNone(runner.take_new_result())

    def test_detector_output_must_be_a_tuple_of_detections(self):
        runner = self.start(FakeDetector([[make_detection()]]))
        self.assertTrue(runner.submit_if_idle(0, CountingFrame(), 10.0))
        self.assertFalse(runner.wait_for_result(WAIT_S))
        with self.assertRaises(InferenceError) as caught:
            runner.raise_if_failed()
        self.assertIsInstance(caught.exception.__cause__, TypeError)

    def test_close_joins_the_worker_and_is_idempotent(self):
        detector = FakeDetector()
        runner = BackgroundDetection(detector, LockedClock())
        runner.start()
        self.assertTrue(runner.is_alive())
        self.assertEqual(threading.active_count(), self.threads_before + 1)
        self.assertTrue(runner.submit_if_idle(0, CountingFrame(), 10.0))
        self.assertTrue(runner.wait_for_result(WAIT_S))
        self.assertTrue(runner.close())
        self.assertTrue(runner.close())
        self.assertFalse(runner.is_alive())
        self.assertEqual(threading.active_count(), self.threads_before)
        late = CountingFrame()
        self.assertFalse(runner.submit_if_idle(1, late, 10.1))
        self.assertEqual(late.copies, 0)

    def test_close_before_any_submit(self):
        unstarted = BackgroundDetection(FakeDetector(), LockedClock())
        with mock.patch.object(threading.Thread, "join", side_effect=AssertionError("joined a thread never started")):
            self.assertTrue(unstarted.close())  # returns without join()
        self.assertFalse(unstarted.is_alive())
        self.assertEqual(threading.active_count(), self.threads_before)
        started = BackgroundDetection(FakeDetector(), LockedClock())
        started.start()
        self.assertTrue(started.close())
        self.assertFalse(started.is_alive())
        self.assertEqual(threading.active_count(), self.threads_before)

    def test_construction_creates_the_worker_but_only_start_runs_it(self):
        runner = BackgroundDetection(FakeDetector(), LockedClock())
        self.addCleanup(runner.close)
        self.assertFalse(runner.is_alive())
        self.assertEqual([t for t in threading.enumerate() if t.name == "focusbci-detection"], [])
        self.assertEqual(threading.active_count(), self.threads_before)
        runner.start()
        self.assertTrue(runner.is_alive())
        self.assertEqual(threading.active_count(), self.threads_before + 1)
        self.assertTrue(runner.submit_if_idle(0, CountingFrame(), 10.0))
        self.assertTrue(runner.wait_for_result(WAIT_S))
        self.assertTrue(runner.close())
        self.assertEqual(threading.active_count(), self.threads_before)

    def test_close_timeout_warns_and_a_later_close_joins(self):
        detector = FakeDetector(gated=True)
        runner = BackgroundDetection(detector, LockedClock())
        runner.start()
        self.assertTrue(runner.submit_if_idle(0, CountingFrame(), 10.0))
        self.assertTrue(detector.wait_entered(WAIT_S))
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            self.assertFalse(runner.close(timeout_s=0.01))  # the detector is blocked on purpose
        self.assertIn("did not stop", stderr.getvalue())
        detector.release()
        self.assertTrue(runner.close(timeout_s=WAIT_S))
        self.assertFalse(runner.is_alive())
        self.assertEqual(threading.active_count(), self.threads_before)

    def test_a_failure_after_close_was_requested_is_still_reported(self):
        detector = FakeDetector(gated=True, error=ValueError("synthetic"))
        runner = BackgroundDetection(detector, LockedClock())
        runner.start()
        self.assertTrue(runner.submit_if_idle(0, CountingFrame(), 10.0))
        self.assertTrue(detector.wait_entered(WAIT_S))
        with redirect_stderr(io.StringIO()):
            self.assertFalse(runner.close(timeout_s=0.01))  # stop requested while the inference still runs
        runner.raise_if_failed()  # nothing stored yet
        detector.release()  # the in-flight inference now fails
        self.assertTrue(runner.close(timeout_s=WAIT_S))
        with self.assertRaises(InferenceError) as caught:
            runner.raise_if_failed()
        self.assertIsInstance(caught.exception.__cause__, ValueError)
        self.assertEqual(threading.active_count(), self.threads_before)

    def test_thread_properties(self):
        runner = self.start(FakeDetector())
        worker = [t for t in threading.enumerate() if t.name == "focusbci-detection"]
        self.assertEqual(len(worker), 1)
        self.assertTrue(worker[0].daemon)
        self.assertEqual(BackgroundDetection.SCHEDULING, SCHEDULING)
        self.assertEqual(SCHEDULING, "background_submit_when_idle")
        self.assertTrue(runner.is_alive())


if __name__ == "__main__":
    unittest.main()
