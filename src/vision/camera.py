"""Reusable camera capture interface for FocusBCI.

Phase 1 scope: open a local camera, deliver frames, report understandable
errors and always release the device. Nothing is recorded, stored or
transmitted by this module.
"""

from __future__ import annotations

import sys
import time
from collections.abc import Callable
from dataclasses import dataclass
from types import TracebackType
from typing import Protocol

import cv2
import numpy as np

Frame = np.ndarray
"""A BGR ``uint8`` image of shape ``(height, width, 3)`` as returned by OpenCV."""


class CameraError(RuntimeError):
    """Base class for every camera-related error."""


class CameraOpenError(CameraError):
    """The device could not be opened or produced no frame during startup."""


class CameraNotFoundError(CameraOpenError):
    """Device enumeration worked and found no camera at the requested index."""


class CameraReadError(CameraError):
    """An opened device stopped delivering frames."""


@dataclass(frozen=True)
class CameraDevice:
    index: int
    name: str


class VideoCaptureLike(Protocol):
    """The subset of ``cv2.VideoCapture`` that :class:`Camera` relies on."""

    def isOpened(self) -> bool: ...

    def read(self) -> tuple[bool, np.ndarray | None]: ...

    def set(self, prop_id: int, value: float) -> bool: ...

    def release(self) -> None: ...


CaptureFactory = Callable[[int, int], VideoCaptureLike]
"""Callable ``(index, backend) -> capture``; ``cv2.VideoCapture`` by default."""

DeviceLister = Callable[[int], "list[CameraDevice] | None"]
"""Callable ``(backend) -> devices``, or ``None`` when enumeration is unavailable."""


def default_backend() -> int:
    """Preferred OpenCV capture backend for the current platform."""
    if sys.platform == "darwin":
        return cv2.CAP_AVFOUNDATION
    return cv2.CAP_ANY


def backend_label(backend: int) -> str:
    """Human-readable name for the backends FocusBCI uses."""
    labels = {cv2.CAP_AVFOUNDATION: "AVFoundation", cv2.CAP_ANY: "auto"}
    return labels.get(backend, f"backend {backend}")


# Backends whose device enumeration is reliable (see cv2.videoio_registry.enumerateDevices).
_ENUMERABLE_BACKENDS = {
    getattr(cv2, name) for name in ("CAP_AVFOUNDATION", "CAP_V4L2", "CAP_MSMF", "CAP_DSHOW") if hasattr(cv2, name)
}


def list_cameras(backend: int | None = None) -> list[CameraDevice] | None:
    """List the cameras a backend can see, without opening any of them.

    Returns ``None`` when enumeration is unavailable (OpenCV < 5, or a backend
    that cannot list devices), so callers never mistake "unknown" for "none".
    On macOS, listing devices captures no image; in testing it worked even
    from a process without camera permission.
    """
    api = default_backend() if backend is None else backend
    enumerate_devices = getattr(getattr(cv2, "videoio_registry", None), "enumerateDevices", None)
    if enumerate_devices is None or api not in _ENUMERABLE_BACKENDS:
        return None
    try:
        infos = enumerate_devices(api)
    except cv2.error:
        return None
    return [CameraDevice(int(info.cam_idx), str(info.cam_name)) for info in infos]


@dataclass(frozen=True)
class CameraConfig:
    """Camera settings.

    Attributes:
        index: Device index as enumerated by the backend (0 = default camera).
        width: Requested frame width in pixels; the device may ignore it.
        height: Requested frame height in pixels; the device may ignore it.
        backend: OpenCV backend id; ``None`` selects :func:`default_backend`.
        startup_timeout_s: Max time to wait for the first valid frame after
            opening (AVFoundation often needs a short warm-up).
        read_timeout_s: Max time :meth:`Camera.read` keeps retrying failed
            reads before raising :class:`CameraReadError`.
    """

    index: int = 0
    width: int | None = None
    height: int | None = None
    backend: int | None = None
    startup_timeout_s: float = 5.0
    read_timeout_s: float = 2.0

    def __post_init__(self) -> None:
        if self.index < 0:
            raise ValueError("index must be >= 0")
        for name in ("width", "height"):
            value = getattr(self, name)
            if value is not None and value <= 0:
                raise ValueError(f"{name} must be a positive integer or None")
        if self.startup_timeout_s <= 0:
            raise ValueError("startup_timeout_s must be > 0")
        if self.read_timeout_s <= 0:
            raise ValueError("read_timeout_s must be > 0")

    def resolved_backend(self) -> int:
        return default_backend() if self.backend is None else self.backend


