"""The object-under-reticle rule R1a and its statuses. Standard library only.

Rule ``center_px_hit_then_smallest_area_then_confidence``: a detection is eligible if its score is at
least ``score_threshold`` and its half-open box contains the reticle centre pixel; the target is the
eligible detection with the smallest ``(area_px, -score, class_id, box_px)``, so the choice does not
depend on the input order. The caller passes plain values (centre, ROI box, frame size, thresholds).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from src.detection.geometry import area_px, contains_px, intersection_px
from src.detection.result import Detection, DetectionResult
from src.session.detection_schema import EXCLUDED_CLASSES, TARGET_RULES, TARGET_STATUSES

TARGET_RULE = TARGET_RULES[0]
STATUS_TARGET, STATUS_NONE_AT_CENTER, STATUS_NO_RESULT_YET, STATUS_STALE_RESULT = TARGET_STATUSES

_TEXTS = {
    STATUS_NONE_AT_CENTER: "Object: none",
    STATUS_NO_RESULT_YET: "Object: --",
    STATUS_STALE_RESULT: "Object: -- (stale)",
}


@dataclass(frozen=True)
class Candidate:
    """A detection overlapping the ROI, logged at an accepted selection for offline re-scoring."""

    detection: Detection
    intersection_px: int
    hits_center: bool

    def as_record(self) -> dict:
        return {**self.detection.as_record(), "intersection_px": self.intersection_px, "hits_center": self.hits_center}


@dataclass(frozen=True)
class TargetChoice:
    """The rule's output for one displayed frame; an accepted F logs this same choice."""

    status: str
    target: Detection | None
    result: DetectionResult | None
    result_age_at_frame_s: float | None
    candidates: tuple[Candidate, ...]

    def selection_fields(self, t_key: float) -> dict:
        """Fields added to ``selection_commit``; ``t_key`` is a raw clock reading."""
        result = self.result
        return {
            "target_status": self.status,
            "target": None if self.target is None else self.target.as_record(),
            "inference_index": None if result is None else result.inference_index,
            "result_frame_index": None if result is None else result.frame_index,
            "result_age_at_frame_s": self.result_age_at_frame_s,
            "result_age_at_key_s": None if result is None else t_key - result.t_frame_read_end,
            "candidates": [candidate.as_record() for candidate in self.candidates],
        }


def choose_target(
    result: DetectionResult | None,
    *,
    center_px: Sequence[int],
    roi_box_px: Sequence[int],
    frame_size_px: Sequence[int],
    t_now: float,
    max_result_age_s: float,
    score_threshold: float,
    candidate_floor: float,
) -> TargetChoice:
    """Apply R1a to ``result`` for the frame read at ``t_now`` (raw clock).

    ``stale_result`` when the result is older than ``max_result_age_s`` or was computed on a frame of
    another size; candidates are then listed only if the frame size matches. Detections of an
    excluded class are ignored even if a detector returns them.
    """
    if result is None:
        return TargetChoice(STATUS_NO_RESULT_YET, None, None, None, ())
    age = t_now - result.t_frame_read_end
    same_size = result.frame_size_px == tuple(frame_size_px)
    center = tuple(center_px)
    candidates: list[Candidate] = []
    eligible: list[Detection] = []
    if same_size:
        for detection in result.detections:
            if detection.label in EXCLUDED_CLASSES:
                continue
            hits = contains_px(detection.box_px, center)
            overlap = intersection_px(detection.box_px, roi_box_px)
            if overlap > 0 and detection.score >= candidate_floor:
                candidates.append(Candidate(detection, overlap, hits))
            if hits and detection.score >= score_threshold:
                eligible.append(detection)
    if age > max_result_age_s or not same_size:
        return TargetChoice(STATUS_STALE_RESULT, None, result, age, tuple(candidates))
    if not eligible:
        return TargetChoice(STATUS_NONE_AT_CENTER, None, result, age, tuple(candidates))
    target = min(eligible, key=lambda d: (area_px(d.box_px), -d.score, d.class_id, d.box_px))
    return TargetChoice(STATUS_TARGET, target, result, age, tuple(candidates))


def format_target(choice: TargetChoice) -> str:
    """Overlay text for the choice; a label is shown only for status ``target``."""
    if choice.status == STATUS_TARGET and choice.target is not None:
        return f"Object: {choice.target.label}"
    return _TEXTS[choice.status]
