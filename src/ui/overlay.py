"""On-frame drawing shared by the FocusBCI apps: text labels, the heads-up display and the reticle.

Every function draws into a BGR ``uint8`` frame in place. Nothing opens a window and nothing is
saved. In OpenCV 5, ``putText`` thickness selects a font weight, so labels use one weight and a
darkened backing box instead of a thick outline.
"""

from __future__ import annotations

import cv2
import numpy as np

from src.selection.reticle import Reticle

FONT = cv2.FONT_HERSHEY_SIMPLEX
THICKNESS = 1  # one weight for drawing and measuring (OpenCV 5 maps thickness to font weight)
WHITE = (255, 255, 255)
GREEN = (80, 220, 80)

RETICLE_IDLE_COLOR = (235, 235, 235)
RETICLE_HIGHLIGHT_COLOR = (0, 200, 255)  # amber (BGR), not red
RETICLE_OUTLINE_COLOR = (0, 0, 0)


def format_fps(fps: float | None) -> str:
    """FPS label; shows ``--`` until a real measurement exists."""
    return "FPS: --" if fps is None else f"FPS: {fps:.1f}"


def draw_label(frame: np.ndarray, text: str, x: int, baseline_y: int, scale: float, color: tuple[int, int, int]) -> None:
    """Draw ``text`` on a darkened box so it stays legible on any background."""
    (text_w, text_h), baseline = cv2.getTextSize(text, FONT, scale, THICKNESS)
    pad = max(3, round(text_h * 0.35))
    x0, y0 = max(0, x - pad), max(0, baseline_y - text_h - pad)
    x1, y1 = min(frame.shape[1], x + text_w + pad), min(frame.shape[0], baseline_y + baseline + pad)
    box = frame[y0:y1, x0:x1]
    if box.size:
        box[:] = cv2.convertScaleAbs(box, alpha=0.35)
    cv2.putText(frame, text, (x, baseline_y), FONT, scale, color, THICKNESS, cv2.LINE_AA)


def _label_pad(text_h: int) -> int:
    return max(3, round(text_h * 0.35))


class _HudLayout:
    """Positions shared by :func:`draw_hud` and :func:`hud_bands` (one computation, so they cannot drift)."""

    def __init__(self, width: int, height: int, controls: str, status: str | None) -> None:
        self.scale = max(0.45, min(1.0, width / 1280 * 0.7))
        self.margin = max(8, int(width * 0.015))
        self.top = self.margin + cv2.getTextSize("Ag", FONT, self.scale, THICKNESS)[0][1]
        self.small = self.scale * 0.85
        (self.controls_w, self.controls_h), self.bottom_baseline = cv2.getTextSize(controls, FONT, self.small, THICKNESS)
        self.controls_y = height - self.margin - self.bottom_baseline
        self.status_x = self.status_y = None
        if status is not None:
            status_w = cv2.getTextSize(status, FONT, self.small, THICKNESS)[0][0]
            self.status_x = width - self.margin - status_w
            self.status_y = self.controls_y
            if self.status_x < self.margin + self.controls_w + 2 * self.margin:
                self.status_y = (
                    self.controls_y - self.controls_h - self.bottom_baseline - 2 * _label_pad(self.controls_h)
                )


def draw_hud(frame: np.ndarray, *, title: str, fps: float | None, controls: str, status: str | None = None) -> None:
    """Title top-left, FPS top-right, controls bottom-left and an optional status bottom-right.

    With ``status=None`` the result is pixel-identical to the Phase 1 camera-test overlay. If the
    status label would overlap the controls (narrow frames), it is drawn on the line above them.
    """
    height, width = frame.shape[:2]
    layout = _HudLayout(width, height, controls, status)
    scale, margin, top, small = layout.scale, layout.margin, layout.top, layout.small

    draw_label(frame, title, margin, top, scale, WHITE)

    fps_text = format_fps(fps)
    fps_w = cv2.getTextSize(fps_text, FONT, scale, THICKNESS)[0][0]
    draw_label(frame, fps_text, width - margin - fps_w, top, scale, GREEN)

    draw_label(frame, controls, margin, layout.controls_y, small, WHITE)

    if status is not None:
        draw_label(frame, status, max(margin, layout.status_x), layout.status_y, small, WHITE)


def hud_bands(width: int, height: int, controls: str, status: str | None) -> tuple[int, int]:
    """``(top_band_bottom_y, bottom_band_top_y)``: rows ``[0, top)`` and ``[bottom, height)`` may hold HUD labels.

    The top band assumes a descender in the title or FPS text (conservative); the bottom band
    includes the status line when :func:`draw_hud` moves it above the controls.
    """
    layout = _HudLayout(width, height, controls, status)
    (_, text_h), descender = cv2.getTextSize("Ag", FONT, layout.scale, THICKNESS)
    top_band = min(height, layout.top + descender + _label_pad(text_h))
    bottom_band = layout.controls_y - layout.controls_h - _label_pad(layout.controls_h)
    if status is not None:
        status_h = cv2.getTextSize(status, FONT, layout.small, THICKNESS)[0][1]
        bottom_band = min(bottom_band, layout.status_y - status_h - _label_pad(status_h))
    return top_band, max(0, bottom_band)


