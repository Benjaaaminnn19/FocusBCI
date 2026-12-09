"""Box geometry on half-open pixel boxes ``(x0, y0, x1, y1)``; pixel i covers [i, i + 1). Standard library only.

``area_px``, ``intersection_px`` and ``iou`` also accept float boxes (model-input coordinates).
"""

from __future__ import annotations

import math
from collections.abc import Sequence

from src.detection.result import Box


def to_frame_box(x0f: float, y0f: float, x1f: float, y1f: float, width: int, height: int) -> Box | None:
    """Smallest half-open pixel box covering the float box, clipped to the frame; None if empty or not finite."""
    if not all(math.isfinite(v) for v in (x0f, y0f, x1f, y1f)):
        return None
    x0 = max(0, math.floor(x0f))
    y0 = max(0, math.floor(y0f))
    x1 = min(int(width), math.ceil(x1f))
    y1 = min(int(height), math.ceil(y1f))
    if x1 <= x0 or y1 <= y0:
        return None
    return (x0, y0, x1, y1)


def area_px(box: Sequence[float]) -> float:
    x0, y0, x1, y1 = box
    return max(0, x1 - x0) * max(0, y1 - y0)


def intersection_px(a: Sequence[float], b: Sequence[float]) -> float:
    """Overlap area; touching boxes give 0."""
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))


def contains_px(box: Sequence[int], point: Sequence[int]) -> bool:
    """True if pixel ``point = (x, y)`` lies in the half-open box: ``x0 <= x < x1 and y0 <= y < y1``."""
    x, y = point
    return box[0] <= x < box[2] and box[1] <= y < box[3]


def iou(a: Sequence[float], b: Sequence[float]) -> float:
    """Intersection over union; 0.0 when the union is empty."""
    inter = intersection_px(a, b)
    union = area_px(a) + area_px(b) - inter
    if union <= 0:
        return 0.0
    return inter / union
