"""Session file schema ``focusbci.session.v1``: constants shared by the writer and the validator.

Format: ASCII JSON Lines, one object per line. Every record has ``seq`` (0-based write order),
``type`` and ``t_s`` (write time in seconds since t0). All other ``*_s`` fields are event times or
durations in seconds on the same monotonic clock; t0 is the clock reading when the file was
created and is never stored.

Compatibility: adding optional fields or record types keeps v1 (readers ignore what they do not
know), and so does adding a value to an enumerated field (END_REASONS, phase). Renaming or removing
a field, or changing its meaning or unit, requires v2. Adding any participant field requires v2 and
the project owner's approval.

Phase 3 additions (only when the optional object detector is on; files written with it off are
unchanged): ``phase`` 3, ``session_start.detector``, the ``detection`` record (counts only, one per
completed inference), the target fields of ``selection_commit`` (all together) and
``session_end.detection_results``. Detections of an excluded class are never written.
"""

from __future__ import annotations

from src.session.detection_schema import TARGET_STATUSES

SCHEMA_ID = "focusbci.session.v1"
SCHEMA_PREFIX = "focusbci.session.v"
SCHEMA_MAJOR = 1

RESEARCH_PLAN_VERSION = "0.2.0"
"""Must equal the "Plan version" line of RESEARCH_PLAN.md (a test checks it)."""

SESSION_KIND = "developer_self_test"
ANALYSIS_ROLE = "exploratory"

DEFINITIONS = {
    "time_base": "seconds since t0; t0 = monotonic clock reading at file creation; t0 is not stored",
    "commit": "write_returned: the os.write call carrying the complete accepted focus_key line returned",
    "system_latency": "t_commit_s - t_key_s",
    "frame_index": "last frame passed to imshow before the waitKeyEx call that returned the key",
    "failed_read_attempts": "unsuccessful camera read calls (retried every 10 ms), not dropped frames",
    "t_poll_s": "clock after the iteration's first waitKeyEx returned; not a display time",
    "exit_code": "exit code decided before the final sync/close; a later sync/close failure makes the process exit 5 (stderr only)",
}

END_REASONS = (
    "quit_key", "window_closed", "camera_error", "gui_error", "interrupted", "unexpected_error", "detector_error",
)
REJECT_REASONS = ("refractory",)
LIGHTING_LEVELS = ("dim", "typical", "bright", "unspecified")
RESERVED_KEYS = frozenset({"seq", "type", "t_s"})

# Allowed JSON value types per field (checked with exact types, so a bool never counts as an int).
INT = (int,)
NUM = (int, float)
STR = (str,)
BOOL = (bool,)
LIST = (list,)
OBJ = (dict,)
NONE = (type(None),)

_RETICLE_FIELDS = {
    "frame_size_px": LIST,
    "center_px": LIST,
    "center_norm": LIST,
    "roi_fraction": NUM,
    "roi_side_px": INT,
    "roi_box_px": LIST,
}

REQUIRED_FIELDS: dict[str, dict[str, tuple[type, ...]]] = {
    "session_start": {
        "schema": STR,
        "session_id": STR,
        "wall_clock_utc": STR,
        "app": STR,
        "phase": INT,
        "session_kind": STR,
        "analysis_role": STR,
        "protocol": OBJ,
        "clock": OBJ,
        "definitions": OBJ,
        "config": OBJ,
        "software": OBJ,
        "platform": OBJ,
        "camera": OBJ,
        "reticle": OBJ,
        "focus_keys": LIST,
        "privacy": OBJ,
    },
    "frame": {
        "frame_index": INT,
        "t_read_start_s": NUM,
        "t_read_end_s": NUM,
        "t_gui_start_s": NUM,
        "t_poll_s": NUM,
        "highlighted": BOOL,
        "failed_read_attempts_total": INT + NONE,
    },
    "focus_key": {
        "key_code": INT,
        "t_key_s": NUM,
        "t_prev_poll_s": NUM + NONE,
        "poll_rank": INT,
        "frame_index": INT,
        "gap_since_prev_focus_key_s": NUM + NONE,
        "accepted": BOOL,
        "reject_reason": STR + NONE,
        "selection_index": INT + NONE,
        "frame_size_px": LIST + NONE,
        "reticle_center_px": LIST + NONE,
        "reticle_center_norm": LIST + NONE,
        "roi_box_px": LIST + NONE,
    },
    "selection_commit": {
        "selection_index": INT,
        "t_commit_s": NUM,
        "system_latency_s": NUM,
    },
    "detection": {
        "inference_index": INT,
        "frame_index": INT,
        "shown_from_frame_index": INT,
        "t_frame_read_end_s": NUM,
        "t_infer_start_s": NUM,
        "t_infer_end_s": NUM,
        "n_detections": INT,
    },
    "reticle": {"frame_index": INT, **_RETICLE_FIELDS},
    "session_end": {
        "reason": STR,
        "error_class": STR + NONE,
        "exit_code": INT,
        "frames": INT,
        "focus_key_events": INT,
        "accepted_selections": INT,
        "rejected_focus_key_events": INT,
        "other_key_events": INT,
        "failed_read_attempts_total": INT + NONE,
        "t_first_poll_s": NUM + NONE,
        "t_last_poll_s": NUM + NONE,
        "wall_clock_utc_end": STR,
    },
}

