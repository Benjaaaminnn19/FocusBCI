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
import os
import sys
import time
from pathlib import Path
from typing import Protocol

if __package__ in (None, ""):
    # Also allow `python src/camera_test.py` (not only `python -m src.camera_test`).
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import cv2
import numpy as np

from src.vision.camera import Camera, CameraConfig, CameraError, CameraNotFoundError, CameraOpenError
from src.vision.fps import FpsMeter

# The window name stays ASCII: UTF-8 handling of the macOS title bar is unverified.
# The on-screen overlay shows the exact title (OpenCV 5 renders the em dash).
WINDOW_NAME = "FOCUSBCI - CAMERA TEST"
TITLE_TEXT = "FOCUSBCI — CAMERA TEST"
CONTROLS_TEXT = "Q / ESC: quit"
QUIT_KEYS = frozenset({ord("q"), ord("Q"), 27})  # 27 = ESC

# Exit codes. 1 = unexpected error (Python traceback), 2 = invalid arguments (argparse).
EXIT_OK = 0
EXIT_GUI_ERROR = 3
EXIT_CAMERA_ERROR = 4
EXIT_INTERRUPTED = 130

_FONT = cv2.FONT_HERSHEY_SIMPLEX
_THICKNESS = 1  # one weight for drawing and measuring (OpenCV 5 maps thickness to font weight)
_WHITE = (255, 255, 255)
_GREEN = (80, 220, 80)


class GuiError(RuntimeError):
    """The OpenCV window could not be created or updated."""


class FrameSource(Protocol):
    def read(self) -> np.ndarray: ...


# -- overlay -------------------------------------------------------------------
def format_fps(fps: float | None) -> str:
    """FPS label; shows ``--`` until a real measurement exists."""
    return "FPS: --" if fps is None else f"FPS: {fps:.1f}"


def _label(frame: np.ndarray, text: str, x: int, baseline_y: int, scale: float, color: tuple[int, int, int]) -> None:
    """Draw ``text`` on a darkened box so it stays legible on any background."""
    (text_w, text_h), baseline = cv2.getTextSize(text, _FONT, scale, _THICKNESS)
    pad = max(3, round(text_h * 0.35))
    x0, y0 = max(0, x - pad), max(0, baseline_y - text_h - pad)
    x1, y1 = min(frame.shape[1], x + text_w + pad), min(frame.shape[0], baseline_y + baseline + pad)
    box = frame[y0:y1, x0:x1]
    if box.size:
        box[:] = cv2.convertScaleAbs(box, alpha=0.35)
    cv2.putText(frame, text, (x, baseline_y), _FONT, scale, color, _THICKNESS, cv2.LINE_AA)


def draw_overlay(frame: np.ndarray, fps: float | None) -> None:
    """Draw title (top-left), FPS (top-right) and controls (bottom-left) onto ``frame`` in place."""
    height, width = frame.shape[:2]
    scale = max(0.45, min(1.0, width / 1280 * 0.7))
    margin = max(8, int(width * 0.015))
    top = margin + cv2.getTextSize("Ag", _FONT, scale, _THICKNESS)[0][1]

    _label(frame, TITLE_TEXT, margin, top, scale, _WHITE)

    fps_text = format_fps(fps)
    fps_w = cv2.getTextSize(fps_text, _FONT, scale, _THICKNESS)[0][0]
    _label(frame, fps_text, width - margin - fps_w, top, scale, _GREEN)

    small = scale * 0.85
    bottom_baseline = cv2.getTextSize(CONTROLS_TEXT, _FONT, small, _THICKNESS)[1]
    _label(frame, CONTROLS_TEXT, margin, height - margin - bottom_baseline, small, _WHITE)


# -- GUI helpers -----------------------------------------------------------------
def is_quit_key(key: int) -> bool:
    """True for Q, q or ESC. Expects the full code from ``cv2.waitKeyEx`` (no 8-bit masking)."""
    return key in QUIT_KEYS


def _window_visible(name: str) -> bool:
    try:
        return cv2.getWindowProperty(name, cv2.WND_PROP_VISIBLE) >= 1
    except cv2.error:
        return False


