"""Hardware-free tests for the camera test application.

No window is opened and no camera is touched: OpenCV GUI calls are replaced
by a fake, and the Camera class by a scripted fake.
"""

import io
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

import cv2
import numpy as np

from src import camera_test as app
from src.vision.camera import CameraNotFoundError, CameraOpenError, CameraReadError


class FakeSource:
    def __init__(self):
        self.reads = 0

    def read(self):
        self.reads += 1
        return np.zeros((48, 64, 3), dtype=np.uint8)


class FakeGui:
    """Replaces the cv2 GUI functions used by camera_test. `keys` and `visible` are scripted per frame."""

    def __init__(self, keys=(), visible=(), imshow_error=None, named_window_error=None):
        self.keys = list(keys)
        self.visible = list(visible)
        self.imshow_error = imshow_error
        self.named_window_error = named_window_error
        self.frames_shown = 0
        self.destroyed = 0

    def namedWindow(self, name, flags=None):
        if self.named_window_error:
            raise self.named_window_error

    def imshow(self, name, frame):
        if self.imshow_error:
            raise self.imshow_error
        self.frames_shown += 1

    def waitKeyEx(self, delay):
        return self.keys.pop(0) if self.keys else -1

    def waitKey(self, delay):
        return -1

    def getWindowProperty(self, name, prop):
        return self.visible.pop(0) if self.visible else 1.0

    def destroyAllWindows(self):
        self.destroyed += 1

    def patch(self):
        names = ("namedWindow", "imshow", "waitKeyEx", "waitKey", "getWindowProperty", "destroyAllWindows")
        return mock.patch.multiple(app.cv2, **{n: getattr(self, n) for n in names})


class FakeAppCamera:
    """Stands in for src.vision.camera.Camera inside main()."""

    open_error = None
    read_error = None
    last = None

    def __init__(self, config):
        self.config = config
        self.is_open = False
        self.resolution = None
        self.backend_name = "fake"
        self.release_count = 0
        FakeAppCamera.last = self

    def open(self):
        if FakeAppCamera.open_error is not None:
            raise FakeAppCamera.open_error
        self.is_open = True
        self.resolution = (64, 48)

    def read(self):
        if FakeAppCamera.read_error is not None:
            raise FakeAppCamera.read_error
        return np.zeros((48, 64, 3), dtype=np.uint8)

    def release(self):
        self.release_count += 1
        self.is_open = False


def run_main(argv, gui=None, open_error=None, read_error=None):
    FakeAppCamera.open_error = open_error
    FakeAppCamera.read_error = read_error
    out, err = io.StringIO(), io.StringIO()
    gui = gui or FakeGui(keys=[ord("q")])
    with gui.patch(), mock.patch.object(app, "Camera", FakeAppCamera), redirect_stdout(out), redirect_stderr(err):
        code = app.main(argv)
    return code, out.getvalue(), err.getvalue(), FakeAppCamera.last


class FormatFpsTests(unittest.TestCase):
    def test_unmeasured(self):
        self.assertEqual(app.format_fps(None), "FPS: --")

    def test_measured(self):
        self.assertEqual(app.format_fps(29.96), "FPS: 30.0")


class OverlayTests(unittest.TestCase):
    def test_title_matches_required_wording(self):
        self.assertEqual(app.TITLE_TEXT, "FOCUSBCI — CAMERA TEST")

    def test_overlay_draws_in_place_and_keeps_shape(self):
        for width, height in ((640, 480), (1920, 1080), (320, 240), (64, 48)):
            with self.subTest(size=(width, height)):
                frame = np.full((height, width, 3), 200, dtype=np.uint8)
                app.draw_overlay(frame, 30.0)
                self.assertEqual(frame.shape, (height, width, 3))
                self.assertEqual(frame.dtype, np.uint8)

    def test_labels_have_dark_backing_on_bright_frames(self):
        # Legibility check: on a bright frame the label areas must contain both dark and bright pixels.
        frame = np.full((1080, 1920, 3), 230, dtype=np.uint8)
        app.draw_overlay(frame, 30.0)
        title_band = frame[:80, :700]
        controls_band = frame[-80:, :500]
        for band in (title_band, controls_band):
            self.assertLess(int(band.min()), 120)
            self.assertGreater(int(band.max()), 220)

    def test_overlay_without_measurement(self):
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        app.draw_overlay(frame, None)
        self.assertGreater(int(frame.sum()), 0)


class QuitKeyTests(unittest.TestCase):
    def test_quit_keys(self):
        for key in (ord("q"), ord("Q"), 27):
            self.assertTrue(app.is_quit_key(key))

    def test_non_quit_keys_including_unicode_with_q_low_byte(self):
        for key in (-1, ord("a"), 0x171, 0x151, 0x11B, 0xF700):
            with self.subTest(key=hex(key)):
                self.assertFalse(app.is_quit_key(key))


class CliTests(unittest.TestCase):
    def test_defaults(self):
        args = app.parse_args([])
        self.assertEqual(args.camera_index, 0)
        self.assertIsNone(args.probe_frames)

    def test_probe_and_index(self):
        args = app.parse_args(["--camera-index", "1", "--probe-frames", "30"])
        self.assertEqual((args.camera_index, args.probe_frames), (1, 30))

    def test_rejects_invalid_values(self):
        invalid = (["--camera-index", "-1"], ["--probe-frames", "0"], ["--width", "0", "--height", "10"], ["--width", "640"])
        for argv in invalid:
            with self.subTest(argv=argv), self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
                app.parse_args(argv)


