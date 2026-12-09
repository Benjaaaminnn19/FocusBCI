"""Registered model specifications and fail-closed reading of a verified model file. Standard library only.

``read_verified_model`` accepts only a regular file directly inside ``<repo>/models/`` whose base
name is registered, refuses symbolic links (file or folder), requires the injected git check to
confirm that the file is git-ignored, checks the exact size before reading and the SHA-256 of the
bytes it read, and returns those same bytes, so the model is parsed from exactly what was hashed.
There is no option to skip a check. Messages use repository-relative names only and never echo
the user's argument.
"""

from __future__ import annotations

import hashlib
import os
import re
import stat
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path

from src.detection.result import DetectorError
from src.session.detection_schema import class_list_sha256

MODELS_DIR = "models"
_SHA256_HEX = re.compile(r"^[0-9a-f]{64}$")
_READ_CHUNK = 1 << 20
_RE_DOWNLOAD = "delete it and download again only from the official source after approval."


class ModelFileError(DetectorError):
    """The model file is missing, misplaced, unregistered, not git-ignored or has the wrong size."""


class ModelHashMismatchError(ModelFileError):
    """The bytes read do not have the registered SHA-256; they were not loaded."""

    def __init__(self, message: str, *, expected: str, actual: str) -> None:
        super().__init__(message)
        self.expected = expected
        self.actual = actual


@dataclass(frozen=True)
class ModelSpec:
    name: str
    file_name: str  # base name inside models/
    size_bytes: int
    sha256: str
    source_url: str
    license: str
    input_size_px: tuple[int, int]  # (width, height)
    preprocessing: str
    postprocessing: str
    class_names: tuple[str, ...]
    excluded_classes: tuple[str, ...]
    score_threshold: float
    candidate_floor: float
    nms_iou_threshold: float
    pre_nms_top_k: int
    max_detections: int
    max_result_age_s: float
    target_rule: str

    def __post_init__(self) -> None:
        if not self.file_name or self.file_name != os.path.basename(self.file_name) or "\\" in self.file_name:
            raise ValueError("file_name must be a plain base name")
        if self.file_name in (".", ".."):
            raise ValueError("file_name must be a plain base name")
        if type(self.size_bytes) is not int or self.size_bytes < 1:
            raise ValueError("size_bytes must be a positive int")
        if not _SHA256_HEX.match(self.sha256):
            raise ValueError("sha256 must be 64 lowercase hex characters")
        width, height = self.input_size_px
        if width < 32 or height < 32 or width % 32 or height % 32:
            raise ValueError("input_size_px must be positive multiples of 32")
        if len(set(self.class_names)) != len(self.class_names) or not set(self.excluded_classes) <= set(self.class_names):
            raise ValueError("class names must be unique and include every excluded class")
        if not 0.0 <= self.candidate_floor <= self.score_threshold <= 1.0 or not 0.0 <= self.nms_iou_threshold <= 1.0:
            raise ValueError("thresholds must satisfy 0 <= candidate_floor <= score_threshold <= 1")
        if self.pre_nms_top_k < 1 or self.max_detections < 1 or not self.max_result_age_s > 0:
            raise ValueError("pre_nms_top_k, max_detections and max_result_age_s must be positive")

    @property
    def excluded_class_ids(self) -> tuple[int, ...]:
        return tuple(self.class_names.index(name) for name in self.excluded_classes)

    def session_fields(self) -> dict:
        """Model-specific fields of ``session_start.detector`` (JSON-ready, no paths)."""
        return {
            "model_name": self.name,
            "model_file": self.file_name,
            "model_sha256": self.sha256,
            "model_size_bytes": self.size_bytes,
            "model_source_url": self.source_url,
            "model_license": self.license,
            "input_size_px": list(self.input_size_px),
            "preprocessing": self.preprocessing,
            "postprocessing": self.postprocessing,
            "score_threshold": self.score_threshold,
            "candidate_floor": self.candidate_floor,
            "pre_nms_top_k": self.pre_nms_top_k,
            "nms_iou_threshold": self.nms_iou_threshold,
            "max_detections": self.max_detections,
            "class_count": len(self.class_names),
            "class_list_sha256": class_list_sha256(self.class_names),
            "excluded_classes": list(self.excluded_classes),
            "target_rule": self.target_rule,
            "max_result_age_s": self.max_result_age_s,
        }


@dataclass(frozen=True)
class VerifiedModel:
    spec: ModelSpec
    data: bytes = field(repr=False)
    display_path: str  # repository-relative, e.g. "models/<file_name>"


