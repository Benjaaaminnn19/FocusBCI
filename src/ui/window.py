"""OpenCV window helpers shared by the FocusBCI apps.

Keys are expected as the full code returned by ``cv2.waitKeyEx`` (no 8-bit masking).
"""

from __future__ import annotations

import cv2

QUIT_KEYS = frozenset({ord("q"), ord("Q"), 27})  # 27 = ESC


class GuiError(RuntimeError):
    """The OpenCV window could not be created or updated."""


def is_quit_key(key: int) -> bool:
    """True for Q, q or ESC. Expects the full code from ``cv2.waitKeyEx`` (no 8-bit masking)."""
    return key in QUIT_KEYS


def window_visible(name: str) -> bool:
    try:
        return cv2.getWindowProperty(name, cv2.WND_PROP_VISIBLE) >= 1
    except cv2.error:
        return False


def close_windows() -> None:
    try:
        cv2.destroyAllWindows()
        for _ in range(5):  # macOS needs a few event-loop turns to actually close windows
            cv2.waitKey(1)
    except cv2.error:
        pass  # nothing left to close; never mask the original error during cleanup


class WindowCloseWatcher:
    """Detects a window closed with the mouse.

    "Not visible" is trusted only after the window has been seen visible, because some
    backends report "not visible" when the property is unsupported.
    """

    def __init__(self, name: str) -> None:
        self._name = name
        self._seen_visible = False

    def closed(self) -> bool:
        if window_visible(self._name):
            self._seen_visible = True
            return False
        return self._seen_visible
