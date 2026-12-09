# COCO80_CLASS_NAMES adapted from opencv_zoo models/object_detection_yolox/demo.py (the `classes` tuple),
# revision 78c368f74ce73ee28fc7a1be418a598c71b58b52 (https://huggingface.co/opencv/object_detection_yolox).
# Copyright (c) 2021-2022 Megvii Inc. Licensed under the Apache License, Version 2.0; see THIRD_PARTY_NOTICES.md.
# Modified for FocusBCI: only the class names are kept, as a module-level tuple constant.
"""Shared constants of the optional Phase 3 object detector: the single definition of each.

Imported by ``src.detection`` and, without importing that package, by the session schema, the
validator and the summary. Standard library only; imports nothing from ``src``.
"""

from __future__ import annotations

import hashlib
from collections.abc import Sequence

COCO80_CLASS_NAMES: tuple[str, ...] = (
    "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck", "boat", "traffic light",
    "fire hydrant", "stop sign", "parking meter", "bench", "bird", "cat", "dog", "horse", "sheep", "cow",
    "elephant", "bear", "zebra", "giraffe", "backpack", "umbrella", "handbag", "tie", "suitcase", "frisbee",
    "skis", "snowboard", "sports ball", "kite", "baseball bat", "baseball glove", "skateboard", "surfboard",
    "tennis racket", "bottle", "wine glass", "cup", "fork", "knife", "spoon", "bowl", "banana", "apple",
    "sandwich", "orange", "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair", "couch",
    "potted plant", "bed", "dining table", "toilet", "tv", "laptop", "mouse", "remote", "keyboard",
    "cell phone", "microwave", "oven", "toaster", "sink", "refrigerator", "book", "clock", "vase",
    "scissors", "teddy bear", "hair drier", "toothbrush",
)
"""The 80 COCO class names in class-id order (index = class id)."""

EXCLUDED_CLASSES: tuple[str, ...] = ("person",)
"""Dropped after the single-label choice: never eligible, shown, logged or counted."""

TARGET_STATUSES: tuple[str, ...] = ("target", "none_at_center", "no_result_yet", "stale_result")
TARGET_RULES: tuple[str, ...] = ("center_px_hit_then_smallest_area_then_confidence",)
PREPROCESSING_IDS: tuple[str, ...] = ("yolox_zoo_bgr2rgb_letterbox114_topleft_v1",)
POSTPROCESSING_IDS: tuple[str, ...] = ("yolox_zoo_single_label_then_exclude_v1",)
DETECTOR_MODEL_NAMES: tuple[str, ...] = ("yolox_s_opencv_zoo_2022nov",)


def class_list_sha256(names: Sequence[str] = COCO80_CLASS_NAMES) -> str:
    """SHA-256 (hex) of the ASCII bytes of ``"\\n".join(names) + "\\n"``, in class-id order."""
    return hashlib.sha256(("\n".join(names) + "\n").encode("ascii")).hexdigest()