def _refuse_lexically(arg: str, repo_root: Path) -> str:
    """Return the lexical absolute path (symbolic links not resolved) after the lexical checks."""
    if not arg or "\x00" in arg:
        raise ModelFileError("The --model path is empty or invalid.")
    if ".." in re.split(r"[\\/]", arg):
        raise ModelFileError("The --model path must not contain '..'; give models/<file name>.")
    root = os.path.abspath(os.fspath(repo_root))
    path = os.path.abspath(os.path.join(root, arg))
    if os.path.dirname(path) != os.path.join(root, MODELS_DIR):
        raise ModelFileError(f"The model must be a file directly inside {MODELS_DIR}/ (no subfolders, nothing outside it).")
    return path


def _read_exactly(fd: int, expected: int) -> bytes:
    chunks: list[bytes] = []
    total = 0
    while total <= expected:
        chunk = os.read(fd, min(_READ_CHUNK, expected + 1 - total))
        if not chunk:
            break
        chunks.append(chunk)
        total += len(chunk)
    return b"".join(chunks)


def read_verified_model(
    arg: str,
    *,
    repo_root: Path,
    spec_by_name: Mapping[str, ModelSpec],
    check_ignored: Callable[[str], bool | None],
) -> VerifiedModel:
    """Read and verify ``arg`` (relative to ``repo_root``); ``spec_by_name`` maps registered base names to specs.

    Raises:
        ModelFileError: any check failed (nothing was loaded).
        ModelHashMismatchError: the SHA-256 differs (both full hashes are in the message).
    """
    path = _refuse_lexically(arg, repo_root)
    base = os.path.basename(path)
    spec = spec_by_name.get(base)
    if spec is None or spec.file_name != base:
        known = ", ".join(sorted(spec_by_name)) or "none"
        raise ModelFileError(f"The model file name is not registered (registered: {known}).")
    shown = f"{MODELS_DIR}/{base}"
    models_dir = os.path.dirname(path)
    try:
        dir_info = os.lstat(models_dir)
        file_info = os.lstat(path)
    except FileNotFoundError:
        raise ModelFileError(f"{shown} does not exist.") from None
    except OSError as exc:
        raise ModelFileError(f"{shown} could not be checked ({type(exc).__name__}).") from None
    if stat.S_ISLNK(dir_info.st_mode) or not stat.S_ISDIR(dir_info.st_mode):
        raise ModelFileError(f"{MODELS_DIR}/ is a symbolic link or not a folder; refusing to load a model from it.")
    if stat.S_ISLNK(file_info.st_mode):
        raise ModelFileError(f"{shown} is a symbolic link; refusing to load it.")
    if not stat.S_ISREG(file_info.st_mode):
        raise ModelFileError(f"{shown} is not a regular file.")
    try:
        resolved_ok = Path(path).resolve(strict=True).parent == (Path(repo_root) / MODELS_DIR).resolve()
    except (OSError, RuntimeError):
        resolved_ok = False
    if not resolved_ok:
        raise ModelFileError(f"{shown} does not resolve to a file inside {MODELS_DIR}/; refusing to load it.")

    ignored = check_ignored(shown)
    if ignored is False:
        raise ModelFileError(f"{shown} is not git-ignored; restore the /models/ rule in .gitignore before using it.")
    if ignored is not True:
        raise ModelFileError(f"Could not verify with git that {shown} is git-ignored; refusing to load it.")

    flags = os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    try:
        fd = os.open(path, flags)
    except OSError as exc:
        raise ModelFileError(f"{shown} could not be opened ({type(exc).__name__}).") from None
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or (info.st_dev, info.st_ino) != (file_info.st_dev, file_info.st_ino):
            raise ModelFileError(f"{shown} changed while it was being checked; refusing to load it.")
        if info.st_size != spec.size_bytes:
            raise ModelFileError(
                f"{shown} is {info.st_size} bytes, expected {spec.size_bytes}; the file was NOT read or loaded; "
                + _RE_DOWNLOAD
            )
        try:
            data = _read_exactly(fd, spec.size_bytes)
        except OSError as exc:
            raise ModelFileError(f"{shown} could not be read ({type(exc).__name__}).") from None
    finally:
        os.close(fd)
    if len(data) != spec.size_bytes:
        raise ModelFileError(f"{shown} changed size while it was being read; the file was NOT loaded.")
    actual = hashlib.sha256(data).hexdigest()
    if actual != spec.sha256:
        raise ModelHashMismatchError(
            f"{shown} has SHA-256 {actual}, expected {spec.sha256}; the file was NOT loaded; " + _RE_DOWNLOAD,
            expected=spec.sha256,
            actual=actual,
        )
    return VerifiedModel(spec=spec, data=data, display_path=shown)
