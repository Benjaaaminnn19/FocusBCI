"""FOCUSBCI — Camera test (Phase 1).

Shows live video from a local camera with a measured FPS overlay.
Nothing is recorded, saved or transmitted.

Run from the project root:

    .venv/bin/python -m src.camera_test                     # live window
    .venv/bin/python -m src.camera_test --probe-frames 90   # headless check

Controls (the live window must have keyboard focus): Q or ESC to quit.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from typing import Protocol

if __package__ in (None, ""):
    # Also allow `python src/camera_test.py` (not only `python -m src.camera_test`).
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import cv2
import numpy as np

from src.ui.cli import (
    EXIT_CAMERA_ERROR,
    EXIT_GUI_ERROR,
    EXIT_INTERRUPTED,
    EXIT_OK,
    host_app_hint,
    non_negative_int,
    permission_help,
    positive_int,
    print_camera_error,
    print_gui_error,
)
from src.ui.overlay import draw_hud, format_fps
from src.ui.window import QUIT_KEYS, GuiError, WindowCloseWatcher, close_windows, is_quit_key
from src.vision.camera import Camera, CameraConfig, CameraError
from src.vision.fps import FpsMeter

# Public names of this module, including objects re-exported from src/ui (where the shared
# helpers live since Phase 2).
__all__ = [
    "CONTROLS_TEXT", "EXIT_CAMERA_ERROR", "EXIT_GUI_ERROR", "EXIT_INTERRUPTED", "EXIT_OK", "QUIT_KEYS",
    "TITLE_TEXT", "WINDOW_NAME", "FrameSource", "GuiError", "draw_overlay", "format_fps", "host_app_hint",
    "is_quit_key", "main", "parse_args", "permission_help", "run_probe", "run_viewer",
]

# The window name stays ASCII: UTF-8 handling of the macOS title bar is unverified.
# The on-screen overlay shows the exact title (OpenCV 5 renders the em dash).
WINDOW_NAME = "FOCUSBCI - CAMERA TEST"
TITLE_TEXT = "FOCUSBCI — CAMERA TEST"
CONTROLS_TEXT = "Q / ESC: quit"


class FrameSource(Protocol):
    def read(self) -> np.ndarray: ...


# -- overlay -------------------------------------------------------------------
def draw_overlay(frame: np.ndarray, fps: float | None) -> None:
    """Draw title (top-left), FPS (top-right) and controls (bottom-left) onto ``frame`` in place."""
    draw_hud(frame, title=TITLE_TEXT, fps=fps, controls=CONTROLS_TEXT)


# -- modes -----------------------------------------------------------------------
def run_probe(camera: FrameSource, frames: int) -> int:
    """Read ``frames`` frames without opening any window and report the measured rate."""
    start = time.monotonic()
    for _ in range(frames):
        camera.read()
    elapsed = time.monotonic() - start
    fps = frames / elapsed if elapsed > 0 else float("nan")
    print(f"Probe OK: read {frames} frames in {elapsed:.2f} s -> measured capture rate {fps:.1f} FPS (no window).")
    return EXIT_OK


def run_viewer(camera: FrameSource) -> int:
    """Show live video until Q/ESC is pressed or the window is closed."""
    try:
        cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_AUTOSIZE)
    except cv2.error as exc:
        raise GuiError(f"Could not create the OpenCV window: {exc}") from exc

    meter = FpsMeter()
    close_watcher = WindowCloseWatcher(WINDOW_NAME)
    try:
        while True:
            frame = camera.read()
            try:
                draw_overlay(frame, meter.tick())
                cv2.imshow(WINDOW_NAME, frame)
                key = cv2.waitKeyEx(1)
            except cv2.error as exc:
                raise GuiError(f"Could not update the OpenCV window: {exc}") from exc

            if is_quit_key(key):
                print("Quit requested by keyboard.")
                break
            if close_watcher.closed():  # closed with the mouse (see WindowCloseWatcher)
                print("Window closed.")
                break
    finally:
        close_windows()

    if meter.fps is not None:
        print(f"Last measured display-loop rate: {meter.fps:.1f} FPS.")
    return EXIT_OK


# -- entry point -------------------------------------------------------------------
def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m src.camera_test",
        description="FocusBCI Phase 1 camera test: live video with measured FPS. Nothing is recorded.",
    )
    parser.add_argument("--camera-index", type=non_negative_int, default=0, help="camera device index (default: 0)")
    parser.add_argument("--width", type=positive_int, default=None, help="requested frame width; use with --height")
    parser.add_argument("--height", type=positive_int, default=None, help="requested frame height; use with --width")
    parser.add_argument(
        "--probe-frames",
        type=positive_int,
        default=None,
        metavar="N",
        help="headless check: read N frames without opening a window, report measured FPS and exit",
    )
    args = parser.parse_args(argv)
    if (args.width is None) != (args.height is None):
        parser.error("--width and --height must be given together")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    camera = Camera(CameraConfig(index=args.camera_index, width=args.width, height=args.height))
    print("FOCUSBCI — Camera test (Phase 1). Local only: nothing is recorded or transmitted.", flush=True)
    print(f"Opening camera index {args.camera_index} via {camera.backend_name}...", flush=True)
    try:
        camera.open()
        width, height = camera.resolution or (0, 0)
        print(f"Camera opened: {width}x{height}.", flush=True)
        if args.width is not None and (width, height) != (args.width, args.height):
            print(f"Note: requested {args.width}x{args.height}; the device delivers {width}x{height}.")
        if args.probe_frames:
            return run_probe(camera, args.probe_frames)
        print("Showing live video. Focus the window and press Q or ESC to quit.", flush=True)
        return run_viewer(camera)
    except CameraError as exc:
        print_camera_error(exc)
        return EXIT_CAMERA_ERROR
    except GuiError as exc:
        print_gui_error(exc)
        return EXIT_GUI_ERROR
    except KeyboardInterrupt:
        print("\nInterrupted (Ctrl+C).")
        return EXIT_INTERRUPTED
    finally:
        was_open = camera.is_open
        camera.release()
        if was_open:
            print("Camera released.")


if __name__ == "__main__":
    sys.exit(main())
