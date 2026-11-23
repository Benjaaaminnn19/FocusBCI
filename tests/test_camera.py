"""Hardware-free tests for Camera, using a fake capture device."""

import sys
import unittest
from types import SimpleNamespace
from unittest import mock

import cv2
import numpy as np

from src.vision import camera as camera_module
from src.vision.camera import (
    Camera,
    CameraConfig,
    CameraDevice,
    CameraError,
    CameraNotFoundError,
    CameraOpenError,
    CameraReadError,
    default_backend,
    list_cameras,
)

FRAME = np.zeros((480, 640, 3), dtype=np.uint8)
EMPTY = np.zeros((0, 0, 3), dtype=np.uint8)


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


class FakeCapture:
    """Mimics cv2.VideoCapture. `reads` is consumed in order; afterwards `default_read` repeats.

    `failed_read_cost_s` advances the fake clock on each failed read, like a backend that blocks.
    """

    def __init__(self, opened=True, reads=None, default_read=(True, FRAME), clock=None, failed_read_cost_s=0.0):
        self.opened = opened
        self.reads = list(reads or [])
        self.default_read = default_read
        self.clock = clock
        self.failed_read_cost_s = failed_read_cost_s
        self.set_calls = []
        self.set_error = None
        self.read_count = 0
        self.release_count = 0

    def isOpened(self):
        if isinstance(self.opened, BaseException):
            raise self.opened
        return self.opened

    def read(self):
        self.read_count += 1
        item = self.reads.pop(0) if self.reads else self.default_read
        if isinstance(item, BaseException):
            raise item
        if not item[0] and self.clock is not None:
            self.clock.now += self.failed_read_cost_s
        return item

    def set(self, prop_id, value):
        if self.set_error is not None:
            raise self.set_error
        self.set_calls.append((prop_id, value))
        return True

    def release(self):
        self.release_count += 1


def make_camera(capture, config=None, clock=None, devices=None):
    clock = clock or FakeClock()
    calls = []

    def factory(index, backend):
        calls.append((index, backend))
        if isinstance(capture, BaseException):
            raise capture
        return capture

    camera = Camera(
        config or CameraConfig(),
        capture_factory=factory,
        device_lister=lambda backend: devices,
        clock=clock,
        sleep=clock.sleep,
    )
    return camera, calls


