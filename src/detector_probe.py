"""FOCUSBCI — Detector probe (Phase 3, verification level 3a). No camera, no window, no file written.

Checks the registered model on this machine with synthetic input only: verifies the file (location,
git-ignore rule via the real git, size, SHA-256), parses it from the verified bytes and runs the
warm-up on the main thread, then times inferences on a background worker thread (the path the app
uses: the net is created on the main thread and used on the worker). It also measures main-thread
tick intervals with the worker off and on. Output: n / min / median / max of each timing series, plus
one load time, detection totals and peak memory. The numbers describe synthetic input in this
process; they are not camera frames, not the app's display loop and not H-T3.

Run from the project root:

    .venv/bin/python -m src.detector_probe --model models/object_detection_yolox_2022nov.onnx --iterations 20
"""

from __future__ import annotations

import argparse
import resource
import statistics
import subprocess
import sys
import time
from collections.abc import Callable, Mapping
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np

from src.detection.model_file import ModelSpec, read_verified_model
from src.detection.opencv_dnn import load_warmed_up
from src.detection.registry import KNOWN_MODELS
from src.detection.result import Detector, DetectorError, InferenceError
from src.detection.worker import BackgroundDetection
from src.detection.yolox_decode import anchor_grid
from src.session.metadata import git_check_ignored
from src.ui.cli import EXIT_INTERRUPTED, EXIT_OK, positive_int

EXIT_DETECTOR_ERROR = 6  # same meaning as in src.target_selection
REPO_ROOT = Path(__file__).resolve().parents[1]
RESULT_TIMEOUT_S = 120.0
TICK_SLEEP_S = 0.005
LABEL = "Synthetic input in this process: not camera frames, not the app's display loop, not H-T3."


def synthetic_frames(width: int, height: int) -> dict[str, np.ndarray]:
    """BGR uint8 test inputs: all zeros, and a fixed numeric pattern (no image content of any kind)."""
    rows, cols = np.indices((height, width))
    pattern = np.stack([(cols + 2 * rows) % 256, (3 * cols + rows) % 256, (cols * rows) % 256], axis=2)
    return {"zeros": np.zeros((height, width, 3), np.uint8), "pattern": pattern.astype(np.uint8)}


def series_line(label: str, values: list[float]) -> str:
    if not values:
        return f"  {label}: n=0: not available"
    return (
        f"  {label}: n={len(values)}  min={min(values):.6g}  median={statistics.median(values):.6g}  "
        f"max={max(values):.6g} s"
    )


def time_inferences(
    runner: BackgroundDetection, frame: np.ndarray, iterations: int, clock: Callable[[], float]
) -> tuple[list[float], int]:
    """Run ``iterations`` inferences of ``frame`` one after the other on the worker; durations and detection count."""
    durations, detections = [], 0
    for index in range(iterations):
        if not runner.submit_if_idle(index, frame, clock()):
            raise InferenceError("The worker was not idle between probe inferences.")
        if not runner.wait_for_result(RESULT_TIMEOUT_S):
            runner.raise_if_failed()
            raise InferenceError(f"No inference result within {RESULT_TIMEOUT_S:g} s.")
        result = runner.take_new_result()
        durations.append(result.t_infer_end - result.t_infer_start)
        detections += len(result.detections)
    return durations, detections


def tick_intervals(
    ticks: int, clock: Callable[[], float], sleep: Callable[[float], None], on_tick: Callable[[int], None] | None = None
) -> list[float]:
    """Intervals between consecutive main-thread ticks of ``sleep(TICK_SLEEP_S)`` plus ``on_tick``."""
    intervals = []
    previous = clock()
    for index in range(ticks):
        sleep(TICK_SLEEP_S)
        if on_tick is not None:
            on_tick(index)
        now = clock()
        intervals.append(now - previous)
        previous = now
    return intervals


