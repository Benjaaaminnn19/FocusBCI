"""Hardware-free tests for YOLOX decoding, the result types and the OpenCV DNN wrapper.

Only synthetic arrays are used. ``cv2.dnn.readNetFromONNX`` is replaced by a fake net, so no model
file is read or needed and no network is parsed.
"""

import dataclasses
import json
import math
import unittest
from pathlib import Path
from unittest import mock

import cv2
import numpy as np

from src.detection.opencv_dnn import OpenCvDnnDetector, letterbox, preprocess
from src.detection.registry import YOLOX_S
from src.detection.result import Detection, DetectionResult, InferenceError, ModelLoadError
from src.detection.target import choose_target
from src.detection.yolox_decode import anchor_grid, output_matrix, postprocess
from src.selection.reticle import Reticle
from tests.fakes import make_detection

GRIDS, STRIDES = anchor_grid(YOLOX_S.input_size_px)
CUP, BOTTLE, PERSON = 41, 39, 0
SECRET = "Fake Person Camera"


def anchor_index(stride: int, x: int, y: int) -> int:
    offset = {8: 0, 16: 80 * 80, 32: 80 * 80 + 40 * 40}[stride]
    return offset + y * (640 // stride) + x


def blank() -> np.ndarray:
    return np.zeros((8400, 85), dtype=np.float32)


def set_anchor(dets, index, *, xy=(0.0, 0.0), wh=(0.0, 0.0), obj=1.0, classes=None):
    dets[index, 0:2] = xy
    dets[index, 2:4] = wh
    dets[index, 4] = obj
    for class_id, value in (classes or {}).items():
        dets[index, 5 + class_id] = value


def run(dets, *, spec=YOLOX_S, ratio=1.0, frame_size_px=(640, 640)):
    return postprocess(dets, grids=GRIDS, strides=STRIDES, spec=spec, ratio=ratio, frame_size_px=frame_size_px)


def f32_product(a: float, b: float) -> float:
    return float(np.float32(a) * np.float32(b))


class AnchorGridTests(unittest.TestCase):
    def test_layout_matches_the_zoo(self):
        self.assertEqual((GRIDS.shape, STRIDES.shape), ((8400, 2), (8400, 1)))
        self.assertEqual(GRIDS[1].tolist(), [1, 0])  # x varies fastest
        self.assertEqual(GRIDS[80].tolist(), [0, 1])
        for stride, x, y in ((8, 3, 2), (16, 5, 7), (32, 19, 19)):
            index = anchor_index(stride, x, y)
            self.assertEqual((GRIDS[index].tolist(), int(STRIDES[index, 0])), ([x, y], stride))


class DecodeTests(unittest.TestCase):
    def test_one_known_anchor_per_stride(self):
        dets = blank()
        set_anchor(dets, anchor_index(8, 3, 2), xy=(0.5, 0.25), obj=0.9, classes={CUP: 0.8})
        set_anchor(dets, anchor_index(16, 5, 7), obj=0.9, classes={BOTTLE: 0.7})
        set_anchor(dets, anchor_index(32, 19, 19), xy=(0.5, 0.5), obj=0.6, classes={73: 1.0})
        found = {d.class_id: (d.box_px, d.score) for d in run(dets)}
        self.assertEqual(found, {
            CUP: ((24, 14, 32, 22), f32_product(0.9, 0.8)),
            BOTTLE: ((72, 104, 88, 120), f32_product(0.9, 0.7)),
            73: ((608, 608, 640, 640), f32_product(0.6, 1.0)),
        })

    def test_unletterbox_at_ratio_one_third_and_one(self):
        dets = blank()
        set_anchor(dets, anchor_index(32, 10, 5), xy=(0.0, 0.5), classes={CUP: 0.9})  # model box (304, 160, 336, 192)
        ratio = min(640 / 1080, 640 / 1920)
        (detection,) = run(dets, ratio=ratio, frame_size_px=(1920, 1080))
        self.assertEqual(detection.box_px, (912, 480, 1008, 576))
        (same,) = run(dets, ratio=1.0, frame_size_px=(640, 480))
        self.assertEqual(same.box_px, (304, 160, 336, 192))

    def test_anchor_whose_best_class_is_person_is_dropped_not_relabelled(self):
        dets = blank()
        set_anchor(dets, anchor_index(8, 10, 10), classes={PERSON: 0.9, CUP: 0.7})
        self.assertEqual(run(dets), ())
        set_anchor(dets, anchor_index(8, 40, 40), classes={PERSON: 0.3, CUP: 0.6})
        (cup,) = run(dets)
        self.assertEqual((cup.class_id, cup.label), (CUP, "cup"))
        self.assertEqual(cup.score, f32_product(1.0, 0.6))

    def test_single_label_ties_go_to_the_lowest_class_id(self):
        dets = blank()
        set_anchor(dets, anchor_index(8, 10, 10), classes={CUP: 0.8, BOTTLE: 0.8})
        self.assertEqual([d.class_id for d in run(dets)], [BOTTLE])

    def test_floor_top_k_nms_and_maximum(self):
        dets = blank()
        for i, score in enumerate((0.2, 0.25, 0.3, 0.6, 0.6, 0.6)):
            set_anchor(dets, anchor_index(8, 4 * i, 0), classes={CUP: score})  # box x0 = 32 * i - 4
        six = f32_product(1, 0.6)
        self.assertEqual(sorted(d.score for d in run(dets)), [0.25, f32_product(1, 0.3), six, six, six])
        top2 = run(dets, spec=dataclasses.replace(YOLOX_S, pre_nms_top_k=2))
        self.assertEqual([d.box_px[0] for d in top2], [92, 124])  # equal scores: lowest anchor indices
        most = run(dets, spec=dataclasses.replace(YOLOX_S, max_detections=1))
        self.assertEqual([(d.score, d.box_px[0]) for d in most], [(six, 92)])
        overlapping = blank()
        set_anchor(overlapping, anchor_index(8, 10, 10), classes={CUP: 0.9})
        set_anchor(overlapping, anchor_index(8, 10, 10) + 1, xy=(-0.9, 0.0), classes={CUP: 0.8})  # IoU 0.82
        set_anchor(overlapping, anchor_index(8, 10, 11), xy=(0.0, -0.9), classes={BOTTLE: 0.7})
        self.assertEqual([(d.class_id, d.score) for d in run(overlapping)],
                         [(CUP, f32_product(1, 0.9)), (BOTTLE, f32_product(1, 0.7))])

    def test_results_are_sorted_by_score_then_class(self):
        dets = blank()
        set_anchor(dets, anchor_index(8, 0, 0), classes={CUP: 0.7})
        set_anchor(dets, anchor_index(8, 20, 0), classes={BOTTLE: 0.7})
        set_anchor(dets, anchor_index(8, 40, 0), classes={CUP: 0.9})
        self.assertEqual([d.class_id for d in run(dets)], [CUP, BOTTLE, CUP])

    def test_non_finite_values_raise_nothing_and_yield_nothing(self):
        dets = blank()
        set_anchor(dets, anchor_index(8, 1, 1), wh=(1000.0, 0.0), classes={CUP: 0.9})  # exp overflow
        set_anchor(dets, anchor_index(8, 5, 5), obj=math.nan, classes={CUP: 0.9})
        set_anchor(dets, anchor_index(8, 9, 9), obj=math.inf, classes={CUP: 0.9})
        set_anchor(dets, anchor_index(8, 13, 13), xy=(math.nan, 0.0), classes={CUP: 0.9})
        set_anchor(dets, anchor_index(8, 30, 30), classes={CUP: 0.9})
        self.assertEqual([d.box_px for d in run(dets)], [(236, 236, 244, 244)])

    def test_output_matrix_checks_shape_and_casts_float16(self):
        matrix = output_matrix(np.zeros((1, 8400, 85), dtype=np.float16), n_anchors=8400, n_columns=85)
        self.assertEqual((matrix.shape, matrix.dtype), ((8400, 85), np.float32))
        for bad in (np.zeros((8400, 85), np.float32), np.zeros((1, 8400, 84), np.float32),
                    np.zeros((2, 8400, 85), np.float32), np.zeros((1, 8400, 85), np.int32)):
            with self.subTest(shape=bad.shape, dtype=bad.dtype), self.assertRaises(ValueError):
                output_matrix(bad, n_anchors=8400, n_columns=85)

    def test_plain_types_survive_rule_and_strict_json(self):
        dets = blank()
        set_anchor(dets, anchor_index(32, 10, 5), xy=(0.0, 0.5), obj=0.95, classes={CUP: 0.85})
        reticle = Reticle.from_frame_size(1920, 1080)
        detections = run(dets, ratio=1 / 3, frame_size_px=(1920, 1080))
        result = DetectionResult(1, 7, (1920, 1080), 10.0, 10.01, 10.06, detections)
        choice = choose_target(result, center_px=reticle.center_px, roi_box_px=reticle.roi_box_px,
                               frame_size_px=(1920, 1080), t_now=10.1, max_result_age_s=1.0, score_threshold=0.5,
                               candidate_floor=0.25)
        record = json.loads(json.dumps(choice.selection_fields(10.2), allow_nan=False))
        target = record["target"]
        self.assertEqual(target["label"], "cup")
        self.assertIs(type(target["class_id"]), int)
        self.assertIs(type(target["score"]), float)
        self.assertTrue(all(type(v) is int for v in target["box_px"]))
        self.assertEqual(target["score"], f32_product(0.95, 0.85))
        self.assertIs(type(record["candidates"][0]["intersection_px"]), int)
        self.assertIs(type(record["candidates"][0]["hits_center"]), bool)


class ResultTypeTests(unittest.TestCase):
    def test_detection_accepts_only_plain_values(self):
        good = make_detection()
        self.assertEqual(good.as_record(), {"class_id": 41, "label": "cup", "score": 0.9, "box_px": [0, 0, 10, 10]})
        bad_values = (
            {"class_id": np.int64(41)}, {"class_id": True}, {"score": np.float32(0.5)}, {"score": 1},
            {"score": math.nan}, {"score": math.inf}, {"box_px": [0, 0, 1, 1]}, {"box_px": (0, 0, 1)},
            {"box_px": (0, 0, 1, np.int64(1))}, {"box_px": (0, 0, 1.0, 1)}, {"label": b"cup"},
        )
        for change in bad_values:
            fields = {"class_id": 41, "label": "cup", "score": 0.9, "box_px": (0, 0, 10, 10), **change}
            with self.subTest(change=change), self.assertRaises(TypeError):
                Detection(**fields)
        with self.assertRaises(dataclasses.FrozenInstanceError):
            good.score = 0.1

    def test_result_validation_and_record(self):
        detection = make_detection()
        result = DetectionResult(3, 12, (64, 48), 100.0, 100.5, 101.0, (detection,))
        record = result.as_record(rel=lambda t: t - 100.0, shown_from_frame_index=15)
        self.assertEqual(record, {"inference_index": 3, "frame_index": 12, "shown_from_frame_index": 15,
                                  "t_frame_read_end_s": 0.0, "t_infer_start_s": 0.5, "t_infer_end_s": 1.0,
                                  "n_detections": 1})
        for args in ((3, 12, (64, 48), 1.0, 1.0, 1.0, [detection]), (3, 12, [64, 48], 1.0, 1.0, 1.0, ()),
                     (3, 12, (0, 48), 1.0, 1.0, 1.0, ()), (3, 12, (64, 48), math.nan, 1.0, 1.0, ()),
                     (np.int64(3), 12, (64, 48), 1.0, 1.0, 1.0, ()), (3, 12, (64, 48), 1.0, 1.0, 1.0, ("x",))):
            with self.subTest(args=args), self.assertRaises(TypeError):
                DetectionResult(*args)


class FakeNet:
    def __init__(self, output):
        self.output = output
        self.inputs = []

    def setInput(self, blob):
        self.inputs.append(blob.copy())

    def forward(self):
        if isinstance(self.output, BaseException):
            raise self.output
        return self.output


def _patched_net(output):
    net = FakeNet(output)
    return net, mock.patch.object(cv2.dnn, "readNetFromONNX", mock.Mock(return_value=net))


class LetterboxTests(unittest.TestCase):
    def test_1920x1080_fills_the_top_with_ratio_one_third(self):
        padded, ratio = letterbox(np.full((1080, 1920, 3), 7, np.uint8), (640, 640))
        self.assertEqual((padded.shape, padded.dtype, ratio), ((640, 640, 3), np.float32, 640 / 1920))
        self.assertTrue((padded[:360] == 7).all() and (padded[360:] == 114).all())

    def test_other_sizes(self):
        padded, ratio = letterbox(np.full((480, 640, 3), 9, np.uint8), (640, 640))
        self.assertEqual(ratio, 1.0)
        self.assertTrue((padded[:480] == 9).all() and (padded[480:] == 114).all())
        padded, ratio = letterbox(np.full((1, 1, 3), 5, np.uint8), (640, 640))
        self.assertEqual(ratio, 640.0)
        self.assertTrue((padded == 5).all())
        padded, ratio = letterbox(np.full((1000, 1, 3), 3, np.uint8), (640, 640))
        self.assertTrue((padded[:640, :1] == 3).all() and (padded[:, 1:] == 114).all())

    def test_preprocess_is_rgb_nchw_contiguous(self):
        frame = np.zeros((48, 64, 3), np.uint8)
        frame[..., 0], frame[..., 1], frame[..., 2] = 10, 20, 30  # BGR
        blob, ratio = preprocess(frame, (640, 640))
        self.assertEqual((blob.shape, blob.dtype, ratio), ((1, 3, 640, 640), np.float32, 10.0))
        self.assertTrue(blob.flags["C_CONTIGUOUS"])
        self.assertEqual([float(blob[0, c, 0, 0]) for c in range(3)], [30.0, 20.0, 10.0])
        self.assertTrue((blob[0, :, 480:, :] == 114).all())


class OpenCvDnnDetectorTests(unittest.TestCase):
    DATA = b"synthetic model bytes, not a model"

    def test_only_bytes_are_accepted(self):
        reader = mock.Mock()
        with mock.patch.object(cv2.dnn, "readNetFromONNX", reader):
            for value in ("models/object_detection_yolox_2022nov.onnx", Path("models/x.onnx"), bytearray(self.DATA),
                          memoryview(self.DATA), np.frombuffer(self.DATA, np.uint8)):
                with self.subTest(kind=type(value).__name__), self.assertRaises(TypeError):
                    OpenCvDnnDetector(value, YOLOX_S)
        reader.assert_not_called()

    def test_parses_the_verified_bytes_from_a_uint8_buffer(self):
        net, patch = _patched_net(np.zeros((1, 8400, 85), np.float32))
        with patch as reader:
            OpenCvDnnDetector(self.DATA, YOLOX_S)
        (buffer,), kwargs = reader.call_args
        self.assertEqual(kwargs, {})
        self.assertEqual((type(buffer), buffer.dtype, buffer.tobytes()), (np.ndarray, np.uint8, self.DATA))

    def test_parse_failure_is_a_model_load_error(self):
        with mock.patch.object(cv2.dnn, "readNetFromONNX", mock.Mock(side_effect=cv2.error(f"bad {SECRET}"))):
            with self.assertRaises(ModelLoadError) as caught:
                OpenCvDnnDetector(self.DATA, YOLOX_S)
        self.assertNotIn(SECRET, str(caught.exception))

    def test_warm_up_checks_the_output(self):
        net, patch = _patched_net(np.zeros((1, 8400, 85), np.float16))
        with patch:
            detector = OpenCvDnnDetector(self.DATA, YOLOX_S)
        self.assertIsNone(detector.last_output_dtype)
        detector.warm_up()
        self.assertEqual(detector.last_output_dtype, "float16")  # the raw dtype, recorded before the cast
        self.assertEqual((net.inputs[0].shape, net.inputs[0].dtype), ((1, 3, 640, 640), np.float32))
        self.assertFalse(net.inputs[0].any())
        for output in (np.zeros((1, 8400, 84), np.float32), cv2.error("forward failed")):
            net.output = output
            with self.subTest(output=type(output).__name__), self.assertRaises(ModelLoadError):
                detector.warm_up()

    def test_detect_preprocesses_and_decodes(self):
        dets = blank()
        set_anchor(dets, anchor_index(32, 10, 5), xy=(0.0, 0.5), classes={CUP: 0.9})
        net, patch = _patched_net(dets[np.newaxis])
        with patch:
            detector = OpenCvDnnDetector(self.DATA, YOLOX_S)
        frame = np.zeros((1080, 1920, 3), np.uint8)
        frame[..., 2] = 200  # red in BGR
        (detection,) = detector.detect(frame)
        self.assertEqual((detection.label, detection.box_px), ("cup", (912, 480, 1008, 576)))
        blob = net.inputs[-1]
        self.assertTrue((blob[0, 0, :360] == 200).all() and (blob[0, 1:, :360] == 0).all())
        self.assertTrue((blob[0, :, 360:] == 114).all())

    def test_detect_failures_are_inference_errors(self):
        net, patch = _patched_net(np.zeros((1, 8400, 85), np.float32))
        with patch:
            detector = OpenCvDnnDetector(self.DATA, YOLOX_S)
        for frame in (np.zeros((48, 64, 3), np.float32), np.zeros((48, 64), np.uint8), [[0]], np.zeros((0, 64, 3), np.uint8)):
            with self.subTest(frame=type(frame).__name__), self.assertRaises(InferenceError):
                detector.detect(frame)
        for output in (cv2.error(f"failed {SECRET}"), np.zeros((1, 100, 85), np.float32)):
            net.output = output
            with self.subTest(output=type(output).__name__), self.assertRaises(InferenceError) as caught:
                detector.detect(np.zeros((48, 64, 3), np.uint8))
            self.assertNotIn(SECRET, str(caught.exception))

    def test_runtime_info_is_json_ready(self):
        net, patch = _patched_net(np.zeros((1, 8400, 85), np.float32))
        with patch:
            info = OpenCvDnnDetector(self.DATA, YOLOX_S).runtime_info()
        self.assertEqual(set(info), {"runtime", "engine", "backend", "target", "num_threads"})
        self.assertEqual(info["runtime"], "opencv_dnn")
        self.assertIs(type(info["num_threads"]), int)
        json.dumps(info, allow_nan=False)


if __name__ == "__main__":
    unittest.main()
