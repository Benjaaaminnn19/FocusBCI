"""Allowlisted software, platform and git metadata for ``session_start``.

Only the values listed here are collected. Deliberately never used: hostname (``platform.node``,
``platform.uname``, ``socket.gethostname``), username, ``sys.executable``, ``sys.argv``, paths,
environment variables, locale or time zone, and git author or config data.

Git runs locally and read-only (``--no-optional-locks``, so ``git status`` does not write the
index). Only the commit hash and two booleans are kept from its output.
"""

from __future__ import annotations

import platform
import re
import subprocess
import time
from collections.abc import Callable
from pathlib import Path

GitRunner = Callable[..., subprocess.CompletedProcess]
_COMMIT_HASH = re.compile(r"^[0-9a-f]{40}$")


def _git(repo_root: Path, args: list[str], run: GitRunner) -> subprocess.CompletedProcess | None:
    try:
        return run(
            ["git", "--no-optional-locks", *args],
            cwd=str(repo_root),
            shell=False,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=2,
            check=False,
        )
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def git_info(repo_root: Path, *, run: GitRunner = subprocess.run) -> dict:
    """``git_commit`` (40-hex or None), ``git_dirty_tracked`` and ``git_untracked_present`` (bool or None)."""
    info: dict = {"git_commit": None, "git_dirty_tracked": None, "git_untracked_present": None}
    head = _git(repo_root, ["rev-parse", "HEAD"], run)
    if head is not None and head.returncode == 0:
        commit = (head.stdout or "").strip()
        if _COMMIT_HASH.match(commit):
            info["git_commit"] = commit
    # --untracked-files=normal overrides a user config that hides untracked files.
    status = _git(repo_root, ["status", "--porcelain", "--untracked-files=normal"], run)
    if status is not None and status.returncode == 0:
        lines = [line for line in (status.stdout or "").splitlines() if line.strip()]
        info["git_dirty_tracked"] = any(not line.startswith("??") for line in lines)
        info["git_untracked_present"] = any(line.startswith("??") for line in lines)
    return info


def git_check_ignored(repo_root: Path, rel_path: str, *, run: GitRunner = subprocess.run) -> bool | None:
    """True if git ignores ``rel_path``, False if not, None if git could not answer."""
    result = _git(repo_root, ["check-ignore", "-q", rel_path], run)
    if result is None:
        return None
    return {0: True, 1: False}.get(result.returncode)


def collect_metadata(*, repo_root: Path, run: GitRunner = subprocess.run, library_versions: dict[str, str]) -> dict:
    """``software``, ``platform`` and ``clock`` objects for ``session_start``.

    ``library_versions`` holds the OpenCV and NumPy versions, passed in by the app so that this
    module stays free of those imports.
    """
    clock_info = time.get_clock_info("monotonic")
    return {
        "software": {
            **git_info(repo_root, run=run),
            "python": platform.python_version(),
            "opencv": library_versions.get("opencv"),
            "numpy": library_versions.get("numpy"),
        },
        "platform": {
            "system": platform.system(),
            "macos_version": platform.mac_ver()[0] or None,
            "machine": platform.machine(),
        },
        "clock": {
            "name": "time.monotonic",
            "implementation": clock_info.implementation,
            "resolution_s": clock_info.resolution,
        },
    }
