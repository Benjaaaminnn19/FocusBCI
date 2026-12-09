"""Hardware-free tests for the object-under-reticle rule R1a, its statuses and the overlay text."""

import dataclasses
import itertools
import json
import unittest

from src.detection.target import (
    STATUS_NO_RESULT_YET,
    STATUS_NONE_AT_CENTER,
    STATUS_STALE_RESULT,
    STATUS_TARGET,
    TARGET_RULE,
    choose_target,
    format_target,
)
from src.selection.reticle import Reticle
from src.session import detection_schema
from tests.fakes import make_detection, make_result

RETICLE = Reticle.from_frame_size(1920, 1080)
T0 = 1e6


def choose(detections, *, t_now=T0 + 0.1, result_size=(1920, 1080), reticle=RETICLE, **settings):
    options = {"max_result_age_s": 1.0, "score_threshold": 0.5, "candidate_floor": 0.25, **settings}
    result = make_result(detections, frame_size_px=result_size, t_frame_read_end=T0)
    return choose_target(result, center_px=reticle.center_px, roi_box_px=reticle.roi_box_px,
                         frame_size_px=reticle.frame_size_px, t_now=t_now, **options)


class RuleTests(unittest.TestCase):
    def test_rule_and_statuses_come_from_the_shared_schema(self):
        self.assertEqual(TARGET_RULE, detection_schema.TARGET_RULES[0])
        self.assertEqual((STATUS_TARGET, STATUS_NONE_AT_CENTER, STATUS_NO_RESULT_YET, STATUS_STALE_RESULT),
                         detection_schema.TARGET_STATUSES)

    def test_cup_beats_dining_table(self):
        cup = make_detection("cup", (900, 480, 1000, 600), 0.6)
        table = make_detection("dining table", (0, 500, 1920, 1080), 0.9)
        choice = choose([table, cup])
        self.assertEqual((choice.status, choice.target), (STATUS_TARGET, cup))
        overlaps = {c.detection.label: (c.intersection_px, c.hits_center) for c in choice.candidates}
        self.assertEqual(overlaps, {"cup": (12_000, True), "dining table": (31_968, True)})

    def test_tie_rules(self):
        same_area_low = make_detection("cup", (950, 530, 970, 550), 0.6)
        same_area_high = make_detection("bottle", (955, 535, 975, 555), 0.8)
        self.assertEqual(choose([same_area_low, same_area_high]).target, same_area_high)  # then -score
        bottle = make_detection("bottle", (950, 530, 970, 550), 0.7)
        cup = make_detection("cup", (955, 535, 975, 555), 0.7)
        self.assertEqual(choose([cup, bottle]).target, bottle)  # then the lower class id
        left = make_detection("cup", (950, 530, 970, 550), 0.7)
        right = make_detection("cup", (955, 535, 975, 555), 0.7)
        self.assertEqual(choose([right, left]).target, left)  # then the smaller box tuple

    def test_choice_does_not_depend_on_input_order(self):
        detections = [
            make_detection("cup", (900, 480, 1000, 600), 0.6),
            make_detection("bottle", (940, 500, 1040, 620), 0.6),
            make_detection("dining table", (0, 500, 1920, 1080), 0.9),
            make_detection("book", (959, 539, 961, 541), 0.55),
        ]
        targets = {choose(list(order)).target for order in itertools.permutations(detections)}
        self.assertEqual(targets, {detections[3]})

    def test_eligibility_and_candidates(self):
        below_threshold = make_detection("cup", (900, 480, 1000, 600), 0.4)
        choice = choose([below_threshold])
        self.assertEqual((choice.status, choice.target), (STATUS_NONE_AT_CENTER, None))
        self.assertEqual([c.detection for c in choice.candidates], [below_threshold])
        self.assertEqual(choose([make_detection("cup", (900, 480, 1000, 600), 0.2)]).candidates, ())
        off_centre = make_detection("cup", (860, 440, 950, 530), 0.9)
        choice = choose([off_centre])
        self.assertEqual(choice.status, STATUS_NONE_AT_CENTER)
        self.assertEqual([(c.hits_center, c.intersection_px) for c in choice.candidates], [(False, 90 * 90)])
        outside_roi = make_detection("cup", (0, 0, 100, 100), 0.9)
        self.assertEqual(choose([outside_roi]).candidates, ())
        touching_roi = make_detection("cup", (1068, 432, 1200, 648), 0.9)
        self.assertEqual(choose([touching_roi]).candidates, ())

    def test_excluded_class_is_ignored_even_if_a_detector_returns_it(self):
        person = make_detection("person", (0, 0, 1920, 1080), 0.99)
        self.assertEqual(person.class_id, 0)
        choice = choose([person])
        self.assertEqual((choice.status, choice.target, choice.candidates), (STATUS_NONE_AT_CENTER, None, ()))
        cup = make_detection("cup", (900, 480, 1000, 600), 0.6)
        choice = choose([person, cup])
        self.assertEqual(choice.target, cup)
        self.assertNotIn("person", json.dumps(choice.selection_fields(T0 + 0.2)))


