"""Hardware-free tests for the reticle geometry and the F-key proxy (src/selection)."""

import ast
import unittest
from pathlib import Path

from src.selection.focus_key import FOCUS_KEYS, REFRACTORY_RULE, FocusKeyFilter, is_focus_key
from src.selection.reticle import ROI_FRACTION, Reticle

SRC = Path(__file__).resolve().parents[1] / "src"


class ReticleGeometryTests(unittest.TestCase):
    SIZES = ((640, 480), (641, 479), (1920, 1080), (1280, 720), (320, 240), (64, 48), (3, 3), (1, 1), (2, 7))

    def test_box_is_half_open_square_inside_the_frame(self):
        for width, height in self.SIZES:
            with self.subTest(size=(width, height)):
                reticle = Reticle.from_frame_size(width, height)
                x0, y0, x1, y1 = reticle.roi_box_px
                side = reticle.roi_side_px
                self.assertEqual((x1 - x0, y1 - y0), (side, side))
                self.assertTrue(0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height)
                cx, cy = reticle.center_px
                self.assertTrue(x0 <= cx < x1 and y0 <= cy < y1)

    def test_side_formula_and_centre(self):
        reticle = Reticle.from_frame_size(640, 480)
        self.assertEqual(reticle.roi_side_px, 96)  # round(0.2 * 480)
        self.assertEqual(reticle.center_px, (320, 240))
        self.assertEqual(reticle.center_norm, (0.5, 0.5))
        self.assertEqual(reticle.roi_box_px, (272, 192, 368, 288))
        odd = Reticle.from_frame_size(641, 479)
        self.assertEqual(odd.center_px, (320, 239))
        self.assertAlmostEqual(odd.center_norm[0], 320 / 641)

    def test_record_is_json_ready(self):
        record = Reticle.from_frame_size(640, 480).as_record()
        self.assertEqual(record["roi_box_px"], [272, 192, 368, 288])
        self.assertEqual(record["frame_size_px"], [640, 480])
        self.assertEqual(record["roi_fraction"], ROI_FRACTION)
        self.assertTrue(all(isinstance(v, (list, int, float)) for v in record.values()))

    def test_invalid_values_raise(self):
        for args in ((0, 10), (10, 0), (10, 10, 0.0), (10, 10, 1.5), (10, 10, -0.1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                Reticle.from_frame_size(*args)


class FocusKeyTests(unittest.TestCase):
    def test_focus_keys(self):
        self.assertEqual(FOCUS_KEYS, {0x66, 0x46})
        self.assertTrue(is_focus_key(ord("f")) and is_focus_key(ord("F")))

    def test_no_masking_of_wider_key_codes(self):
        for key in (0x166, 0x146, 0x06, 0x192, 0x430, 0xF700, -1, ord("q"), 27):
            with self.subTest(key=hex(key)):
                self.assertFalse(is_focus_key(key))


class FocusKeyFilterTests(unittest.TestCase):
    def test_first_event_accepted_and_gap_boundary(self):
        filt = FocusKeyFilter(0.5)
        first = filt.register(10.0)
        self.assertEqual((first.accepted, first.reject_reason, first.gap_s), (True, None, None))
        self.assertTrue(filt.register(10.5).accepted)  # gap == refractory is accepted
        rejected = filt.register(10.999)
        self.assertEqual((rejected.accepted, rejected.reject_reason), (False, "refractory"))
        self.assertAlmostEqual(rejected.gap_s, 0.499)

    def test_held_key_yields_one_selection(self):
        # A press followed by auto-repeat every 30 ms: the gap is measured from ANY previous F
        # event, so the repeats never re-arm the filter.
        filt = FocusKeyFilter(0.5)
        decisions = [filt.register(1.0 + 0.03 * i) for i in range(50)]
        self.assertEqual(sum(d.accepted for d in decisions), 1)
        self.assertTrue(filt.register(1.0 + 0.03 * 49 + 0.6).accepted)

    def test_zero_refractory_accepts_everything(self):
        filt = FocusKeyFilter(0.0)
        self.assertTrue(all(filt.register(t).accepted for t in (0.0, 0.0, 0.001, 0.002)))

    def test_invalid_refractory_raises(self):
        for value in (-0.001, 5.001):
            with self.subTest(value=value), self.assertRaises(ValueError):
                FocusKeyFilter(value)
        self.assertEqual(FocusKeyFilter.RULE, REFRACTORY_RULE)


class LayeringTests(unittest.TestCase):
    def test_selection_and_session_use_the_standard_library_only(self):
        for package in ("selection", "session"):
            for path in (SRC / package).glob("*.py"):
                tree = ast.parse(path.read_text(encoding="utf-8"))
                for node in ast.walk(tree):
                    names = []
                    if isinstance(node, ast.Import):
                        names = [alias.name for alias in node.names]
                    elif isinstance(node, ast.ImportFrom):
                        names = [node.module or ""]
                    for name in names:
                        with self.subTest(file=path.name, module=name):
                            root = name.split(".")[0]
                            self.assertNotIn(root, {"cv2", "numpy"})
                            self.assertFalse(name.startswith(("src.ui", "src.vision", "src.camera_test", "src.target_selection")))


if __name__ == "__main__":
    unittest.main()