LIST_ELEMENTS: dict[str, tuple[tuple[type, ...], int | None]] = {
    "frame_size_px": (INT, 2),
    "center_px": (INT, 2),
    "reticle_center_px": (INT, 2),
    "center_norm": (NUM, 2),
    "reticle_center_norm": (NUM, 2),
    "roi_box_px": (INT, 4),
    "focus_keys": (INT, None),
    "box_px": (INT, 4),
    "input_size_px": (INT, 2),
    "excluded_classes": (STR, None),
}
"""Element type and length (None = any) of list fields, checked when the list is present."""

SELECTION_PAYLOAD = ("selection_index", "frame_size_px", "reticle_center_px", "reticle_center_norm", "roi_box_px")
"""focus_key fields that are non-null exactly when the event was accepted."""

SELECTION_TARGET_FIELDS: dict[str, tuple[type, ...]] = {
    "target_status": STR,
    "target": OBJ + NONE,
    "inference_index": INT + NONE,
    "result_frame_index": INT + NONE,
    "result_age_at_frame_s": NUM + NONE,
    "result_age_at_key_s": NUM + NONE,
    "candidates": LIST,
}
"""selection_commit fields written all together when the detector is on, or not at all."""

OPTIONAL_FIELDS: dict[str, dict[str, tuple[type, ...]]] = {
    "session_start": {"detector": OBJ},
    "selection_commit": SELECTION_TARGET_FIELDS,
    "session_end": {"detection_results": INT},
}
"""Fields present only when the detector is on; type-checked when present."""

DETECTOR_FIELDS: dict[str, tuple[type, ...]] = {
    "model_name": STR,
    "model_file": STR,
    "model_sha256": STR,
    "model_size_bytes": INT,
    "model_source_url": STR,
    "model_license": STR,
    "runtime": STR,
    "engine": STR + NONE,
    "backend": STR + NONE,
    "target": STR + NONE,
    "num_threads": INT + NONE,
    "input_size_px": LIST,
    "preprocessing": STR,
    "postprocessing": STR,
    "score_threshold": NUM,
    "candidate_floor": NUM,
    "pre_nms_top_k": INT,
    "nms_iou_threshold": NUM,
    "max_detections": INT,
    "class_count": INT,
    "class_list_sha256": STR,
    "excluded_classes": LIST,
    "target_rule": STR,
    "max_result_age_s": NUM,
    "scheduling": STR,
    "warmup_duration_s": NUM,
    "definitions": OBJ,
    "privacy": OBJ,
}
"""Fields of ``session_start.detector`` (nested ``*_s`` values are not bound to [0, t_s])."""

DETECTION_TARGET_FIELDS: dict[str, tuple[type, ...]] = {"class_id": INT, "label": STR, "score": NUM, "box_px": LIST}
CANDIDATE_FIELDS: dict[str, tuple[type, ...]] = {**DETECTION_TARGET_FIELDS, "intersection_px": INT, "hits_center": BOOL}
NO_RESULT_STATUS = TARGET_STATUSES[2]
"""Status under which the four result fields of selection_commit are null and candidates is empty."""

DETECTOR_DEFINITIONS = {
    "inference_index": "1-based number of a completed inference, assigned by the detection worker",
    "shown_from_frame_index": "first displayed frame whose rule input is this result (the result was taken in that iteration)",
    "result_age_at_frame": "t_read_end of the displayed frame minus t_read_end of the inferred frame; the age the status used",
    "result_age_at_key": "t_key minus t_read_end of the inferred frame",
    "raw_model_outputs": "tensors and undecoded outputs; never stored",
    "detections_stored": "only detections overlapping the ROI, at accepted selections; never a detection of an excluded class",
    "warmup_duration": "parsing the verified model bytes plus one warm-up pass, on the main thread before the camera opens",
    "engine_backend_target": "values FocusBCI requests (OpenCV defaults, never set); not queried from OpenCV",
}

DETECTOR_PRIVACY = {
    "frames_stored": False,
    "crops_stored": False,
    "raw_model_outputs_stored": False,
    "excluded_class_detections_stored": False,
    "detections_stored": "roi_overlapping_at_accepted_selection_only",
}
