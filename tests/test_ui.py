"""Hardware-free tests for src/ui: the Phase 1 extraction contract, the HUD and the reticle drawing."""

import ast
import builtins
import hashlib
import io
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

import cv2
import numpy as np

from src import camera_test
from src.selection.reticle import Reticle
from src.ui import cli, overlay, window
from tests.fakes import FakeGui

SRC = Path(__file__).resolve().parents[1] / "src"

# SHA-256 of camera_test.draw_overlay output, recorded from the Phase 1 code BEFORE the helpers
# were moved to src/ui (opencv-python 5.1.0.95, numpy 2.5.5). They prove the move changed no pixel.
PHASE1_OVERLAY_HASHES = {
    ((640, 480), 200, 30.0): "e916a02f0fb0b2ef3380079bd5e79c8f1006472c690073805192582bf6c71afb",
    ((640, 480), 200, None): "29988720855be16ea426a2c5d966ae1b2b8684295cebb107fae88ce4f634f3fd",
    ((1920, 1080), 230, 30.0): "dcaa39fc4e055fcfee2a8fa92eba0de072b03b02714bea23b5b312baf80ea9ef",
    ((320, 240), 0, 12.34): "2720d1d038017ef48e7ff82edb1ceeb35f4fb6cac29c749ba599d2eb1e1c8184",
}


def _frame(size, fill):
    width, height = size
    return np.full((height, width, 3), fill, dtype=np.uint8)


class ExtractionContractTests(unittest.TestCase):
    def test_camera_test_reexports_the_same_objects(self):
        pairs = {
            "GuiError": window, "QUIT_KEYS": window, "is_quit_key": window,
            "format_fps": overlay,
            "host_app_hint": cli, "permission_help": cli,
            "EXIT_OK": cli, "EXIT_GUI_ERROR": cli, "EXIT_CAMERA_ERROR": cli, "EXIT_INTERRUPTED": cli,
        }
        for name, module in pairs.items():
            with self.subTest(name=name):
                self.assertIs(getattr(camera_test, name), getattr(module, name))

    def test_overlay_pixels_identical_to_phase1(self):
        for (size, fill, fps), expected in PHASE1_OVERLAY_HASHES.items():
            with self.subTest(size=size, fps=fps):
                frame = _frame(size, fill)
                camera_test.draw_overlay(frame, fps)
                self.assertEqual(hashlib.sha256(frame.tobytes()).hexdigest(), expected)

    def test_ui_imports_cv2_as_a_module_and_never_session(self):
        for path in (SRC / "ui").glob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                names = []
                if isinstance(node, ast.Import):
                    names = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom):
                    self.assertNotEqual((node.module or "").split(".")[0], "cv2", path.name)  # tests patch cv2 attributes
                    names = [node.module or ""]
                    if node.module == "src":
                        names += [f"src.{alias.name}" for alias in node.names]
                for name in names:
                    with self.subTest(file=path.name, module=name):
                        self.assertFalse(name.startswith(("src.session", "src.camera_test", "src.target_selection")))

    def test_no_source_file_can_write_images_or_video(self):
        forbidden = {"imwrite", "imwritemulti", "imencode", "VideoWriter", "VideoWriter_fourcc"}
        for path in SRC.rglob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            used = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
            used |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
            with self.subTest(file=str(path.relative_to(SRC))):
                self.assertFalse(used & forbidden)

    def test_camera_test_writes_no_file(self):
        real_os_open, real_open = os.open, builtins.open

        def guarded_os_open(path, flags, *args, **kwargs):
            if flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND):
                raise AssertionError(f"camera_test tried to write {path}")
            return real_os_open(path, flags, *args, **kwargs)

        def guarded_open(file, mode="r", *args, **kwargs):
            if any(flag in mode for flag in "wax+"):
                raise AssertionError(f"camera_test tried to write {file}")
            return real_open(file, mode, *args, **kwargs)

        def no_image_writes(*args, **kwargs):
            raise AssertionError("camera_test tried to write an image or video")

        class OneFrameCamera:
            def __init__(self, config):
                self.is_open, self.resolution, self.backend_name = False, None, "fake"

            def open(self):
                self.is_open, self.resolution = True, (64, 48)

            def read(self):
                return np.zeros((48, 64, 3), dtype=np.uint8)

            def release(self):
                self.is_open = False

        gui = FakeGui(keys=[-1, ord("q")])
        with gui.patch(), mock.patch.object(camera_test, "Camera", OneFrameCamera), \
                mock.patch("os.open", guarded_os_open), mock.patch("builtins.open", guarded_open), \
                mock.patch("io.open", guarded_open), \
                mock.patch.multiple(cv2, imwrite=no_image_writes, VideoWriter=no_image_writes), \
                redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(camera_test.main([]), camera_test.EXIT_OK)