def peak_memory_text() -> str:
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    unit = "bytes" if sys.platform == "darwin" else "KiB"
    return f"Peak resident set size of this process (getrusage ru_maxrss): {peak} {unit}"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m src.detector_probe",
        description=(
            "FocusBCI Phase 3 level-3a probe: verify and load the registered detector model and time it on "
            "synthetic input. No camera, no window, no file written."
        ),
    )
    parser.add_argument("--model", required=True, metavar="PATH", help="registered model file inside models/")
    parser.add_argument("--iterations", type=positive_int, default=20, help="inferences per synthetic input (default: 20)")
    parser.add_argument("--width", type=positive_int, default=1920, help="synthetic frame width (default: 1920)")
    parser.add_argument("--height", type=positive_int, default=1080, help="synthetic frame height (default: 1080)")
    parser.add_argument("--ticks", type=positive_int, default=200, help="main-thread ticks per condition (default: 200)")
    return parser.parse_args(argv)


def main(
    argv: list[str] | None = None,
    *,
    repo_root: Path | None = None,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
    git_runner: Callable[..., subprocess.CompletedProcess] = subprocess.run,
    models: Mapping[str, ModelSpec] = KNOWN_MODELS,
    detector_factory: Callable[[ModelSpec, bytes], Detector] = load_warmed_up,
) -> int:
    args = parse_args(argv)
    root = REPO_ROOT if repo_root is None else Path(repo_root)
    print("FOCUSBCI — Detector probe (Phase 3, level 3a). Synthetic input only: no camera, no window, no file written.")
    runner: BackgroundDetection | None = None
    try:
        verified = read_verified_model(
            args.model,
            repo_root=root,
            spec_by_name=models,
            check_ignored=lambda rel: git_check_ignored(root, rel, run=git_runner),
        )
        spec = verified.spec
        print(f"Model: {verified.display_path} verified: {spec.size_bytes} bytes, SHA-256 {spec.sha256}, git-ignored.")
        t_start = clock()
        detector = detector_factory(spec, verified.data)
        load_s = clock() - t_start
        del verified
        anchors = len(anchor_grid(spec.input_size_px)[0])
        dtype = getattr(detector, "last_output_dtype", None) or "not reported"
        print(
            f"Parse of the verified bytes + warm-up on the main thread: {load_s:.6g} s (one measurement). "
            f"Warm-up output check passed: shape (1, {anchors}, {5 + len(spec.class_names)}); "
            f"raw output dtype {dtype} (decoded as float32)."
        )
        info = getattr(detector, "runtime_info", None)
        if callable(info):
            runtime = info()
            print(
                f"Runtime: {runtime.get('runtime')}; num_threads {runtime.get('num_threads')} (read from OpenCV); "
                f"engine {runtime.get('engine')}, backend {runtime.get('backend')}, target {runtime.get('target')} "
                "(the values FocusBCI requests: OpenCV defaults, never set and not queried from OpenCV)."
            )

        frames = synthetic_frames(args.width, args.height)
        print(f"Main-thread tick intervals (sleep {TICK_SLEEP_S * 1000:g} ms per tick):")
        print(series_line("no worker thread yet", tick_intervals(args.ticks, clock, sleep)))
        runner = BackgroundDetection(detector, clock)
        runner.start()  # only now: runner is stored, so the finally closes it
        print(
            f"Inference on the background worker thread (net created on the main thread, used on the worker), "
            f"{args.width}x{args.height} letterboxed to {spec.input_size_px[0]}x{spec.input_size_px[1]}:"
        )
        for name, frame in frames.items():
            durations, count = time_inferences(runner, frame, args.iterations, clock)
            print(series_line(f"{name}: detect() time incl. pre- and post-processing", durations))
            print(f"  {name}: detections returned in total: {count} (synthetic input; no meaning)")

        busy = frames["pattern"]

        def keep_worker_busy(index: int) -> None:
            runner.raise_if_failed()
            runner.take_new_result()
            runner.submit_if_idle(index, busy, clock())

        print("Main-thread tick intervals while the worker infers continuously:")
        print(series_line("worker busy", tick_intervals(args.ticks, clock, sleep, keep_worker_busy)))
        runner.raise_if_failed()
    except DetectorError as exc:
        print(f"\n[detector error] {exc}", file=sys.stderr)
        return EXIT_DETECTOR_ERROR
    except KeyboardInterrupt:
        print("\nInterrupted (Ctrl+C).")
        return EXIT_INTERRUPTED
    finally:
        if runner is not None:
            runner.close()
    print(peak_memory_text())
    print(LABEL + " Descriptive only (n, min, median, max).")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
