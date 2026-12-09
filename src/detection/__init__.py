"""Optional local object detection (Phase 3): verified model loading, the object-under-reticle rule, a worker.

Importing this package never imports cv2 or numpy: it re-exports standard-library names only. The
OpenCV runtime is ``src.detection.opencv_dnn.OpenCvDnnDetector`` (the only module of this package
that imports cv2) and the numpy decoder is ``src.detection.yolox_decode``. Frames are processed in
memory only; nothing here writes a file, and ``person`` is never a detection (see ``EXCLUDED_CLASSES``).
"""

from src.detection.model_file import ModelFileError, ModelHashMismatchError, ModelSpec, VerifiedModel, read_verified_model
from src.detection.registry import KNOWN_MODELS
from src.detection.result import Detection, DetectionResult, Detector, DetectorError, InferenceError, ModelLoadError
from src.detection.target import Candidate, TargetChoice, choose_target, format_target
from src.detection.worker import SCHEDULING, BackgroundDetection, DetectionRunner

__all__ = [
    "KNOWN_MODELS",
    "SCHEDULING",
    "BackgroundDetection",
    "Candidate",
    "Detection",
    "DetectionResult",
    "DetectionRunner",
    "Detector",
    "DetectorError",
    "InferenceError",
    "ModelFileError",
    "ModelHashMismatchError",
    "ModelLoadError",
    "ModelSpec",
    "TargetChoice",
    "VerifiedModel",
    "choose_target",
    "format_target",
    "read_verified_model",
]
