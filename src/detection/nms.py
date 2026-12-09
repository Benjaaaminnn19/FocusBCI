"""Greedy, per-class, deterministic non-maximum suppression in pure Python (standard library only).

Boxes are processed by descending score (ties: class id, then box, then input position), so a box
can only be suppressed by a box with at least its score. A box is suppressed when its IoU with an
already kept box of the same class is greater than the threshold. The result does not depend on
the input order except for exact duplicates.
"""

from __future__ import annotations

from collections.abc import Sequence

from src.detection.geometry import iou


def nms_per_class(
    boxes: Sequence[Sequence[float]], scores: Sequence[float], class_ids: Sequence[int], iou_threshold: float
) -> list[int]:
    """Input positions of the kept boxes, in processing order."""
    if not len(boxes) == len(scores) == len(class_ids):
        raise ValueError("boxes, scores and class_ids must have the same length")
    order = sorted(range(len(boxes)), key=lambda i: (-scores[i], class_ids[i], tuple(boxes[i]), i))
    kept_by_class: dict[int, list[Sequence[float]]] = {}
    kept: list[int] = []
    for i in order:
        same_class = kept_by_class.setdefault(class_ids[i], [])
        if any(iou(boxes[i], other) > iou_threshold for other in same_class):
            continue
        same_class.append(boxes[i])
        kept.append(i)
    return kept
