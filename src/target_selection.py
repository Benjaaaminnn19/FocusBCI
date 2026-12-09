"""FOCUSBCI — Target selection (Phase 2).

Live video with a fixed central reticle. Pressing F marks "I want to focus on what is under the
reticle": the F key is an experimental proxy for a voluntary focus intention, NOT thought
detection. Each F event and every frame's timing are logged locally to data/sessions/ (unless
--no-log). No image, pixel value or video is ever stored, and nothing is transmitted.

Run from the project root (in Terminal.app, which has camera access):

    .venv/bin/python -m src.target_selection
    .venv/bin/python -m src.target_selection --no-log      # practice run, writes nothing
    .venv/bin/python -m src.target_selection --model models/object_detection_yolox_2022nov.onnx

Controls (the video window must have keyboard focus): F to select, Q or ESC to quit.

With ``--model`` (Phase 3, off by default) a registered local object detector runs on the CPU in a
background thread; the label of the object under the reticle centre is shown and, at each accepted
F, logged. The model is verified (location, git-ignore rule, size, SHA-256) before anything else
and parsed from the verified bytes. ``person`` is never shown or logged. Without ``--model`` the
app behaves and logs exactly as in Phase 2.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Protocol

if __package__ in (None, ""):
    # Also allow `python src/target_selection.py` (not only `python -m src.target_selection`).
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import cv2
import numpy as np

from src.detection.model_file import ModelSpec, read_verified_model
from src.detection.opencv_dnn import load_warmed_up
from src.detection.registry import KNOWN_MODELS
from src.detection.result import DetectionResult, Detector, DetectorError
from src.detection.target import TargetChoice, choose_target, format_target
from src.detection.worker import BackgroundDetection, DetectionRunner
from src.selection.focus_key import FOCUS_KEYS, MAX_REFRACTORY_S, FocusKeyFilter, is_focus_key
from src.selection.reticle import Reticle
from src.session import schema
from src.session.event_log import NullSessionLog, SessionLog, SessionLogError, prepare_sessions_dir, utc_now
from src.session.metadata import collect_metadata, git_check_ignored
from src.ui.cli import (
    EXIT_CAMERA_ERROR,
    EXIT_GUI_ERROR,
    EXIT_INTERRUPTED,
    EXIT_OK,
    non_negative_int,
    positive_int,
    print_camera_error,
    print_gui_error,
)
from src.ui.overlay import draw_hud, draw_reticle, draw_target_label
from src.ui.window import GuiError, WindowCloseWatcher, close_windows, is_quit_key
from src.vision.camera import Camera, CameraConfig, CameraError
from src.vision.fps import FpsMeter

WINDOW_NAME = "FOCUSBCI - TARGET SELECTION"  # ASCII: UTF-8 in the macOS title bar is unverified
TITLE_TEXT = "FOCUSBCI — TARGET SELECTION"
CONTROLS_TEXT = "F: select   Q / ESC: quit"

EXIT_UNEXPECTED = 1  # Python traceback
EXIT_SESSION_LOG_ERROR = 5  # specific to this app; camera_test never returns it
EXIT_DETECTOR_ERROR = 6  # specific to this app: model check or load failed, or inference failed mid-session

FEEDBACK_S = 0.4
WAIT_KEY_DELAY_MS = 1
MAX_KEYS_PER_POLL = 8
DEFAULT_REFRACTORY_MS = 500
REPO_ROOT = Path(__file__).resolve().parents[1]

PRIVACY = {
    "frames_stored": False,
    "pixel_values_stored": False,
    "identifiers_stored": False,
    "non_focus_key_codes_stored": False,
}

_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,63}$")

LOGGING_ON_NOTICE = (
    "Logging ON -> data/sessions/ (inside the repository; checked to be git-ignored before anything is written).\n"
    "Written: UTC start and end time (to the second; the start time is also in the file name), timestamps "
    "relative to the start, frame indices, F-key events, reticle geometry, software/OS versions, git commit.\n"
    "Not written: images, pixels, device names, hostname, username, paths. Use --no-log to disable."
)
LOGGING_OFF_NOTICE = "Logging OFF: nothing is written."
DETECTOR_NOTICE = (
    "Object detector ON (Phase 3, exploratory): the model file is verified before anything else and runs "
    "locally on the CPU; frames stay in memory; 'person' is never shown or logged."
)
DETECTOR_LOGGING_NOTICE = (
    "Logged per completed inference: frame indices, times and the number of detections. At each accepted F: "
    "the object under the reticle centre and the detections overlapping the reticle box."
)
DETECTOR_NO_LOG_NOTICE = "Logging is OFF, so no detector data is written."
FOCUS_HINT = "Click the video window to give it keyboard focus; keys typed in Terminal go to the shell, not to FocusBCI."


class SelectionFrameSource(Protocol):
    def read(self) -> np.ndarray: ...


@dataclass
class SessionCounters:
    frames: int = 0
    focus_key_events: int = 0
    accepted_selections: int = 0
    rejected_focus_key_events: int = 0
    other_key_events: int = 0
    detection_results: int = 0  # completed inferences picked up (detector on only); written only when logging is on
    t_first_poll: float | None = None  # raw clock values
    t_last_poll: float | None = None
    last_fps: float | None = None  # smoothed, for display only; never logged


class SelectionFeedback:
    """Visible confirmation of an accepted F: the reticle stays highlighted for ``feedback_s``.

    Every accepted selection gets at least one highlighted frame, even after a camera stall, and a
    new acceptance only extends the highlight. One steady colour change, never a flashing pattern.
    """

    def __init__(self, feedback_s: float = FEEDBACK_S) -> None:
        self._feedback_s = feedback_s
        self._until: float | None = None
        self._pending = False

    def start(self, t_key: float) -> None:
        self._until = t_key + self._feedback_s
        self._pending = True

    def highlighted(self, t_now: float) -> bool:
        return self._pending or (self._until is not None and t_now < self._until)

    def mark_drawn(self) -> None:
        self._pending = False


def _status_text(counters: SessionCounters, logging_on: bool) -> str:
    return f"Selections: {counters.accepted_selections} | Log: {'on' if logging_on else 'off'}"


def _handle_focus_key(
    key: int,
    t_key: float,
    rank: int,
    t_prev_poll: float | None,
    frame_index: int,
    reticle: Reticle,
    log: SessionLog | NullSessionLog,
    key_filter: FocusKeyFilter,
    counters: SessionCounters,
    feedback: SelectionFeedback,
    clock: Callable[[], float],
    target_choice: TargetChoice | None = None,
) -> None:
    """Decide, log and (if accepted) commit one F event.

    Between ``t_key`` and ``t_commit`` only the filter decision, building the record, JSON
    serialization and one write happen, which is what ``system_latency_s`` measures. With the
    detector on, ``target_choice`` is the choice drawn on this frame; its fields are computed after
    ``t_commit`` and written in the same ``selection_commit`` record.
    """
    decision = key_filter.register(t_key)
    counters.focus_key_events += 1
    fields: dict = {
        "key_code": key,
        "t_key_s": log.rel(t_key),
        "t_prev_poll_s": None if t_prev_poll is None else log.rel(t_prev_poll),
        "poll_rank": rank,
        "frame_index": frame_index,
        "gap_since_prev_focus_key_s": decision.gap_s,
        "accepted": decision.accepted,
        "reject_reason": decision.reject_reason,
    }
    if decision.accepted:
        counters.accepted_selections += 1
        fields.update(
            selection_index=counters.accepted_selections,
            frame_size_px=list(reticle.frame_size_px),
            reticle_center_px=list(reticle.center_px),
            reticle_center_norm=list(reticle.center_norm),
            roi_box_px=list(reticle.roi_box_px),
        )
    else:
        counters.rejected_focus_key_events += 1
        fields.update(selection_index=None, frame_size_px=None, reticle_center_px=None, reticle_center_norm=None, roi_box_px=None)
    log.write("focus_key", **fields)
    if decision.accepted:
        t_commit = clock()
        target_fields = {} if target_choice is None else target_choice.selection_fields(t_key)
        log.write(
            "selection_commit",
            selection_index=counters.accepted_selections,
            t_commit_s=log.rel(t_commit),
            system_latency_s=t_commit - t_key,
            **target_fields,
        )
        feedback.start(t_key)


class TargetTracker:
    """Main-thread side of the detector (steps 2-5 of each iteration). Only the main thread uses it.

    It re-raises a worker failure, logs each newly completed result as a ``detection`` record,
    submits the current frame when the runner is idle (before anything is drawn on it) and applies
    the rule once per frame, so the drawn label and a logged selection share one choice.
    """

    def __init__(self, runner: DetectionRunner, spec: ModelSpec) -> None:
        self.runner = runner
        self.spec = spec
        self.result: DetectionResult | None = None

    def step(
        self,
        frame_index: int,
        frame: np.ndarray,
        t_read_end: float,
        reticle: Reticle,
        log: SessionLog | NullSessionLog,
        counters: SessionCounters,
    ) -> TargetChoice:
        self.runner.raise_if_failed()
        result = self.runner.take_new_result()
        if result is not None:
            log.write("detection", **result.as_record(rel=log.rel, shown_from_frame_index=frame_index))
            counters.detection_results += 1
            self.result = result
        self.runner.submit_if_idle(frame_index, frame, t_read_end)
        return choose_target(
            self.result,
            center_px=reticle.center_px,
            roi_box_px=reticle.roi_box_px,
            frame_size_px=reticle.frame_size_px,
            t_now=t_read_end,
            max_result_age_s=self.spec.max_result_age_s,
            score_threshold=self.spec.score_threshold,
            candidate_floor=self.spec.candidate_floor,
        )


def run_session(
    camera: SelectionFrameSource,
    log: SessionLog | NullSessionLog,
    key_filter: FocusKeyFilter,
    counters: SessionCounters,
    reticle: Reticle,
    *,
    clock: Callable[[], float],
    logging_on: bool,
    start_detection: Callable[[], DetectionRunner] | None = None,
    detector_spec: ModelSpec | None = None,
    show_target_label: bool = True,
) -> str:
    """Show live video with the reticle until Q/ESC or the window is closed; return the end reason.

    Camera, GUI, log and detector errors propagate to the caller. The window is always closed. With
    ``start_detection`` (detector on), the runner is created only after the window exists, inside
    the ``try`` whose ``finally`` closes it before the window, and its worker is started only once
    the runner is stored there.
    """
    if (start_detection is None) != (detector_spec is None):
        raise ValueError("start_detection and detector_spec must be given together")
    try:
        cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_AUTOSIZE)
    except cv2.error as exc:
        raise GuiError(f"Could not create the OpenCV window: {exc}") from exc

    meter = FpsMeter(clock=clock)
    feedback = SelectionFeedback()
    close_watcher = WindowCloseWatcher(WINDOW_NAME)
    t_prev_poll: float | None = None
    runner: DetectionRunner | None = None
    ended_normally = False  # True only on the Q / window-closed return paths
    try:
        tracker: TargetTracker | None = None
        if start_detection is not None:
            runner = start_detection()
            runner.start()  # only now: runner is stored, so the finally closes it
            tracker = TargetTracker(runner, detector_spec)
        while True:
            t_read_start = clock()
            frame = camera.read()
            t_read_end = clock()
            frame_index = counters.frames + 1  # counted only once its frame record is written
            counters.last_fps = meter.tick()

            height, width = frame.shape[:2]
            if (width, height) != reticle.frame_size_px:
                reticle = Reticle.from_frame_size(width, height, reticle.roi_fraction)
                log.write("reticle", frame_index=frame_index, **reticle.as_record())
            choice = None if tracker is None else tracker.step(frame_index, frame, t_read_end, reticle, log, counters)

            highlighted = feedback.highlighted(t_read_end)
            try:
                draw_reticle(frame, reticle, highlighted)
                status = _status_text(counters, logging_on)
                draw_hud(
                    frame,
                    title=TITLE_TEXT,
                    fps=counters.last_fps,
                    controls=CONTROLS_TEXT,
                    status=status,
                )
                if choice is not None and show_target_label:
                    draw_target_label(frame, reticle, format_target(choice), controls=CONTROLS_TEXT, status=status)
                t_gui_start = clock()
                cv2.imshow(WINDOW_NAME, frame)
                key = cv2.waitKeyEx(WAIT_KEY_DELAY_MS)
                t_poll = clock()
            except cv2.error as exc:
                raise GuiError(f"Could not update the OpenCV window: {exc}") from exc
            if highlighted:
                feedback.mark_drawn()
            if counters.t_first_poll is None:
                counters.t_first_poll = t_poll
            counters.t_last_poll = t_poll

            # Key pass: handle every key already queued (up to MAX_KEYS_PER_POLL), each as soon
            # as it is dequeued. Only F events are logged; other key codes are only counted.
            end_reason: str | None = None
            rank, t_key = 0, t_poll
            while key != -1:
                if is_focus_key(key):
                    _handle_focus_key(
                        key, t_key, rank, t_prev_poll, frame_index, reticle, log, key_filter, counters, feedback, clock, choice
                    )
                elif is_quit_key(key):
                    end_reason = "quit_key"
                    break
                else:
                    counters.other_key_events += 1
                rank += 1
                if rank >= MAX_KEYS_PER_POLL:
                    break
                try:
                    key = cv2.waitKeyEx(WAIT_KEY_DELAY_MS)
                except cv2.error as exc:
                    raise GuiError(f"Could not read the keyboard from the OpenCV window: {exc}") from exc
                t_key = counters.t_last_poll = clock()
            t_prev_poll = t_key  # clock after the last waitKeyEx call of this pass

            # The frame record comes after the key pass, so it never falls inside a latency interval.
            log.write(
                "frame",
                frame_index=frame_index,
                t_read_start_s=log.rel(t_read_start),
                t_read_end_s=log.rel(t_read_end),
                t_gui_start_s=log.rel(t_gui_start),
                t_poll_s=log.rel(t_poll),
                highlighted=highlighted,
                failed_read_attempts_total=getattr(camera, "failed_reads", None),
            )
            counters.frames = frame_index
            if end_reason is not None:
                if runner is not None:
                    runner.raise_if_failed()  # a failure stored after this iteration's step 2 (spec 6.1, 9)
                print("Quit requested by keyboard.")
                ended_normally = True
                return end_reason
            if close_watcher.closed():
                if runner is not None:
                    runner.raise_if_failed()
                print("Window closed.")
                ended_normally = True
                return "window_closed"
    finally:
        try:
            if runner is not None:
                try:
                    runner.close()
                except KeyboardInterrupt as exc:
                    if exc.__context__ is None:  # nothing else is propagating: a plain Ctrl+C
                        raise
                    print("\nInterrupted (Ctrl+C) while stopping the detection worker.")
                else:
                    if ended_normally:
                        runner.raise_if_failed()  # an inference that failed during the final stop
        finally:
            close_windows()


# -- entry point -------------------------------------------------------------------
def _refractory_ms(text: str) -> int:
    value = int(text)
    if not 0 <= value <= int(MAX_REFRACTORY_S * 1000):
        raise argparse.ArgumentTypeError(f"must be between 0 and {int(MAX_REFRACTORY_S * 1000)}")
    return value


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m src.target_selection",
        description=(
            "FocusBCI Phase 2: live video with a central reticle; F selects the target under it "
            "(an experimental proxy for a voluntary intention, not thought detection). Events are "
            "logged locally to data/sessions/; no images or video are stored. Optional Phase 3: "
            "--model adds a local object detector."
        ),
    )
    parser.add_argument("--camera-index", type=non_negative_int, default=0, help="camera device index (default: 0)")
    parser.add_argument("--width", type=positive_int, default=None, help="requested frame width; use with --height")
    parser.add_argument("--height", type=positive_int, default=None, help="requested frame height; use with --width")
    parser.add_argument(
        "--refractory-ms",
        type=_refractory_ms,
        default=DEFAULT_REFRACTORY_MS,
        metavar="MS",
        help=f"ignore an F event closer than MS to the previous F event (default: {DEFAULT_REFRACTORY_MS}; 0 accepts all)",
    )
    parser.add_argument(
        "--lighting",
        choices=schema.LIGHTING_LEVELS,
        default="unspecified",
        help="room lighting, recorded in the session file (default: unspecified)",
    )
    parser.add_argument("--no-log", action="store_true", help="write nothing (no session file)")
    parser.add_argument(
        "--model",
        metavar="PATH",
        default=None,
        help=(
            "turn on the local object detector (Phase 3; off by default) with a registered model file directly "
            "inside models/, e.g. models/object_detection_yolox_2022nov.onnx; its location, git-ignore rule, size "
            "and SHA-256 are checked at every start (git is asked even with --no-log)"
        ),
    )
    parser.add_argument(
        "--hide-target-label",
        action="store_true",
        help="with --model: run and log the detector but do not draw the object label",
    )
    args = parser.parse_args(argv)
    if (args.width is None) != (args.height is None):
        parser.error("--width and --height must be given together")
    if args.hide_target_label and args.model is None:
        parser.error("--hide-target-label requires --model")
    return args


def _error_class(exc: BaseException) -> str:
    name = type(exc).__name__
    return name if _IDENTIFIER.match(name) else "Other"


_RUNTIME_KEYS = ("runtime", "engine", "backend", "target", "num_threads")


@dataclass(frozen=True)
class LoadedDetector:
    """A verified, parsed and warmed-up detector, held by the main thread until the session window exists."""

    spec: ModelSpec
    detector: Detector
    display_path: str  # repository-relative
    load_and_warmup_s: float

    def session_fields(self, *, scheduling: str) -> dict:
        """``session_start.detector`` (no paths: the model file is named by its base name)."""
        info = getattr(self.detector, "runtime_info", None)
        runtime = info() if callable(info) else {}
        fields = {key: runtime.get(key) for key in _RUNTIME_KEYS}
        if not isinstance(fields["runtime"], str):
            fields["runtime"] = "unknown"
        return {
            **self.spec.session_fields(),
            **fields,
            "scheduling": scheduling,
            "warmup_duration_s": self.load_and_warmup_s,
            "definitions": schema.DETECTOR_DEFINITIONS,
            "privacy": schema.DETECTOR_PRIVACY,
        }


def _load_detector(
    arg: str,
    *,
    root: Path,
    models: Mapping[str, ModelSpec],
    git_runner: Callable[..., subprocess.CompletedProcess],
    detector_factory: Callable[[ModelSpec, bytes], Detector],
    clock: Callable[[], float],
) -> LoadedDetector:
    """Startup step 2 (main thread): verify the model file, then build the detector from exactly the verified bytes."""
    verified = read_verified_model(
        arg, repo_root=root, spec_by_name=models, check_ignored=lambda rel: git_check_ignored(root, rel, run=git_runner)
    )
    t_start = clock()
    detector = detector_factory(verified.spec, verified.data)
    return LoadedDetector(verified.spec, detector, verified.display_path, clock() - t_start)


def _start_fields(
    args: argparse.Namespace,
    metadata: dict,
    camera: Camera,
    reticle: Reticle,
    key_filter: FocusKeyFilter,
    detector_fields: dict | None = None,
) -> dict:
    requested = [args.width, args.height] if args.width is not None else None
    fields = {
        "app": "src.target_selection",
        "phase": 2 if detector_fields is None else 3,
        "session_kind": schema.SESSION_KIND,
        "analysis_role": schema.ANALYSIS_ROLE,
        "protocol": {"research_plan_version": schema.RESEARCH_PLAN_VERSION, "protocol_id": None, "protocol_version": None},
        "clock": metadata["clock"],
        "definitions": schema.DEFINITIONS,
        "config": {
            "camera_index": args.camera_index,
            "requested_resolution": requested,
            "refractory_s": key_filter.refractory_s,
            "refractory_rule": key_filter.RULE,
            "feedback_s": FEEDBACK_S,
            "wait_key_delay_ms": WAIT_KEY_DELAY_MS,
            "max_keys_per_poll": MAX_KEYS_PER_POLL,
            "roi_fraction": reticle.roi_fraction,
            "lighting": args.lighting,
            "logging": True,
        },
        "software": metadata["software"],
        "platform": metadata["platform"],
        "camera": {"backend": camera.backend_name, "delivered_resolution": list(reticle.frame_size_px)},
        "reticle": {**reticle.as_record(), "origin": "top_left_px", "mirrored": False},
        "focus_keys": sorted(FOCUS_KEYS),
        "privacy": PRIVACY,
    }
    if detector_fields is not None:
        fields["detector"] = detector_fields
    return fields


def _finish(
    camera: Camera,
    log: SessionLog | NullSessionLog | None,
    counters: SessionCounters,
    exit_code: int,
    reason: str | None,
    error_class: str | None,
    detector_on: bool = False,
    logging_on: bool = False,
) -> int:
    """Release the camera, then end and close the log. The first failure keeps its exit code."""
    failed_reads = getattr(camera, "failed_reads", None) if camera.is_open else None
    was_open = camera.is_open
    interrupted = False
    try:
        camera.release()
    except KeyboardInterrupt:  # a second Ctrl+C while the device shuts down: finish the log anyway
        interrupted = True
        print("\nInterrupted (Ctrl+C) while releasing the camera.")
    except Exception as exc:  # never let cleanup hide the primary outcome
        print(f"[camera warning] releasing the camera failed: {type(exc).__name__}", file=sys.stderr)
    else:
        if was_open:
            print("Camera released.")
    if interrupted and exit_code == EXIT_OK:
        exit_code = EXIT_INTERRUPTED

    log_error: SessionLogError | None = None
    if log is not None and reason is not None and not log.broken:
        rel = log.rel
        detector_fields = {"detection_results": counters.detection_results} if detector_on else {}
        try:
            log.end(
                reason=reason,
                error_class=error_class,
                exit_code=exit_code,
                frames=counters.frames,
                focus_key_events=counters.focus_key_events,
                accepted_selections=counters.accepted_selections,
                rejected_focus_key_events=counters.rejected_focus_key_events,
                other_key_events=counters.other_key_events,
                failed_read_attempts_total=failed_reads,
                t_first_poll_s=None if counters.t_first_poll is None else rel(counters.t_first_poll),
                t_last_poll_s=None if counters.t_last_poll is None else rel(counters.t_last_poll),
                **detector_fields,
            )
        except SessionLogError as exc:
            log_error = exc
    if log is not None:
        close_error = log.close()  # always close, even after a failed session_end
        log_error = log_error or close_error

    display_path = getattr(log, "display_path", None)
    if log_error is not None:
        if exit_code == EXIT_OK:
            print(f"\n[log error] {log_error}", file=sys.stderr)
            exit_code = EXIT_SESSION_LOG_ERROR
        else:
            print(f"[log error] secondary: the session file may be incomplete: {display_path}", file=sys.stderr)

    if counters.focus_key_events or counters.frames:
        print(
            f"Selections: {counters.accepted_selections} accepted of {counters.focus_key_events} F events "
            f"({counters.rejected_focus_key_events} rejected by the refractory rule)."
        )
    if detector_on and counters.frames:
        done = "picked up and logged." if logging_on else "picked up (logging off: nothing was written)."
        print(f"Detector: {counters.detection_results} completed inferences were {done}")
    if counters.last_fps is not None:
        print(f"Last measured display-loop rate (smoothed, display only): {counters.last_fps:.1f} FPS.")
    if display_path:
        print(f"Session file: {display_path}")
        print(f"Summary: .venv/bin/python -m src.session.summary {display_path}")
        print(f"To delete this session: rm {display_path}")
    return exit_code


def main(
    argv: list[str] | None = None,
    *,
    repo_root: Path | None = None,
    clock: Callable[[], float] = time.monotonic,
    wall_clock: Callable[[], datetime] = utc_now,
    git_runner: Callable[..., subprocess.CompletedProcess] = subprocess.run,
    new_id: Callable[[], str] | None = None,
    models: Mapping[str, ModelSpec] = KNOWN_MODELS,
    detector_factory: Callable[[ModelSpec, bytes], Detector] = load_warmed_up,
    runner_factory: Callable[[Detector, Callable[[], float]], DetectionRunner] = BackgroundDetection,
) -> int:
    """Startup order: arguments, model check and load (with --model), logging preflight, camera, session file, loop.

    ``models``, ``detector_factory`` and ``runner_factory`` are seams for tests, like ``git_runner``.
    """
    args = parse_args(argv)
    root = REPO_ROOT if repo_root is None else Path(repo_root)
    logging_on = not args.no_log
    print("FOCUSBCI — Target selection (Phase 2). Local only: no images or video are stored; nothing is transmitted.")
    print(LOGGING_ON_NOTICE if logging_on else LOGGING_OFF_NOTICE)
    if args.model is not None:
        print(DETECTOR_NOTICE)
        print(DETECTOR_LOGGING_NOTICE if logging_on else DETECTOR_NO_LOG_NOTICE)
    print(FOCUS_HINT, flush=True)

    loaded: LoadedDetector | None = None
    if args.model is not None:
        print("Checking and loading the detector model (before the camera opens)...", flush=True)
        try:
            loaded = _load_detector(
                args.model, root=root, models=models, git_runner=git_runner, detector_factory=detector_factory, clock=clock
            )
        except DetectorError as exc:
            print(f"\n[detector error] {exc}", file=sys.stderr)
            print("No camera was opened and no session file was written.", file=sys.stderr)
            return EXIT_DETECTOR_ERROR
        except KeyboardInterrupt:
            print("\nInterrupted (Ctrl+C).")
            return EXIT_INTERRUPTED
        print(
            f"Detector ready: {loaded.display_path} verified ({loaded.spec.size_bytes} bytes, SHA-256 "
            f"{loaded.spec.sha256[:12]}..., git-ignored), parsed and warmed up in {loaded.load_and_warmup_s:.2f} s.",
            flush=True,
        )

    sessions_dir: Path | None = None
    metadata: dict = {}
    if logging_on:
        try:
            sessions_dir = prepare_sessions_dir(root, check_ignored=lambda rel: git_check_ignored(root, rel, run=git_runner))
            metadata = collect_metadata(
                repo_root=root, run=git_runner, library_versions={"opencv": cv2.__version__, "numpy": np.__version__}
            )
        except SessionLogError as exc:
            print(f"\n[log error] {exc}", file=sys.stderr)
            return EXIT_SESSION_LOG_ERROR
        except KeyboardInterrupt:
            print("\nInterrupted (Ctrl+C).")
            return EXIT_INTERRUPTED

    key_filter = FocusKeyFilter(args.refractory_ms / 1000)
    detector_fields = None
    if loaded is not None:
        detector_fields = loaded.session_fields(scheduling=getattr(runner_factory, "SCHEDULING", "unknown"))
    camera = Camera(CameraConfig(index=args.camera_index, width=args.width, height=args.height))
    counters = SessionCounters()
    log: SessionLog | NullSessionLog | None = None
    exit_code, reason, error_class = EXIT_OK, None, None
    unexpected: BaseException | None = None
    print(f"Opening camera index {args.camera_index} via {camera.backend_name}...", flush=True)
    try:
        camera.open()
        width, height = camera.resolution or (0, 0)
        print(f"Camera opened: {width}x{height}.", flush=True)
        if args.width is not None and (width, height) != (args.width, args.height):
            print(f"Note: requested {args.width}x{args.height}; the device delivers {width}x{height}.")
        reticle = Reticle.from_frame_size(width, height)
        if logging_on and sessions_dir is not None:
            options = {"new_id": new_id} if new_id is not None else {}
            log = SessionLog.create(
                sessions_dir,
                start_fields=_start_fields(args, metadata, camera, reticle, key_filter, detector_fields),
                clock=clock,
                wall_clock=wall_clock,
                **options,
            )
            print(f"Logging to {log.display_path}", flush=True)
        else:
            log = NullSessionLog(clock)
        print("Showing live video. Click the window, press F to select the target under the reticle, Q or ESC to quit.", flush=True)
        reason = run_session(
            camera,
            log,
            key_filter,
            counters,
            reticle,
            clock=clock,
            logging_on=logging_on,
            start_detection=None if loaded is None else (lambda: runner_factory(loaded.detector, clock)),
            detector_spec=None if loaded is None else loaded.spec,
            show_target_label=not args.hide_target_label,
        )
    except CameraError as exc:
        print_camera_error(exc)
        exit_code, reason, error_class = EXIT_CAMERA_ERROR, "camera_error", _error_class(exc)
    except GuiError as exc:
        print_gui_error(exc)
        exit_code, reason, error_class = EXIT_GUI_ERROR, "gui_error", _error_class(exc)
    except SessionLogError as exc:
        print(f"\n[log error] {exc}", file=sys.stderr)
        if log is None and exc.display_path:  # the file was created but could not be prepared
            print(f"To delete the incomplete session file: rm {exc.display_path}", file=sys.stderr)
        exit_code, reason = EXIT_SESSION_LOG_ERROR, None
    except DetectorError as exc:
        print(f"\n[detector error] {exc}", file=sys.stderr)
        exit_code, reason, error_class = EXIT_DETECTOR_ERROR, "detector_error", _error_class(exc)
    except KeyboardInterrupt:
        print("\nInterrupted (Ctrl+C).")
        exit_code, reason = EXIT_INTERRUPTED, "interrupted"
    except Exception as exc:
        exit_code, reason, error_class = EXIT_UNEXPECTED, "unexpected_error", _error_class(exc)
        unexpected = exc
    exit_code = _finish(
        camera, log, counters, exit_code, reason, error_class, detector_on=loaded is not None, logging_on=logging_on
    )
    if unexpected is not None:
        raise unexpected
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
