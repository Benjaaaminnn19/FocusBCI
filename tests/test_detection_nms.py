"""Hardware-free tests for the pure-Python per-class NMS and for threshold invariance of the post-processing."""

import dataclasses
import random
import unittest

import numpy as np

from src.detection.geometry import iou
from src.detection.nms import nms_per_class
from src.detection.registry import YOLOX_S
from src.detection.yolox_decode import anchor_grid, postprocess

GRIDS, STRIDES = anchor_grid(YOLOX_S.input_size_px)


class NmsTests(unittest.TestCase):
    def test_hand_computed_cases(self):
        a, b = (0.0, 0.0, 10.0, 10.0), (1.0, 0.0, 11.0, 10.0)  # IoU 90 / 110
        self.assertEqual(nms_per_class([b, a], [0.8, 0.9], [41, 41], 0.5), [1])
        self.assertEqual(sorted(nms_per_class([a, b], [0.9, 0.8], [41, 39], 0.5)), [0, 1])  # other class
        half = (0.0, 0.0, 10.0, 5.0)  # IoU exactly 0.5 is kept (suppression needs IoU > threshold)
        self.assertEqual(nms_per_class([a, half], [0.9, 0.8], [41, 41], 0.5), [0, 1])
        self.assertEqual(nms_per_class([], [], [], 0.5), [])

    def test_greedy_chain(self):
        boxes = [(0, 0, 10, 10), (5, 0, 15, 10), (10, 0, 20, 10)]  # IoU(0,1) = IoU(1,2) = 1/3, IoU(0,2) = 0
        self.assertEqual(nms_per_class(boxes, [0.9, 0.8, 0.7], [1, 1, 1], 0.3), [0, 2])

    def test_kept_in_score_order(self):
        boxes = [(0, 0, 1, 1), (10, 10, 11, 11), (20, 20, 21, 21)]
        self.assertEqual(nms_per_class(boxes, [0.3, 0.9, 0.6], [1, 2, 3], 0.5), [1, 2, 0])

    def test_deterministic_and_order_invariant(self):
        rng = random.Random(7)
        items = []
        for _ in range(60):
            x, y = rng.uniform(0, 100), rng.uniform(0, 100)
            items.append(((x, y, x + rng.uniform(1, 30), y + rng.uniform(1, 30)), round(rng.uniform(0.25, 1), 2), rng.choice([1, 2])))

        def kept(order):
            boxes, scores, classes = zip(*order)
            return {order[i] for i in nms_per_class(boxes, scores, classes, 0.5)}

        reference = kept(items)
        for _ in range(10):
            shuffled = items[:]
            rng.shuffle(shuffled)
            self.assertEqual(kept(shuffled), reference)

    def test_suppression_only_by_a_kept_box_with_at_least_the_same_score(self):
        rng = random.Random(11)
        boxes, scores, classes = [], [], []
        for _ in range(80):
            x, y = rng.uniform(0, 60), rng.uniform(0, 60)
            boxes.append((x, y, x + rng.uniform(5, 25), y + rng.uniform(5, 25)))
            scores.append(rng.uniform(0, 1))
            classes.append(rng.choice([1, 2, 3]))
        kept = nms_per_class(boxes, scores, classes, 0.5)
        for i in kept:
            for j in kept:
                if i < j and classes[i] == classes[j]:
                    self.assertLessEqual(iou(boxes[i], boxes[j]), 0.5)
        for j in set(range(len(boxes))) - set(kept):
            self.assertTrue(any(classes[i] == classes[j] and scores[i] >= scores[j] and iou(boxes[i], boxes[j]) > 0.5
                                for i in kept))

    def test_lengths_must_match(self):
        with self.assertRaises(ValueError):
            nms_per_class([(0, 0, 1, 1)], [0.5, 0.6], [1], 0.5)


class ThresholdInvarianceTests(unittest.TestCase):
    """A lower floor or the top-k cap never changes the detections at or above score_threshold."""

    @staticmethod
    def _random_output(seed: int) -> np.ndarray:
        rng = np.random.default_rng(seed)
        dets = np.zeros((8400, 85), dtype=np.float32)
        chosen = rng.choice(8400, size=400, replace=False)
        dets[chosen, :2] = rng.uniform(0, 1, (400, 2))
        dets[chosen, 2:4] = rng.uniform(0, 2.5, (400, 2))
        dets[chosen, 4] = rng.uniform(0.3, 1, 400)
        dets[chosen, 5 + rng.integers(0, 80, 400)] = rng.uniform(0, 1, 400)
        return dets

    def test_lower_floor_and_top_k(self):
        for seed in range(6):
            dets = self._random_output(seed)
            for top_k in (5, 40, 1000):
                low = dataclasses.replace(YOLOX_S, candidate_floor=0.25, pre_nms_top_k=top_k)
                high = dataclasses.replace(YOLOX_S, candidate_floor=YOLOX_S.score_threshold, pre_nms_top_k=top_k)
                kwargs = {"grids": GRIDS, "strides": STRIDES, "ratio": 1.0, "frame_size_px": (640, 640)}
                with_low = postprocess(dets, spec=low, **kwargs)
                with_high = postprocess(dets, spec=high, **kwargs)
                with self.subTest(seed=seed, top_k=top_k):
                    above = tuple(d for d in with_low if d.score >= YOLOX_S.score_threshold)
                    self.assertEqual(above, with_high)
                    self.assertTrue(all(d.score >= 0.25 for d in with_low))


if __name__ == "__main__":
    unittest.main()