def draw_target_label(frame: np.ndarray, reticle: Reticle, text: str, *, controls: str, status: str | None) -> None:
    """Draw the object label (white) centred under the reticle's ROI, clear of the HUD where possible.

    Tries just below the ROI (above the bottom HUD band), then just above it (below the top band);
    if neither fits, it is drawn below the ROI, clipped to the frame, and may overlap the HUD.
    """
    height, width = frame.shape[:2]
    layout = _HudLayout(width, height, controls, status)
    top_band, bottom_band = hud_bands(width, height, controls, status)
    scale = layout.small
    (text_w, text_h), baseline = cv2.getTextSize(text, FONT, scale, THICKNESS)
    pad = _label_pad(text_h)
    x = min(max(reticle.center_px[0] - text_w // 2, layout.margin), width - layout.margin - text_w)
    x = max(0, x)
    _, roi_top, _, roi_bottom = reticle.roi_box_px
    gap = pad
    below = roi_bottom + gap + pad + text_h  # baseline whose box starts gap rows under the ROI
    above = roi_top - gap - pad - baseline  # baseline whose box ends gap rows over the ROI
    if below + baseline + pad <= bottom_band:
        baseline_y = below
    elif above - text_h - pad >= top_band:
        baseline_y = above
    else:
        baseline_y = max(text_h + pad, min(below, height - baseline - pad))
    draw_label(frame, text, x, baseline_y, scale, WHITE)


Rect = tuple[int, int, int, int]
"""``(x0, y0, x1, y1)`` with inclusive corners, as ``cv2.rectangle`` draws them."""


def reticle_rects(reticle: Reticle, highlighted: bool) -> list[Rect]:
    """The filled rectangles that make up the reticle: 4 crosshair arms, then 8 corner legs.

    Arms leave a square gap around the centre. Corner legs form an L inside each corner of the ROI
    box; highlighted legs are twice as thick.
    """
    m = min(reticle.frame_width, reticle.frame_height)
    side = reticle.roi_side_px
    cx, cy = reticle.center_px
    x0, y0, x1, y1 = reticle.roi_box_px
    bar = max(1, m // 240)
    gap = max(1, side // 8)
    arm = max(1, side // 4)
    leg = max(2, side // 5)
    corner = 2 * bar if highlighted else bar

    by0, by1 = cy - bar // 2, cy - bar // 2 + bar - 1  # rows of the horizontal arms
    bx0, bx1 = cx - bar // 2, cx - bar // 2 + bar - 1  # columns of the vertical arms
    rects: list[Rect] = [
        (cx - gap - arm, by0, cx - gap - 1, by1),
        (cx + gap + 1, by0, cx + gap + arm, by1),
        (bx0, cy - gap - arm, bx1, cy - gap - 1),
        (bx0, cy + gap + 1, bx1, cy + gap + arm),
    ]
    right, bottom = x1 - 1, y1 - 1  # last column and row inside the half-open ROI box
    for x_edge, x_dir in ((x0, 1), (right, -1)):
        for y_edge, y_dir in ((y0, 1), (bottom, -1)):
            x_leg, y_leg = x_edge + x_dir * (leg - 1), y_edge + y_dir * (leg - 1)
            x_cor, y_cor = x_edge + x_dir * (corner - 1), y_edge + y_dir * (corner - 1)
            rects.append((min(x_edge, x_leg), min(y_edge, y_cor), max(x_edge, x_leg), max(y_edge, y_cor)))
            rects.append((min(x_edge, x_cor), min(y_edge, y_leg), max(x_edge, x_cor), max(y_edge, y_leg)))
    return rects


def draw_reticle(frame: np.ndarray, reticle: Reticle, highlighted: bool) -> None:
    """Draw the reticle: a 1 px dark outline under every part, then the parts in the state colour.

    Highlighted state (after an accepted F): amber colour and thicker corner marks, so the cue does
    not rely on colour alone. Only filled rectangles are used (``cv2.line`` widths are not linear in
    thickness in OpenCV 5). Drawing is clipped to the frame and never changes its shape or dtype.
    """
    color = RETICLE_HIGHLIGHT_COLOR if highlighted else RETICLE_IDLE_COLOR
    rects = reticle_rects(reticle, highlighted)
    for x0, y0, x1, y1 in rects:  # outlines first, so no outline covers another part's colour
        cv2.rectangle(frame, (x0 - 1, y0 - 1), (x1 + 1, y1 + 1), RETICLE_OUTLINE_COLOR, thickness=-1)
    for x0, y0, x1, y1 in rects:
        cv2.rectangle(frame, (x0, y0), (x1, y1), color, thickness=-1)
