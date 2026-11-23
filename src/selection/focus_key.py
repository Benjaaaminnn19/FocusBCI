"""The F key as an experimental proxy for a voluntary focus intention, with a refractory filter.

OpenCV's HighGUI reports no key-up events and no auto-repeat flag, so a held key cannot be told
apart from rapid repeated presses. The filter therefore rejects any F event that arrives less than
``refractory_s`` after the previous F event of any kind (accepted or rejected). Callers log every
raw event, so the data can be re-scored offline under another rule.
"""

from __future__ import annotations

from dataclasses import dataclass

FOCUS_KEYS = frozenset({ord("f"), ord("F")})
REFRACTORY_RULE = "min_gap_since_previous_focus_key_event"
MAX_REFRACTORY_S = 5.0


def is_focus_key(key: int) -> bool:
    """True for f or F. Expects the full code from ``cv2.waitKeyEx`` (no 8-bit masking)."""
    return key in FOCUS_KEYS


@dataclass(frozen=True)
class KeyDecision:
    accepted: bool
    reject_reason: str | None  # "refractory" or None
    gap_s: float | None  # time since the previous F event; None for the first one


class FocusKeyFilter:
    """Decides which F events count as selections. Pure: the caller passes the event time."""

    RULE = REFRACTORY_RULE

    def __init__(self, refractory_s: float = 0.5) -> None:
        if not 0.0 <= refractory_s <= MAX_REFRACTORY_S:
            raise ValueError(f"refractory_s must be in [0, {MAX_REFRACTORY_S}]")
        self.refractory_s = float(refractory_s)
        self._previous_t: float | None = None

    def register(self, t: float) -> KeyDecision:
        gap = None if self._previous_t is None else t - self._previous_t
        self._previous_t = t
        if gap is None or gap >= self.refractory_s:
            return KeyDecision(True, None, gap)
        return KeyDecision(False, "refractory", gap)
