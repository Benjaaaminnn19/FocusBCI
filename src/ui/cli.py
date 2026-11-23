"""Command-line helpers shared by the FocusBCI apps: exit codes, argument types and error messages."""

from __future__ import annotations

import argparse
import os
import sys

from src.vision.camera import CameraError, CameraNotFoundError, CameraOpenError

# Exit codes shared by every app. 1 = unexpected error (Python traceback), 2 = invalid arguments
# (argparse). App-specific codes (such as 5 in src.target_selection) are defined by each app.
EXIT_OK = 0
EXIT_GUI_ERROR = 3
EXIT_CAMERA_ERROR = 4
EXIT_INTERRUPTED = 130


def positive_int(text: str) -> int:
    value = int(text)
    if value <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return value


def non_negative_int(text: str) -> int:
    value = int(text)
    if value < 0:
        raise argparse.ArgumentTypeError("must be >= 0")
    return value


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


def print_camera_error(exc: CameraError) -> None:
    """Explain a camera error on stderr, with the matching remedy."""
    print(f"\n[camera error] {exc}", file=sys.stderr)
    if isinstance(exc, CameraNotFoundError):
        print("Use --camera-index with one of the available indices, or connect a camera.", file=sys.stderr)
    elif isinstance(exc, CameraOpenError) and sys.platform == "darwin":
        print(permission_help(), file=sys.stderr)


def print_gui_error(exc: BaseException) -> None:
    print(f"\n[window error] {exc}", file=sys.stderr)
    print("The live window needs a graphical macOS session (run it from Terminal on the Mac itself).", file=sys.stderr)
