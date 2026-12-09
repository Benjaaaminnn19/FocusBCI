"""Hardware-free tests for the shared detector constants, the model registry and ModelSpec validation."""

import dataclasses
import hashlib
import json
import re
import unittest

from src.detection.model_file import ModelSpec
from src.detection.registry import KNOWN_MODELS, YOLOX_S
from src.session import detection_schema
from src.session.detection_schema import COCO80_CLASS_NAMES, class_list_sha256


class SchemaConstantsTests(unittest.TestCase):
    def test_class_names(self):
        self.assertEqual(len(COCO80_CLASS_NAMES), 80)
        self.assertEqual(len(set(COCO80_CLASS_NAMES)), 80)
        self.assertTrue(all(name.isascii() and name == name.strip() and name for name in COCO80_CLASS_NAMES))
        for class_id, name in ((0, "person"), (39, "bottle"), (41, "cup"), (60, "dining table"), (73, "book"),
                               (79, "toothbrush")):
            self.assertEqual(COCO80_CLASS_NAMES[class_id], name)

    def test_enumerations(self):
        self.assertEqual(detection_schema.EXCLUDED_CLASSES, ("person",))
        self.assertEqual(detection_schema.TARGET_STATUSES, ("target", "none_at_center", "no_result_yet", "stale_result"))
        self.assertEqual(detection_schema.TARGET_RULES, ("center_px_hit_then_smallest_area_then_confidence",))
        self.assertEqual(detection_schema.POSTPROCESSING_IDS, ("yolox_zoo_single_label_then_exclude_v1",))

    def test_class_list_sha256(self):
        expected = hashlib.sha256("".join(name + "\n" for name in COCO80_CLASS_NAMES).encode("ascii")).hexdigest()
        self.assertEqual(class_list_sha256(), expected)
        swapped = (COCO80_CLASS_NAMES[1], COCO80_CLASS_NAMES[0], *COCO80_CLASS_NAMES[2:])
        self.assertNotEqual(class_list_sha256(swapped), expected)


class RegistryTests(unittest.TestCase):
    def test_single_approved_entry(self):
        self.assertEqual(list(KNOWN_MODELS), ["object_detection_yolox_2022nov.onnx"])
        spec = KNOWN_MODELS["object_detection_yolox_2022nov.onnx"]
        self.assertIs(spec, YOLOX_S)
        self.assertEqual(spec.size_bytes, 35_858_002)
        self.assertRegex(spec.sha256, r"^[0-9a-f]{64}$")
        self.assertEqual(spec.sha256, "c5c2d13e59ae883e6af3b45daea64af4833a4951c92d116ec270d9ddbe998063")
        self.assertTrue(spec.source_url.startswith("https://huggingface.co/opencv/object_detection_yolox/resolve/"))
        self.assertIn("78c368f74ce73ee28fc7a1be418a598c71b58b52", spec.source_url)
        self.assertEqual((spec.license, spec.input_size_px), ("Apache-2.0", (640, 640)))

    def test_settings_and_shared_enumerations(self):
        names = {spec.name for spec in KNOWN_MODELS.values()}
        self.assertEqual(names, set(detection_schema.DETECTOR_MODEL_NAMES))
        for spec in KNOWN_MODELS.values():
            self.assertIs(spec.class_names, COCO80_CLASS_NAMES)
            self.assertIs(spec.excluded_classes, detection_schema.EXCLUDED_CLASSES)
            self.assertEqual(spec.excluded_class_ids, (0,))
            self.assertIn(spec.preprocessing, detection_schema.PREPROCESSING_IDS)
            self.assertIn(spec.postprocessing, detection_schema.POSTPROCESSING_IDS)
            self.assertIn(spec.target_rule, detection_schema.TARGET_RULES)
        self.assertEqual(
            (YOLOX_S.score_threshold, YOLOX_S.nms_iou_threshold, YOLOX_S.candidate_floor, YOLOX_S.pre_nms_top_k,
             YOLOX_S.max_detections, YOLOX_S.max_result_age_s),
            (0.5, 0.5, 0.25, 1000, 100, 1.0),
        )

    def test_read_only_and_without_paths(self):
        with self.assertRaises(TypeError):
            KNOWN_MODELS["x.onnx"] = YOLOX_S
        for key, spec in KNOWN_MODELS.items():
            self.assertEqual(key, spec.file_name)
            self.assertNotRegex(spec.file_name, r"[\\/]")
            fields = spec.session_fields()
            text = json.dumps(fields, allow_nan=False)
            self.assertNotIn("/Users/", text)
            self.assertNotIn("models/", text)
            self.assertEqual(fields["model_file"], spec.file_name)
            self.assertEqual((fields["class_count"], fields["class_list_sha256"]), (80, class_list_sha256()))
            self.assertEqual(fields["excluded_classes"], ["person"])


class ModelSpecValidationTests(unittest.TestCase):
    def test_invalid_specs_are_refused(self):
        changes = (
            {"file_name": "models/x.onnx"}, {"file_name": "a\\b.onnx"}, {"file_name": ""}, {"file_name": ".."},
            {"size_bytes": 0}, {"size_bytes": 1.5}, {"sha256": "C5" * 32}, {"sha256": "abc"},
            {"input_size_px": (640, 600)}, {"excluded_classes": ("nobody",)},
            {"class_names": COCO80_CLASS_NAMES[:-1] + ("person",)},
            {"candidate_floor": 0.6}, {"score_threshold": 1.5}, {"nms_iou_threshold": -0.1},
            {"pre_nms_top_k": 0}, {"max_detections": 0}, {"max_result_age_s": 0.0},
        )
        for change in changes:
            with self.subTest(change=change), self.assertRaises(ValueError):
                dataclasses.replace(YOLOX_S, **change)

    def test_spec_is_frozen(self):
        with self.assertRaises(dataclasses.FrozenInstanceError):
            YOLOX_S.score_threshold = 0.1
        self.assertIsInstance(YOLOX_S, ModelSpec)
        self.assertTrue(re.fullmatch(r"[a-z0-9_]+", YOLOX_S.name))


if __name__ == "__main__":
    unittest.main()
