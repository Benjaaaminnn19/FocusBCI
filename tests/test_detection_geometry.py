"""Hardware-free tests for src/detection/geometry.py: half-open pixel boxes, overlaps and the centre hit."""

import math
import random
import unittest

from src.detection.geometry import area_px, contains_px, intersection_px, iou, to_frame_box
from src.selection.reticle import Reticle

FRAME_SIZES = ((1, 1), (3, 2), (64, 48), (640, 480), (1920, 1080))


def _pixels(box):
    x0, y0, x1, y1 = box
    return {(x, y) for x in range(x0, x1) for y in range(y0, y1)}


class ToFrameBoxTests(unittest.TestCase):
    def test_floor_and_ceil(self):
        self.assertEqual(to_frame_box(10.2, 20.7, 30.1, 40.0, 100, 100), (10, 20, 31, 40))
        self.assertEqual(to_frame_box(10.0, 20.0, 30.0, 40.0, 100, 100), (10, 20, 30, 40))
        self.assertEqual(to_frame_box(10.999, 0.001, 11.001, 0.999, 100, 100), (10, 0, 12, 1))

    def test_clipped_to_the_frame(self):
        self.assertEqual(to_frame_box(-5.5, -0.1, 120.2, 99.9, 100, 80), (0, 0, 100, 80))
        self.assertEqual(to_frame_box(-3.0, -3.0, 5.0, 5.0, 1, 1), (0, 0, 1, 1))
        self.assertEqual(to_frame_box(0.0, 0.0, 0.5, 0.5, 1, 1), (0, 0, 1, 1))

    def test_empty_boxes_are_none(self):
        for box in ((10.0, 10.0, 10.0, 20.0), (10.0, 10.0, 20.0, 10.0), (20.0, 10.0, 10.0, 20.0),
                    (150.0, 10.0, 160.0, 20.0), (-20.0, -20.0, -10.0, -10.0), (10.0, 100.0, 20.0, 120.0)):
            with self.subTest(box=box):
                self.assertIsNone(to_frame_box(*box, 100, 100))

    def test_non_finite_values_are_none(self):
        for position in range(4):
            for bad in (math.nan, math.inf, -math.inf):
                box = [1.0, 2.0, 30.0, 40.0]
                box[position] = bad
                with self.subTest(position=position, value=bad):
                    self.assertIsNone(to_frame_box(*box, 100, 100))

    def test_values_are_plain_ints(self):
        box = to_frame_box(1.5, 2.5, 3.5, 4.5, 10, 10)
        self.assertTrue(all(type(v) is int for v in box))


class OverlapTests(unittest.TestCase):
    def test_intersection_area_and_iou_match_brute_force_pixel_counts(self):
        rng = random.Random(20261123)
        for _ in range(300):
            boxes = []
            for _ in range(2):
                x0, y0 = rng.randrange(0, 12), rng.randrange(0, 12)
                boxes.append((x0, y0, x0 + rng.randrange(0, 8), y0 + rng.randrange(0, 8)))
            a, b = boxes
            pa, pb = _pixels(a), _pixels(b)
            with self.subTest(a=a, b=b):
                self.assertEqual(area_px(a), len(pa))
                self.assertEqual(intersection_px(a, b), len(pa & pb))
                union = len(pa | pb)
                self.assertAlmostEqual(iou(a, b), len(pa & pb) / union if union else 0.0)

    def test_touching_boxes_do_not_overlap(self):
        self.assertEqual(intersection_px((0, 0, 10, 10), (10, 0, 20, 10)), 0)
        self.assertEqual(intersection_px((0, 0, 10, 10), (0, 10, 10, 20)), 0)
        self.assertEqual(intersection_px((0, 0, 10, 10), (10, 10, 20, 20)), 0)
        self.assertEqual(iou((0, 0, 10, 10), (10, 0, 20, 10)), 0.0)

    def test_iou_values(self):
        self.assertEqual(iou((0, 0, 10, 10), (0, 0, 10, 10)), 1.0)
        self.assertAlmostEqual(iou((0, 0, 10, 10), (5, 0, 15, 10)), 50 / 150)
        self.assertEqual(iou((0, 0, 0, 0), (0, 0, 0, 0)), 0.0)
        self.assertAlmostEqual(iou((0.0, 0.0, 2.0, 2.0), (1.0, 0.0, 3.0, 2.0)), 2 / 6)

    def test_integer_boxes_give_integer_areas(self):
        self.assertIs(type(intersection_px((0, 0, 10, 10), (5, 5, 20, 20))), int)
        self.assertIs(type(area_px((0, 0, 10, 10))), int)


class CentreHitTests(unittest.TestCase):
    def test_boundaries_at_1920x1080(self):
        reticle = Reticle.from_frame_size(1920, 1080)
        centre = reticle.center_px
        self.assertEqual(centre, (960, 540))
        self.assertEqual(reticle.roi_box_px, (852, 432, 1068, 648))
        self.assertTrue(contains_px((960, 500, 1000, 600), centre))  # x0 == cx: hit
        self.assertFalse(contains_px((900, 500, 960, 600), centre))  # x1 == cx: no hit
        self.assertFalse(contains_px((961, 500, 1000, 600), centre))  # x0 == cx + 1: no hit
        self.assertTrue(contains_px((900, 540, 1000, 600), centre))
        self.assertFalse(contains_px((900, 500, 1000, 540), centre))
        self.assertFalse(contains_px((900, 541, 1000, 600), centre))

    def test_frame_sizes(self):
        for width, height in FRAME_SIZES:
            reticle = Reticle.from_frame_size(width, height)
            cx, cy = reticle.center_px
            with self.subTest(size=(width, height)):
                self.assertTrue(contains_px(reticle.roi_box_px, (cx, cy)))
                self.assertTrue(contains_px((0, 0, width, height), (cx, cy)))
                self.assertTrue(contains_px((cx, cy, cx + 1, cy + 1), (cx, cy)))
                self.assertFalse(contains_px((0, 0, cx, height), (cx, cy)))
                self.assertFalse(contains_px((0, 0, width, cy), (cx, cy)))
                self.assertEqual(to_frame_box(-1.0, -1.0, width + 1.0, height + 1.0, width, height), (0, 0, width, height))


if __name__ == "__main__":
    unittest.main()