class Camera:
    """A local camera that delivers BGR frames.

    Usage::

        with Camera(CameraConfig(index=0)) as camera:
            frame = camera.read()

    ``open()`` and ``release()`` are idempotent. ``release()`` is always safe
    to call, including after a failed ``open()``.
    """

    _RETRY_DELAY_S = 0.01

    def __init__(
        self,
        config: CameraConfig | None = None,
        capture_factory: CaptureFactory = cv2.VideoCapture,
        device_lister: DeviceLister = list_cameras,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.config = config or CameraConfig()
        self._capture_factory = capture_factory
        self._device_lister = device_lister
        self._clock = clock
        self._sleep = sleep
        self._capture: VideoCaptureLike | None = None
        self._resolution: tuple[int, int] | None = None
        self._failed_reads = 0

    # -- properties --------------------------------------------------------
    @property
    def is_open(self) -> bool:
        return self._capture is not None

    @property
    def resolution(self) -> tuple[int, int] | None:
        """``(width, height)`` of the delivered frames, known after ``open()``."""
        return self._resolution

    @property
    def backend_name(self) -> str:
        return backend_label(self.config.resolved_backend())

    @property
    def failed_reads(self) -> int:
        """Count of unsuccessful ``capture.read()`` calls inside :meth:`read` since the device was last opened.

        Each failed call is followed by a 10 ms retry delay. Because a failed call may itself block,
        the count is neither a stall duration (count x 10 ms is at most a lower bound) nor a count of
        dropped frames. Warm-up attempts during :meth:`open` and backend exceptions are not counted.
        The count is reset when ``open()`` opens a device and kept after ``release()``.
        """
        return self._failed_reads

    # -- lifecycle ---------------------------------------------------------
    def open(self) -> None:
        """Open the device and wait until it delivers a first valid frame.

        Raises:
            CameraNotFoundError: enumeration found no camera at this index.
            CameraOpenError: the backend failed, the device could not be
                opened (e.g. permission denied or device busy), or no frame
                arrived within ``startup_timeout_s``.
        """
        if self._capture is not None:
            return

        cfg = self.config
        backend = cfg.resolved_backend()
        where = f"camera index {cfg.index} ({backend_label(backend)})"

        try:
            capture = self._capture_factory(cfg.index, backend)
        except cv2.error as exc:
            raise CameraOpenError(f"The OpenCV capture backend failed while opening {where}: {exc}") from exc

        try:
            try:
                opened = capture.isOpened()
                if opened:
                    if cfg.width is not None:
                        capture.set(cv2.CAP_PROP_FRAME_WIDTH, float(cfg.width))
                    if cfg.height is not None:
                        capture.set(cv2.CAP_PROP_FRAME_HEIGHT, float(cfg.height))
            except cv2.error as exc:
                raise CameraOpenError(f"Configuring {where} failed: {exc}") from exc
            if not opened:
                raise self._open_failure(cfg.index, backend, where)
            frame = self._wait_first_frame(capture, where)
        except BaseException:
            capture.release()
            raise

        self._capture = capture
        self._resolution = (int(frame.shape[1]), int(frame.shape[0]))
        self._failed_reads = 0

    def _open_failure(self, index: int, backend: int, where: str) -> CameraOpenError:
        devices = self._device_lister(backend)
        if devices is not None and all(device.index != index for device in devices):
            found = ", ".join(f"{d.index}: {d.name}" for d in devices) or "none"
            return CameraNotFoundError(f"No camera found at index {index}. Cameras available: {found}.")
        return CameraOpenError(
            f"Could not open {where}. Most likely macOS has not granted camera access to the app "
            "that launched Python, or another app is holding the camera."
        )

    def _wait_first_frame(self, capture: VideoCaptureLike, where: str) -> np.ndarray:
        deadline = self._clock() + self.config.startup_timeout_s
        while True:
            try:
                ok, frame = capture.read()
            except cv2.error as exc:
                raise CameraOpenError(f"Reading the first frame from {where} failed: {exc}") from exc
            if ok and frame is not None and frame.size > 0:
                return frame
            if self._clock() >= deadline:
                raise CameraOpenError(
                    f"{where} opened but delivered no frames within "
                    f"{self.config.startup_timeout_s:.1f} s. Possible causes: camera access "
                    "denied by macOS, the device is in use or was disconnected."
                )
            self._sleep(self._RETRY_DELAY_S)

    def read(self) -> Frame:
        """Return the next frame.

        Failed reads are retried for up to ``read_timeout_s``; after that the
        camera is considered lost.

        Raises:
            CameraError: the camera is not open.
            CameraReadError: the device stopped delivering frames.
        """
        if self._capture is None:
            raise CameraError("Camera is not open; call open() first.")

        start = self._clock()
        failures = 0
        while True:
            try:
                ok, frame = self._capture.read()
            except cv2.error as exc:
                raise CameraReadError(f"The capture backend raised an error while reading: {exc}") from exc
            if ok and frame is not None and frame.size > 0:
                return frame
            failures += 1
            self._failed_reads += 1
            if self._clock() - start >= self.config.read_timeout_s:
                raise CameraReadError(
                    f"The camera delivered no frames for {self.config.read_timeout_s:.1f} s "
                    f"({failures} failed reads). It may have been disconnected, taken by another "
                    "app, or its permission revoked."
                )
            self._sleep(self._RETRY_DELAY_S)

    def release(self) -> None:
        """Release the device. Safe to call multiple times."""
        capture, self._capture = self._capture, None
        self._resolution = None
        if capture is not None:
            capture.release()

    # -- context manager ---------------------------------------------------
    def __enter__(self) -> Camera:
        self.open()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.release()