class CameraConfigTests(unittest.TestCase):
    def test_defaults(self):
        cfg = CameraConfig()
        self.assertEqual(cfg.index, 0)
        self.assertEqual(cfg.resolved_backend(), default_backend())

    def test_rejects_invalid_values(self):
        for kwargs in ({"index": -1}, {"width": 0}, {"height": -5}, {"startup_timeout_s": 0}, {"read_timeout_s": 0}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                CameraConfig(**kwargs)

    @unittest.skipUnless(sys.platform == "darwin", "macOS only")
    def test_macos_uses_avfoundation(self):
        self.assertEqual(default_backend(), cv2.CAP_AVFOUNDATION)


class ListCamerasTests(unittest.TestCase):
    def test_maps_enumerated_devices(self):
        infos = [SimpleNamespace(cam_idx=0, cam_name="Built-in"), SimpleNamespace(cam_idx=1, cam_name="USB")]
        registry = SimpleNamespace(enumerateDevices=lambda api: infos)
        with mock.patch.object(camera_module.cv2, "videoio_registry", registry):
            devices = list_cameras(cv2.CAP_AVFOUNDATION)
        self.assertEqual(devices, [CameraDevice(0, "Built-in"), CameraDevice(1, "USB")])

    def test_unknown_when_backend_cannot_enumerate(self):
        self.assertIsNone(list_cameras(cv2.CAP_ANY))

    def test_unknown_when_api_missing_or_failing(self):
        with mock.patch.object(camera_module.cv2, "videoio_registry", SimpleNamespace()):
            self.assertIsNone(list_cameras(cv2.CAP_AVFOUNDATION))

        def boom(api):
            raise cv2.error("enumeration failed")

        with mock.patch.object(camera_module.cv2, "videoio_registry", SimpleNamespace(enumerateDevices=boom)):
            self.assertIsNone(list_cameras(cv2.CAP_AVFOUNDATION))


class CameraOpenTests(unittest.TestCase):
    def test_open_success_reports_resolution_and_passes_index_backend(self):
        capture = FakeCapture()
        camera, calls = make_camera(capture, CameraConfig(index=2, backend=cv2.CAP_ANY))
        camera.open()
        self.assertTrue(camera.is_open)
        self.assertEqual(camera.resolution, (640, 480))
        self.assertEqual(calls, [(2, cv2.CAP_ANY)])

    def test_open_is_idempotent(self):
        camera, calls = make_camera(FakeCapture())
        camera.open()
        camera.open()
        self.assertEqual(len(calls), 1)

    def test_requested_resolution_is_applied(self):
        capture = FakeCapture()
        camera, _ = make_camera(capture, CameraConfig(width=1280, height=720))
        camera.open()
        self.assertIn((cv2.CAP_PROP_FRAME_WIDTH, 1280.0), capture.set_calls)
        self.assertIn((cv2.CAP_PROP_FRAME_HEIGHT, 720.0), capture.set_calls)

    def test_not_opened_with_camera_listed_suggests_permission(self):
        capture = FakeCapture(opened=False)
        camera, _ = make_camera(capture, devices=[CameraDevice(0, "Built-in")])
        with self.assertRaises(CameraOpenError) as ctx:
            camera.open()
        self.assertNotIsInstance(ctx.exception, CameraNotFoundError)
        self.assertIn("camera access", str(ctx.exception))
        self.assertFalse(camera.is_open)
        self.assertEqual(capture.release_count, 1)

    def test_not_opened_and_enumeration_unavailable_is_generic_open_error(self):
        camera, _ = make_camera(FakeCapture(opened=False), devices=None)
        with self.assertRaises(CameraOpenError) as ctx:
            camera.open()
        self.assertNotIsInstance(ctx.exception, CameraNotFoundError)

    def test_missing_index_raises_not_found_with_available_list(self):
        capture = FakeCapture(opened=False)
        camera, _ = make_camera(capture, CameraConfig(index=3), devices=[CameraDevice(0, "Built-in")])
        with self.assertRaises(CameraNotFoundError) as ctx:
            camera.open()
        self.assertIn("0: Built-in", str(ctx.exception))
        self.assertEqual(capture.release_count, 1)

    def test_no_cameras_at_all_raises_not_found(self):
        camera, _ = make_camera(FakeCapture(opened=False), devices=[])
        with self.assertRaises(CameraNotFoundError) as ctx:
            camera.open()
        self.assertIn("none", str(ctx.exception))

    def test_backend_exception_becomes_camera_open_error(self):
        camera, _ = make_camera(cv2.error("backend exploded"))
        with self.assertRaises(CameraOpenError):
            camera.open()
        self.assertFalse(camera.is_open)

    def test_backend_exception_while_configuring_becomes_open_error_and_releases(self):
        for failing in ("isOpened", "set"):
            with self.subTest(failing=failing):
                capture = FakeCapture()
                if failing == "isOpened":
                    capture.opened = cv2.error("isOpened failed")
                else:
                    capture.set_error = cv2.error("set failed")
                camera, _ = make_camera(capture, CameraConfig(width=640, height=480))
                with self.assertRaises(CameraOpenError):
                    camera.open()
                self.assertEqual(capture.release_count, 1)
                self.assertFalse(camera.is_open)

    def test_warmup_failures_then_frame_succeeds(self):
        capture = FakeCapture(reads=[(False, None), (True, EMPTY), (False, None)])
        camera, _ = make_camera(capture)
        camera.open()
        self.assertTrue(camera.is_open)

    def test_no_frame_within_timeout_raises_and_releases(self):
        capture = FakeCapture(default_read=(False, None))
        camera, _ = make_camera(capture, CameraConfig(startup_timeout_s=0.5))
        with self.assertRaises(CameraOpenError) as ctx:
            camera.open()
        self.assertIn("no frames", str(ctx.exception))
        self.assertEqual(capture.release_count, 1)
        self.assertFalse(camera.is_open)

    def test_interrupt_during_open_still_releases(self):
        capture = FakeCapture(reads=[KeyboardInterrupt()])
        camera, _ = make_camera(capture)
        with self.assertRaises(KeyboardInterrupt):
            camera.open()
        self.assertEqual(capture.release_count, 1)
        self.assertFalse(camera.is_open)


class CameraReadTests(unittest.TestCase):
    def test_read_before_open_raises(self):
        camera, _ = make_camera(FakeCapture())
        with self.assertRaises(CameraError):
            camera.read()

    def test_read_returns_frames_and_tolerates_transient_failures(self):
        capture = FakeCapture()
        camera, _ = make_camera(capture)
        camera.open()
        capture.reads = [(False, None), (False, None), (True, FRAME)]
        self.assertEqual(camera.read().shape, (480, 640, 3))

    def test_lost_camera_raises_after_read_timeout(self):
        capture = FakeCapture()
        camera, _ = make_camera(capture, CameraConfig(read_timeout_s=2.0))
        camera.open()
        capture.default_read = (False, None)
        with self.assertRaises(CameraReadError):
            camera.read()

    def test_blocking_failed_reads_are_bounded_by_time_not_count(self):
        # Each failed read blocks ~1 s (like AVFoundation); the loss must be reported in ~2 s, not after N reads.
        clock = FakeClock()
        capture = FakeCapture(clock=clock, failed_read_cost_s=1.0)
        camera, _ = make_camera(capture, CameraConfig(read_timeout_s=2.0), clock=clock)
        camera.open()
        capture.default_read = (False, None)
        before = capture.read_count
        start = clock.now
        with self.assertRaises(CameraReadError):
            camera.read()
        self.assertLessEqual(capture.read_count - before, 3)
        self.assertLess(clock.now - start, 3.1)

    def test_backend_exception_during_read_becomes_read_error(self):
        capture = FakeCapture()
        camera, _ = make_camera(capture)
        camera.open()
        capture.reads = [cv2.error("lost device")]
        with self.assertRaises(CameraReadError):
            camera.read()


class CameraReleaseTests(unittest.TestCase):
    def test_release_is_idempotent_and_safe_before_open(self):
        capture = FakeCapture()
        camera, _ = make_camera(capture)
        camera.release()  # never opened
        camera.open()
        camera.release()
        camera.release()
        self.assertEqual(capture.release_count, 1)
        self.assertFalse(camera.is_open)
        self.assertIsNone(camera.resolution)

    def test_context_manager_releases_on_exception(self):
        capture = FakeCapture()
        camera, _ = make_camera(capture)
        with self.assertRaises(RuntimeError):
            with camera:
                self.assertTrue(camera.is_open)
                raise RuntimeError("boom")
        self.assertEqual(capture.release_count, 1)
        self.assertFalse(camera.is_open)


class FailedReadsCounterTests(unittest.TestCase):
    """Phase 2 addition: Camera.failed_reads counts unsuccessful read attempts inside read()."""

    def test_counts_failed_reads_but_not_warm_up(self):
        capture = FakeCapture(reads=[(False, None), (False, None), (True, FRAME)])  # 2 warm-up failures
        camera, _ = make_camera(capture)
        self.assertEqual(camera.failed_reads, 0)
        camera.open()
        self.assertEqual(camera.failed_reads, 0)
        capture.reads = [(False, None), (False, None), (False, None), (True, FRAME)]
        camera.read()
        self.assertEqual(camera.failed_reads, 3)
        camera.read()
        self.assertEqual(camera.failed_reads, 3)

    def test_counted_before_the_camera_is_reported_lost(self):
        clock = FakeClock()
        capture = FakeCapture(clock=clock, failed_read_cost_s=1.0)
        camera, _ = make_camera(capture, CameraConfig(read_timeout_s=2.0), clock=clock)
        camera.open()
        capture.default_read = (False, None)
        with self.assertRaises(CameraReadError):
            camera.read()
        self.assertEqual(camera.failed_reads, capture.read_count - 1)  # every read after warm-up failed

    def test_kept_after_release_and_reset_by_the_next_open(self):
        capture = FakeCapture()
        camera, _ = make_camera(capture)
        camera.open()
        capture.reads = [(False, None), (True, FRAME)]
        camera.read()
        camera.release()
        self.assertEqual(camera.failed_reads, 1)
        camera.open()
        self.assertEqual(camera.failed_reads, 0)

    def test_backend_exception_is_not_counted(self):
        capture = FakeCapture()
        camera, _ = make_camera(capture)
        camera.open()
        capture.reads = [cv2.error("lost device")]
        with self.assertRaises(CameraReadError):
            camera.read()
        self.assertEqual(camera.failed_reads, 0)


if __name__ == "__main__":
    unittest.main()