class StatusTests(unittest.TestCase):
    def test_no_result_yet(self):
        choice = choose_target(None, center_px=(960, 540), roi_box_px=(852, 432, 1068, 648), frame_size_px=(1920, 1080),
                               t_now=T0, max_result_age_s=1.0, score_threshold=0.5, candidate_floor=0.25)
        self.assertEqual((choice.status, choice.target, choice.result, choice.candidates), (STATUS_NO_RESULT_YET, None, None, ()))
        self.assertEqual(choice.selection_fields(T0 + 1.0), {
            "target_status": "no_result_yet", "target": None, "inference_index": None, "result_frame_index": None,
            "result_age_at_frame_s": None, "result_age_at_key_s": None, "candidates": [],
        })

    def test_stale_exactly_when_the_age_exceeds_the_maximum(self):
        cup = make_detection("cup", (900, 480, 1000, 600), 0.6)
        at_limit = choose([cup], t_now=T0 + 1.0)
        self.assertEqual((at_limit.status, at_limit.result_age_at_frame_s), (STATUS_TARGET, 1.0))
        stale = choose([cup], t_now=T0 + 1.0 + 1e-6)
        self.assertEqual((stale.status, stale.target), (STATUS_STALE_RESULT, None))
        self.assertGreater(stale.result_age_at_frame_s, 1.0)
        self.assertEqual([c.detection for c in stale.candidates], [cup])
        fields = stale.selection_fields(T0 + 1.5)
        self.assertEqual((fields["inference_index"], fields["result_frame_index"], fields["target"]), (1, 0, None))

    def test_stale_when_the_frame_size_differs(self):
        cup = make_detection("cup", (900, 480, 1000, 600), 0.6)
        choice = choose([cup], result_size=(1280, 720))
        self.assertEqual((choice.status, choice.target, choice.candidates), (STATUS_STALE_RESULT, None, ()))
        self.assertIsNotNone(choice.result_age_at_frame_s)

    def test_selection_fields_are_strict_json(self):
        cup = make_detection("cup", (900, 480, 1000, 600), 0.6)
        choice = choose([cup], t_now=T0 + 0.25)
        fields = choice.selection_fields(T0 + 0.5)
        self.assertEqual(set(fields), {"target_status", "target", "inference_index", "result_frame_index",
                                       "result_age_at_frame_s", "result_age_at_key_s", "candidates"})
        self.assertEqual(fields["target"], {"class_id": 41, "label": "cup", "score": 0.6, "box_px": [900, 480, 1000, 600]})
        self.assertEqual((fields["result_age_at_frame_s"], fields["result_age_at_key_s"]), (0.25, 0.5))
        self.assertEqual(set(fields["candidates"][0]), {"class_id", "label", "score", "box_px", "intersection_px", "hits_center"})
        self.assertEqual(json.loads(json.dumps(fields, allow_nan=False)), fields)

    def test_choice_is_immutable(self):
        choice = choose([])
        with self.assertRaises(dataclasses.FrozenInstanceError):
            choice.status = STATUS_TARGET


class FormatTargetTests(unittest.TestCase):
    def test_texts(self):
        cup = make_detection("cup", (900, 480, 1000, 600), 0.6)
        self.assertEqual(format_target(choose([cup])), "Object: cup")
        self.assertEqual(format_target(choose([])), "Object: none")
        self.assertEqual(format_target(choose([cup], t_now=T0 + 2.0)), "Object: -- (stale)")
        none_yet = choose_target(None, center_px=(1, 1), roi_box_px=(0, 0, 2, 2), frame_size_px=(3, 2), t_now=T0,
                                 max_result_age_s=1.0, score_threshold=0.5, candidate_floor=0.25)
        self.assertEqual(format_target(none_yet), "Object: --")

    def test_small_frames(self):
        for width, height in ((1, 1), (3, 2), (64, 48), (640, 480)):
            reticle = Reticle.from_frame_size(width, height)
            whole = make_detection("cup", (0, 0, width, height), 0.9)
            with self.subTest(size=(width, height)):
                choice = choose([whole], result_size=(width, height), reticle=reticle)
                self.assertEqual((choice.status, choice.target), (STATUS_TARGET, whole))
                self.assertEqual(choice.candidates[0].intersection_px, reticle.roi_side_px ** 2)


if __name__ == "__main__":
    unittest.main()