def _close_windows() -> None:
    try:
        cv2.destroyAllWindows()
        for _ in range(5):  # macOS needs a few event-loop turns to actually close windows
            cv2.waitKey(1)
    except cv2.error:
        pass  # nothing left to close; never mask the original error during cleanup


_KNOWN_HOSTS = {
    "com.apple.Terminal": "Terminal",
    "com.googlecode.iterm2": "iTerm",
    "com.microsoft.VSCode": "Visual Studio Code",
    "Apple_Terminal": "Terminal",
    "iTerm.app": "iTerm",
    "vscode": "Visual Studio Code",
}


def host_app_hint(environ: dict[str, str] | None = None) -> str:
    """Best-effort name of the app that launched Python (macOS attributes camera access to it)."""
    env = os.environ if environ is None else environ
    if env.get("CLAUDECODE") == "1":
        return "Claude Code (camera access was not authorized from it in testing; run this test from Terminal instead)"
    for key in ("__CFBundleIdentifier", "TERM_PROGRAM"):
        value = env.get(key, "")
        if value:
            return _KNOWN_HOSTS.get(value, value)
    return "the app that launched this terminal"


def permission_help() -> str:
    return (
        "\nHow to fix camera access on macOS:\n"
        f"  App that launched Python: {host_app_hint()}\n"
        "  (macOS grants camera access to that app, not to Python itself.)\n"
        "  1. First run from that app? macOS may show a dialog: click Allow, then run this test again.\n"
        "  2. Otherwise open System Settings > Privacy & Security > Camera and enable that app.\n"
        "     If you changed the setting while the app was open, quit it (Cmd+Q), reopen it and retry.\n"
        "  3. If access is already granted: close other apps that may be using the camera and retry.\n"
        "  Recommended: run FocusBCI from Terminal (Applications > Utilities > Terminal).\n"
        "  Note: OpenCV may suggest 'tccutil reset Camera'. That resets camera permission for ALL apps\n"
        "  on this Mac; prefer System Settings."
    )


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
    seen_visible = False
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
            # Window closed with the mouse: only trust this once it has been seen visible,
            # because some backends report "not visible" when the property is unsupported.
            if _window_visible(WINDOW_NAME):
                seen_visible = True
            elif seen_visible:
                print("Window closed.")
                break
    finally:
        _close_windows()

    if meter.fps is not None:
        print(f"Last measured display-loop rate: {meter.fps:.1f} FPS.")
    return EXIT_OK


# -- entry point -------------------------------------------------------------------
def _positive_int(text: str) -> int:
    value = int(text)
    if value <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return value


def _non_negative_int(text: str) -> int:
    value = int(text)
    if value < 0:
        raise argparse.ArgumentTypeError("must be >= 0")
    return value


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m src.camera_test",
        description="FocusBCI Phase 1 camera test: live video with measured FPS. Nothing is recorded.",
    )
    parser.add_argument("--camera-index", type=_non_negative_int, default=0, help="camera device index (default: 0)")
    parser.add_argument("--width", type=_positive_int, default=None, help="requested frame width; use with --height")
    parser.add_argument("--height", type=_positive_int, default=None, help="requested frame height; use with --width")
    parser.add_argument(
        "--probe-frames",
        type=_positive_int,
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
    except CameraNotFoundError as exc:
        print(f"\n[camera error] {exc}", file=sys.stderr)
        print("Use --camera-index with one of the available indices, or connect a camera.", file=sys.stderr)
        return EXIT_CAMERA_ERROR
    except CameraOpenError as exc:
        print(f"\n[camera error] {exc}", file=sys.stderr)
        if sys.platform == "darwin":
            print(permission_help(), file=sys.stderr)
        return EXIT_CAMERA_ERROR
    except CameraError as exc:
        print(f"\n[camera error] {exc}", file=sys.stderr)
        return EXIT_CAMERA_ERROR
    except GuiError as exc:
        print(f"\n[window error] {exc}", file=sys.stderr)
        print("The live window needs a graphical macOS session (run it from Terminal on the Mac itself).", file=sys.stderr)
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
