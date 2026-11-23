"""Session file schema ``focusbci.session.v1``: constants shared by the writer and the validator.

Format: ASCII JSON Lines, one object per line. Every record has ``seq`` (0-based write order),
``type`` and ``t_s`` (write time in seconds since t0). All other ``*_s`` fields are event times or
durations in seconds on the same monotonic clock; t0 is the clock reading when the file was
created and is never stored.

Compatibility: adding optional fields or record types keeps v1 (readers ignore what they do not
know). Renaming or removing a field, or changing its meaning or unit, requires v2. Adding any
participant field requires v2 and the project owner's approval.
"""

from __future__ import annotations

SCHEMA_ID = "focusbci.session.v1"
SCHEMA_PREFIX = "focusbci.session.v"
SCHEMA_MAJOR = 1

RESEARCH_PLAN_VERSION = "0.1.2"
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

END_REASONS = ("quit_key", "window_closed", "camera_error", "gui_error", "interrupted", "unexpected_error")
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
}
"""Element type and length (None = any) of list fields, checked when the list is present."""

SELECTION_PAYLOAD = ("selection_index", "frame_size_px", "reticle_center_px", "reticle_center_norm", "roi_box_px")
"""focus_key fields that are non-null exactly when the event was accepted."""
