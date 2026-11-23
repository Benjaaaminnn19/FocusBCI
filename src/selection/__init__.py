"""Target selection (Phase 2): the fixed central reticle and the F key as an experimental intention proxy.

The F key is a deliberate key press used as a stand-in for a voluntary focus intention.
It is NOT thought detection and carries no information about brain activity.
Standard library only: no OpenCV, no NumPy, no drawing.
"""

from src.selection.focus_key import FOCUS_KEYS, FocusKeyFilter, KeyDecision, is_focus_key
from src.selection.reticle import ROI_FRACTION, Reticle

__all__ = ["FOCUS_KEYS", "FocusKeyFilter", "KeyDecision", "ROI_FRACTION", "Reticle", "is_focus_key"]
