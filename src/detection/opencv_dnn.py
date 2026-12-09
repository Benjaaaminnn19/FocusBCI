# Adapted from opencv_zoo models/object_detection_yolox/demo.py (letterbox) and yolox.py (preprocess, infer),
# revision 78c368f74ce73ee28fc7a1be418a598c71b58b52 (https://huggingface.co/opencv/object_detection_yolox).
# Copyright (c) 2021-2022 Megvii Inc. Licensed under the Apache License, Version 2.0; see THIRD_PARTY_NOTICES.md.
# Modified for FocusBCI: the net is parsed from verified in-memory bytes, the resized image is at least 1 px,
# the NCHW blob is made contiguous, the output is shape-checked, and decoding is in yolox_decode.py.
"""OpenCV DNN runtime for the registered YOLOX model. The only module of ``src.detection`` that imports cv2.

The net is parsed with ``cv2.dnn.readNetFromONNX(buffer)`` from the bytes returned by
``read_verified_model``; a path is never accepted, so nothing can be swapped between the hash check
and the load. Frames and blobs stay in memory; nothing is written.
"""

from __future__ import annotations

import cv2
import numpy as np

from src.detection.model_file import ModelSpec
from src.detection.result import Detection, InferenceError, ModelLoadError
from src.detection.yolox_decode import anchor_grid, output_matrix, postprocess

__all__ = ["InferenceError", "ModelLoadError", "OpenCvDnnDetector", "letterbox", "load_warmed_up", "preprocess"]

PAD_VALUE = 114.0


def letterbox(image: np.ndarray, input_size_px: tuple[int, int]) -> tuple[np.ndarray, float]:
    """Resize (INTER_LINEAR) into the top-left of a float32 canvas filled with 114; returns (canvas, ratio)."""
    width, height = input_size_px
    image_height, image_width = image.shape[:2]
    ratio = min(height / image_height, width / image_width)
    new_width = min(width, max(1, int(image_width * ratio)))
    new_height = min(height, max(1, int(image_height * ratio)))
    padded = np.full((height, width, 3), PAD_VALUE, dtype=np.float32)
    resized = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_LINEAR)
    padded[:new_height, :new_width] = resized.astype(np.float32)
    return padded, ratio


def preprocess(frame: np.ndarray, input_size_px: tuple[int, int]) -> tuple[np.ndarray, float]:
    """BGR uint8 frame -> ((1, 3, H, W) float32 RGB blob, letterbox ratio). Mean/std are not applied, as in the zoo."""
    padded, ratio = letterbox(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), input_size_px)
    return np.ascontiguousarray(np.transpose(padded, (2, 0, 1))[np.newaxis]), ratio


class OpenCvDnnDetector:
    """Owns one ``cv2.dnn.Net``. After the warm-up only one thread may call :meth:`detect`."""

    def __init__(self, model_bytes: bytes, spec: ModelSpec) -> None:
        if type(model_bytes) is not bytes:
            raise TypeError("OpenCvDnnDetector accepts only the verified model bytes, never a path")
        self.spec = spec
        self.last_output_dtype: str | None = None  # dtype of the raw forward() output, before any cast
        self._grids, self._strides = anchor_grid(spec.input_size_px)
        self._columns = 5 + len(spec.class_names)
        try:
            self._net = cv2.dnn.readNetFromONNX(np.frombuffer(model_bytes, dtype=np.uint8))
        except cv2.error as exc:
            raise ModelLoadError("OpenCV could not parse the verified model bytes (cv2.error).") from exc

    def runtime_info(self) -> dict:
        """Engine, backend and target as FocusBCI requests them (OpenCV defaults, never set and not queried from
        OpenCV); ``num_threads`` is read from ``cv2.getNumThreads()``.

        Backend and target are not set because OpenCV 5.1's graph engine warns that targets are not supported.
        """
        return {
            "runtime": "opencv_dnn",
            "engine": "ENGINE_AUTO",
            "backend": "DNN_BACKEND_DEFAULT",
            "target": "DNN_TARGET_CPU",
            "num_threads": int(cv2.getNumThreads()),
        }

    def warm_up(self) -> None:
        """One forward pass on a zero input; checks the output shape (an FP16 output is cast to float32)."""
        width, height = self.spec.input_size_px
        try:
            self._forward(np.zeros((1, 3, height, width), dtype=np.float32))
        except (cv2.error, ValueError) as exc:
            raise ModelLoadError(f"The model's warm-up forward pass failed ({type(exc).__name__}).") from exc

    def detect(self, frame: np.ndarray) -> tuple[Detection, ...]:
        if not isinstance(frame, np.ndarray) or frame.dtype != np.uint8 or frame.ndim != 3 or frame.shape[2] != 3:
            raise InferenceError("detect() expects a BGR uint8 frame of shape (H, W, 3).")
        height, width = frame.shape[:2]
        if height < 1 or width < 1:
            raise InferenceError("detect() received an empty frame.")
        try:
            blob, ratio = preprocess(frame, self.spec.input_size_px)
            dets = self._forward(blob)
            return postprocess(
                dets, grids=self._grids, strides=self._strides, spec=self.spec, ratio=ratio, frame_size_px=(width, height)
            )
        except (cv2.error, ValueError) as exc:
            raise InferenceError(f"Inference failed ({type(exc).__name__}).") from exc

    def _forward(self, blob: np.ndarray) -> np.ndarray:
        self._net.setInput(blob)
        raw = np.asarray(self._net.forward())
        self.last_output_dtype = str(raw.dtype)
        return output_matrix(raw, n_anchors=len(self._grids), n_columns=self._columns)


def load_warmed_up(spec: ModelSpec, model_bytes: bytes) -> OpenCvDnnDetector:
    """Parse the verified bytes and run the warm-up pass on the calling thread (the apps' default detector factory)."""
    detector = OpenCvDnnDetector(model_bytes, spec)
    detector.warm_up()
    return detector
