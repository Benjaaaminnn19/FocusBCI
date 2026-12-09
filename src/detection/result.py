"""Immutable detection results, the detector interface and the detector errors. Standard library only.

Every stored value is a plain Python ``int``, ``float``, ``str`` or tuple, so results can be shared
between threads and their records serialize with ``json.dumps(allow_nan=False)``. Boxes are
half-open ``(x0, y0, x1, y1)`` pixels in the delivered, unmirrored frame, origin top-left.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Protocol

Box = tuple[int, int, int, int]


class DetectorError(RuntimeError):
    """Base class of every detector failure (the app's exit code 6)."""


class ModelLoadError(DetectorError):
    """The verified model bytes could not be parsed, or the warm-up output was not as expected."""


class InferenceError(DetectorError):
    """Running the detector on a frame failed. Messages name exception classes only."""


def _is_time(value: object) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


@dataclass(frozen=True)
class Detection:
    class_id: int
    label: str
    score: float
    box_px: Box

    def __post_init__(self) -> None:
        if type(self.class_id) is not int:
            raise TypeError("class_id must be an int")
        if type(self.label) is not str:
            raise TypeError("label must be a str")
        if type(self.score) is not float or not math.isfinite(self.score):
            raise TypeError("score must be a finite float")
        if type(self.box_px) is not tuple or len(self.box_px) != 4 or not all(type(v) is int for v in self.box_px):
            raise TypeError("box_px must be a tuple of 4 ints")

    def as_record(self) -> dict:
        """``{class_id, label, score, box_px}`` (the ``target`` object of ``selection_commit``)."""
        return {"class_id": self.class_id, "label": self.label, "score": self.score, "box_px": list(self.box_px)}


@dataclass(frozen=True)
class DetectionResult:
    """One completed inference. Times are raw readings of the app's clock (not seconds since t0)."""

    inference_index: int  # 1-based, assigned by the worker
    frame_index: int  # the frame that was inferred
    frame_size_px: tuple[int, int]
    t_frame_read_end: float
    t_infer_start: float
    t_infer_end: float
    detections: tuple[Detection, ...]

    def __post_init__(self) -> None:
        if type(self.inference_index) is not int or type(self.frame_index) is not int:
            raise TypeError("inference_index and frame_index must be ints")
        size = self.frame_size_px
        if type(size) is not tuple or len(size) != 2 or not all(type(v) is int and v >= 1 for v in size):
            raise TypeError("frame_size_px must be a tuple of 2 positive ints")
        if not all(_is_time(t) for t in (self.t_frame_read_end, self.t_infer_start, self.t_infer_end)):
            raise TypeError("times must be finite numbers")
        if type(self.detections) is not tuple or not all(type(d) is Detection for d in self.detections):
            raise TypeError("detections must be a tuple of Detection")

    def as_record(self, *, rel: Callable[[float], float], shown_from_frame_index: int) -> dict:
        """Fields of the ``detection`` record; ``rel`` converts raw clock readings to seconds since t0."""
        return {
            "inference_index": self.inference_index,
            "frame_index": self.frame_index,
            "shown_from_frame_index": shown_from_frame_index,
            "t_frame_read_end_s": rel(self.t_frame_read_end),
            "t_infer_start_s": rel(self.t_infer_start),
            "t_infer_end_s": rel(self.t_infer_end),
            "n_detections": len(self.detections),
        }


class Detector(Protocol):
    def detect(self, frame: Any) -> tuple[Detection, ...]:
        """Detections in ``frame`` (a BGR uint8 array), excluded classes already dropped."""
        ...
