# Adapted from opencv_zoo models/object_detection_yolox/yolox.py (generateAnchors, postprocess),
# revision 78c368f74ce73ee28fc7a1be418a598c71b58b52 (https://huggingface.co/opencv/object_detection_yolox).
# Copyright (c) 2021-2022 Megvii Inc. Licensed under the Apache License, Version 2.0; see THIRD_PARTY_NOTICES.md.
# Modified for FocusBCI: grid x spans the width and y the height (identical for 640x640); excluded classes
# are dropped after the single-label choice; floor and top-k in numpy; own NMS; boxes mapped to frame pixels.
"""YOLOX output decoding, post-processing variant ``yolox_zoo_single_label_then_exclude_v1``.

Steps: decode anchors, ``scores = obj * cls``, single label per anchor (argmax, ties to the lowest
class id), drop anchors whose label is excluded, keep finite ``score >= candidate_floor``, keep the
``pre_nms_top_k`` best (ties by anchor index), greedy per-class NMS, map boxes to the frame (divide
by the letterbox ratio, floor/ceil, clip) and sort by (score desc, class id, box). Values leave
numpy as plain Python ``int``/``float``.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from src.detection.geometry import to_frame_box
from src.detection.model_file import ModelSpec
from src.detection.nms import nms_per_class
from src.detection.result import Detection

STRIDES = (8, 16, 32)


def anchor_grid(input_size_px: tuple[int, int], strides: Sequence[int] = STRIDES) -> tuple[np.ndarray, np.ndarray]:
    """``(grids, expanded_strides)``: (N, 2) anchor cells (x, y) and (N, 1) strides, in output order."""
    width, height = input_size_px
    grids, expanded = [], []
    for stride in strides:
        xv, yv = np.meshgrid(np.arange(width // stride), np.arange(height // stride))
        grid = np.stack((xv, yv), 2).reshape(-1, 2)
        grids.append(grid)
        expanded.append(np.full((grid.shape[0], 1), stride))
    return np.concatenate(grids, 0), np.concatenate(expanded, 0)


def output_matrix(raw: np.ndarray, *, n_anchors: int, n_columns: int) -> np.ndarray:
    """The (N, 5 + classes) float32 matrix of a ``[1, N, 5 + classes]`` output; float16 is cast to float32."""
    array = np.asarray(raw)
    if array.shape != (1, n_anchors, n_columns):
        raise ValueError(f"unexpected output shape {tuple(array.shape)}, expected {(1, n_anchors, n_columns)}")
    if not np.issubdtype(array.dtype, np.floating):
        raise ValueError(f"unexpected output dtype {array.dtype}")
    return array[0].astype(np.float32, copy=False)


def decode_candidates(
    dets: np.ndarray,
    grids: np.ndarray,
    strides: np.ndarray,
    *,
    excluded_class_ids: Sequence[int],
    candidate_floor: float,
    pre_nms_top_k: int,
) -> tuple[list[tuple[float, float, float, float]], list[float], list[int]]:
    """Boxes (xyxy, model-input pixels), scores and class ids of the anchors that pass steps 1-6."""
    with np.errstate(all="ignore"):
        scores = dets[:, 4:5] * dets[:, 5:]
        best = np.argmax(scores, axis=1)
        best_score = scores[np.arange(scores.shape[0]), best]
        keep = np.isfinite(best_score) & (best_score >= candidate_floor)
        if len(excluded_class_ids):
            keep &= ~np.isin(best, np.asarray(excluded_class_ids))
        index = np.flatnonzero(keep)
        index = index[np.argsort(-best_score[index], kind="stable")[:pre_nms_top_k]]
        chosen = dets[index]
        xy = ((chosen[:, :2] + grids[index]) * strides[index]).astype(np.float32)
        wh = (np.exp(chosen[:, 2:4]) * strides[index]).astype(np.float32)
        xyxy = np.concatenate((xy - wh / 2.0, xy + wh / 2.0), axis=1)
    boxes = [tuple(box) for box in xyxy.tolist()]
    return boxes, best_score[index].tolist(), best[index].tolist()


def postprocess(
    dets: np.ndarray,
    *,
    grids: np.ndarray,
    strides: np.ndarray,
    spec: ModelSpec,
    ratio: float,
    frame_size_px: tuple[int, int],
) -> tuple[Detection, ...]:
    """Detections in frame pixels from the (N, 5 + classes) matrix of one inference."""
    boxes, scores, class_ids = decode_candidates(
        dets,
        grids,
        strides,
        excluded_class_ids=spec.excluded_class_ids,
        candidate_floor=spec.candidate_floor,
        pre_nms_top_k=spec.pre_nms_top_k,
    )
    width, height = frame_size_px
    detections = []
    for i in nms_per_class(boxes, scores, class_ids, spec.nms_iou_threshold):
        x0, y0, x1, y1 = boxes[i]
        box = to_frame_box(x0 / ratio, y0 / ratio, x1 / ratio, y1 / ratio, width, height)
        if box is not None:
            detections.append(Detection(class_ids[i], spec.class_names[class_ids[i]], scores[i], box))
    detections.sort(key=lambda d: (-d.score, d.class_id, d.box_px))
    return tuple(detections[: spec.max_detections])