class HudTests(unittest.TestCase):
    def test_hud_without_status_equals_phase1_overlay(self):
        a, b = _frame((640, 480), 120), _frame((640, 480), 120)
        camera_test.draw_overlay(a, 30.0)
        overlay.draw_hud(b, title=camera_test.TITLE_TEXT, fps=30.0, controls=camera_test.CONTROLS_TEXT)
        self.assertTrue(np.array_equal(a, b))

    def test_status_is_drawn_bottom_right(self):
        plain, with_status = _frame((1280, 720), 200), _frame((1280, 720), 200)
        overlay.draw_hud(plain, title="T", fps=None, controls="C")
        overlay.draw_hud(with_status, title="T", fps=None, controls="C", status="Selections: 3 | Log: on")
        changed = np.argwhere(np.any(plain != with_status, axis=2))
        self.assertGreater(len(changed), 0)
        self.assertGreater(changed[:, 0].min(), 720 * 0.8)  # rows: bottom band
        self.assertGreater(changed[:, 1].min(), 1280 * 0.5)  # columns: right half

    CONTROLS, STATUS = "F: select   Q / ESC: quit", "Selections: 12 | Log: on"

    def _status_pixels(self, size):
        plain, with_status = _frame(size, 200), _frame(size, 200)
        overlay.draw_hud(plain, title="T", fps=None, controls=self.CONTROLS)
        overlay.draw_hud(with_status, title="T", fps=None, controls=self.CONTROLS, status=self.STATUS)
        return np.argwhere(np.any(plain != with_status, axis=2))

    def _controls_box(self, size):
        """Top row and right column of the controls' darkened box, computed as draw_hud/draw_label do."""
        width, height = size
        small = max(0.45, min(1.0, width / 1280 * 0.7)) * 0.85
        margin = max(8, int(width * 0.015))
        (text_w, text_h), baseline = cv2.getTextSize(self.CONTROLS, overlay.FONT, small, overlay.THICKNESS)
        pad = max(3, round(text_h * 0.35))
        return height - margin - baseline - text_h - pad, margin + text_w + pad

    def test_status_shares_the_bottom_line_when_it_fits(self):
        for size in ((320, 240), (640, 480), (1280, 720)):
            with self.subTest(size=size):
                changed = self._status_pixels(size)
                box_top, box_right = self._controls_box(size)
                self.assertGreaterEqual(changed[:, 0].min(), box_top)  # same line as the controls
                self.assertGreater(changed[:, 1].min(), box_right)  # to their right, no overlap

    def test_status_moves_above_controls_on_narrow_frames(self):
        changed = self._status_pixels((200, 150))
        box_top, _ = self._controls_box((200, 150))
        self.assertGreater(len(changed), 0)
        self.assertLess(changed[:, 0].max(), box_top)  # entirely above the controls' box


class WindowHelperTests(unittest.TestCase):
    def test_close_watcher_trusts_hidden_only_after_visible(self):
        gui = FakeGui(visible=[-1.0, 1.0, 1.0, 0.0])
        with gui.patch():
            watcher = window.WindowCloseWatcher("w")
            self.assertEqual([watcher.closed() for _ in range(4)], [False, False, False, True])

    def test_unsupported_property_never_closes(self):
        gui = FakeGui(visible=[-1.0] * 5)
        with gui.patch():
            watcher = window.WindowCloseWatcher("w")
            self.assertFalse(any(watcher.closed() for _ in range(5)))


class ReticleDrawingTests(unittest.TestCase):
    SIZES = ((64, 48), (320, 240), (640, 480), (641, 479), (1280, 720), (1920, 1080))

    def _changed(self, size, highlighted, fill=90):
        reticle = Reticle.from_frame_size(*size)
        frame = _frame(size, fill)
        overlay.draw_reticle(frame, reticle, highlighted)
        return reticle, frame, np.argwhere(np.any(frame != fill, axis=2))

    def test_reticle_stays_in_its_box_and_keeps_the_centre_clear(self):
        for size in self.SIZES:
            for highlighted in (False, True):
                with self.subTest(size=size, highlighted=highlighted):
                    reticle, frame, changed = self._changed(size, highlighted)
                    self.assertEqual(frame.shape, (size[1], size[0], 3))
                    self.assertEqual(frame.dtype, np.uint8)
                    self.assertGreater(len(changed), 0)
                    x0, y0, x1, y1 = reticle.roi_box_px
                    ys, xs = changed[:, 0], changed[:, 1]
                    self.assertTrue((xs >= x0 - 1).all() and (xs <= x1).all())
                    self.assertTrue((ys >= y0 - 1).all() and (ys <= y1).all())
                    cx, cy = reticle.center_px
                    gap = max(1, reticle.roi_side_px // 8)
                    near_centre = (np.abs(xs - cx) <= gap - 1) & (np.abs(ys - cy) <= gap - 1)
                    self.assertFalse(near_centre.any())

    def test_highlight_differs_in_colour_and_thickness(self):
        for size in self.SIZES:
            with self.subTest(size=size):
                _, idle, idle_changed = self._changed(size, False)
                reticle, lit, lit_changed = self._changed(size, True)
                self.assertFalse(np.array_equal(idle, lit))
                self.assertGreater(len(lit_changed), len(idle_changed))
                self.assertTrue((lit == overlay.RETICLE_HIGHLIGHT_COLOR).all(axis=2).any())
                bar = max(1, min(size) // 240)
                idle_leg = overlay.reticle_rects(reticle, False)[4]  # top-left horizontal corner leg
                lit_leg = overlay.reticle_rects(reticle, True)[4]
                self.assertEqual(idle_leg[3] - idle_leg[1] + 1, bar)
                self.assertEqual(lit_leg[3] - lit_leg[1] + 1, 2 * bar)

    def test_tiny_frames_do_not_raise(self):
        for size in ((1, 1), (3, 3), (2, 7)):
            with self.subTest(size=size):
                frame = _frame(size, 0)
                overlay.draw_reticle(frame, Reticle.from_frame_size(*size), True)
                self.assertEqual(frame.shape, (size[1], size[0], 3))


if __name__ == "__main__":
    unittest.main()