class HostAppHintTests(unittest.TestCase):
    def test_terminal_bundle(self):
        self.assertEqual(app.host_app_hint({"__CFBundleIdentifier": "com.apple.Terminal"}), "Terminal")

    def test_claude_code_is_flagged(self):
        self.assertIn("run this test from Terminal", app.host_app_hint({"CLAUDECODE": "1"}))

    def test_unknown(self):
        self.assertEqual(app.host_app_hint({}), "the app that launched this terminal")


class ProbeTests(unittest.TestCase):
    def test_probe_reads_requested_frames(self):
        source = FakeSource()
        with redirect_stdout(io.StringIO()):
            self.assertEqual(app.run_probe(source, 5), app.EXIT_OK)
        self.assertEqual(source.reads, 5)


class ViewerTests(unittest.TestCase):
    def run_viewer(self, gui, source=None):
        with gui.patch(), redirect_stdout(io.StringIO()):
            return app.run_viewer(source or FakeSource())

    def test_quit_keys_end_the_session(self):
        for key in (ord("q"), ord("Q"), 27):
            with self.subTest(key=key):
                gui = FakeGui(keys=[-1, -1, key])
                self.assertEqual(self.run_viewer(gui), app.EXIT_OK)
                self.assertEqual(gui.frames_shown, 3)
                self.assertEqual(gui.destroyed, 1)

    def test_unicode_key_with_q_low_byte_does_not_quit(self):
        gui = FakeGui(keys=[0x171, -1, ord("q")])
        self.run_viewer(gui)
        self.assertEqual(gui.frames_shown, 3)

    def test_closing_the_window_ends_the_session(self):
        gui = FakeGui(visible=[1.0, 1.0, 0.0])
        self.assertEqual(self.run_viewer(gui), app.EXIT_OK)
        self.assertEqual(gui.frames_shown, 3)

    def test_unsupported_visibility_never_closes_by_itself(self):
        gui = FakeGui(keys=[-1] * 5 + [27], visible=[-1.0] * 10)
        self.run_viewer(gui)
        self.assertEqual(gui.frames_shown, 6)

    def test_window_errors_become_gui_error_and_windows_are_closed(self):
        gui = FakeGui(imshow_error=cv2.error("imshow failed"))
        with self.assertRaises(app.GuiError):
            self.run_viewer(gui)
        self.assertEqual(gui.destroyed, 1)

        with self.assertRaises(app.GuiError):
            self.run_viewer(FakeGui(named_window_error=cv2.error("no display")))


class MainExitPathTests(unittest.TestCase):
    def test_success_releases_once(self):
        code, out, _, cam = run_main([])
        self.assertEqual(code, app.EXIT_OK)
        self.assertEqual(cam.release_count, 1)
        self.assertIn("Camera released.", out)

    def test_probe_mode_opens_no_window(self):
        gui = FakeGui()
        code, out, _, cam = run_main(["--probe-frames", "3"], gui=gui)
        self.assertEqual(code, app.EXIT_OK)
        self.assertEqual(gui.frames_shown, 0)
        self.assertIn("Probe OK", out)
        self.assertEqual(cam.release_count, 1)

    def test_open_failure_shows_help_and_does_not_claim_release(self):
        code, out, err, cam = run_main([], open_error=CameraOpenError("denied"))
        self.assertEqual(code, app.EXIT_CAMERA_ERROR)
        self.assertNotIn("Camera released.", out)
        if sys.platform == "darwin":
            self.assertIn("Privacy & Security > Camera", err)
            self.assertIn("tccutil reset Camera", err)

    def test_not_found_has_no_permission_help(self):
        code, _, err, _ = run_main(["--camera-index", "5"], open_error=CameraNotFoundError("No camera found at index 5."))
        self.assertEqual(code, app.EXIT_CAMERA_ERROR)
        self.assertIn("--camera-index", err)
        self.assertNotIn("Privacy & Security", err)

    def test_lost_camera_during_viewing(self):
        code, out, err, cam = run_main([], read_error=CameraReadError("lost"))
        self.assertEqual(code, app.EXIT_CAMERA_ERROR)
        self.assertIn("lost", err)
        self.assertEqual(cam.release_count, 1)
        self.assertIn("Camera released.", out)

    def test_ctrl_c_during_viewing(self):
        code, out, _, cam = run_main([], read_error=KeyboardInterrupt())
        self.assertEqual(code, app.EXIT_INTERRUPTED)
        self.assertEqual(cam.release_count, 1)

    def test_window_failure(self):
        code, _, err, cam = run_main([], gui=FakeGui(imshow_error=cv2.error("boom")))
        self.assertEqual(code, app.EXIT_GUI_ERROR)
        self.assertIn("[window error]", err)
        self.assertEqual(cam.release_count, 1)

    def test_exit_codes_are_distinct(self):
        codes = {app.EXIT_OK, app.EXIT_GUI_ERROR, app.EXIT_CAMERA_ERROR, app.EXIT_INTERRUPTED, 1, 2}
        self.assertEqual(len(codes), 6)


if __name__ == "__main__":
    unittest.main()
