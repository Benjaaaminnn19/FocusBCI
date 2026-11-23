"""Geometry of the fixed central reticle and its square region of interest (ROI).

Coordinates are pixels in the delivered, unmirrored frame, origin top-left. The ROI box is
half-open: the ROI is ``frame[y0:y1, x0:x1]``. Phase 2 only reports this geometry; it does not
know what object (if any) lies inside the ROI.
"""

from __future__ import annotations

from dataclasses import dataclass

ROI_FRACTION = 0.2
"""ROI side as a fraction of the shorter frame side."""


@dataclass(frozen=True)
class Reticle:
    frame_width: int
    frame_height: int
    roi_fraction: float = ROI_FRACTION

    def __post_init__(self) -> None:
        if self.frame_width < 1 or self.frame_height < 1:
            raise ValueError("frame width and height must be >= 1")
        if not 0 < self.roi_fraction <= 1:
            raise ValueError("roi_fraction must be in (0, 1]")

    @classmethod
    def from_frame_size(cls, width: int, height: int, roi_fraction: float = ROI_FRACTION) -> Reticle:
        return cls(int(width), int(height), float(roi_fraction))

    @property
    def frame_size_px(self) -> tuple[int, int]:
        return (self.frame_width, self.frame_height)

    @property
    def center_px(self) -> tuple[int, int]:
        return (self.frame_width // 2, self.frame_height // 2)

    @property
    def center_norm(self) -> tuple[float, float]:
        cx, cy = self.center_px
        return (cx / self.frame_width, cy / self.frame_height)

    @property
    def roi_side_px(self) -> int:
        shorter = min(self.frame_width, self.frame_height)
        return min(shorter, max(1, int(self.roi_fraction * shorter + 0.5)))

    @property
    def roi_box_px(self) -> tuple[int, int, int, int]:
        """``(x0, y0, x1, y1)``, half-open, always inside the frame."""
        cx, cy = self.center_px
        side = self.roi_side_px
        x0 = min(max(0, cx - side // 2), self.frame_width - side)
        y0 = min(max(0, cy - side // 2), self.frame_height - side)
        return (x0, y0, x0 + side, y0 + side)

    def as_record(self) -> dict:
        """JSON-ready description of the geometry (lists, not tuples)."""
        return {
            "frame_size_px": list(self.frame_size_px),
            "center_px": list(self.center_px),
            "center_norm": list(self.center_norm),
            "roi_fraction": self.roi_fraction,
            "roi_side_px": self.roi_side_px,
            "roi_box_px": list(self.roi_box_px),
        }
