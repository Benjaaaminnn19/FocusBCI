"""The registered detector models (one entry). Standard library only.

Size, SHA-256, URL and licence are those approved by the owner on 2026-11-23 for YOLOX-S from the
OpenCV Zoo. Thresholds: score and NMS IoU 0.5 as the zoo demo's defaults; candidate floor, top-k,
maximum detections and the maximum result age (1.0 s) have no source and are provisional
(exploratory until the protocol freezes them).
"""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType

from src.detection.model_file import ModelSpec
from src.session.detection_schema import (
    COCO80_CLASS_NAMES,
    DETECTOR_MODEL_NAMES,
    EXCLUDED_CLASSES,
    POSTPROCESSING_IDS,
    PREPROCESSING_IDS,
    TARGET_RULES,
)

YOLOX_S = ModelSpec(
    name=DETECTOR_MODEL_NAMES[0],
    file_name="object_detection_yolox_2022nov.onnx",
    size_bytes=35_858_002,
    sha256="c5c2d13e59ae883e6af3b45daea64af4833a4951c92d116ec270d9ddbe998063",
    source_url=(
        "https://huggingface.co/opencv/object_detection_yolox/resolve/"
        "78c368f74ce73ee28fc7a1be418a598c71b58b52/object_detection_yolox_2022nov.onnx"
    ),
    license="Apache-2.0",
    input_size_px=(640, 640),
    preprocessing=PREPROCESSING_IDS[0],
    postprocessing=POSTPROCESSING_IDS[0],
    class_names=COCO80_CLASS_NAMES,
    excluded_classes=EXCLUDED_CLASSES,
    score_threshold=0.5,
    candidate_floor=0.25,
    nms_iou_threshold=0.5,
    pre_nms_top_k=1000,
    max_detections=100,
    max_result_age_s=1.0,
    target_rule=TARGET_RULES[0],
)

KNOWN_MODELS: Mapping[str, ModelSpec] = MappingProxyType({YOLOX_S.file_name: YOLOX_S})
"""Registered model file base name -> spec (read-only)."""
