# CLAUDE.md - Permanent instructions for AI sessions in FocusBCI

Read this file in full before acting. These rules apply to every session. When a rule is unclear or a task needs a physical action or a decision, stop and ask the user.

## 1. Project summary and current status

FocusBCI is an experimental, local-first research platform for AI, computer vision, neural interfaces and human cognitive capacities. Its first track, IDEA-000 "Voluntary Targeted Attention Interface", explores a system in which a person looks at an object and voluntarily expresses the intention "I want to focus on this", and the system identifies the visual target and activates assistance specific to it. Whether such assistance helps is an open question. The first prototype is planned to be fully non-invasive: the Mac camera, Python and OpenCV, a fixed central reticle for target selection, the keyboard key F as an experimental proxy for voluntary intention, object detection in later phases, and local event and metric logging. The F key is NOT thought detection and must never be described as such. The Phase 1 camera code and the Phase 2 target-selection code (fixed central reticle, F key, local session logging) exist; Phase 2 is done: the user ran it live from Terminal.app and confirmed it on 2026-11-23. Object detection and any attention assistance are NOT implemented, and no hypothesis has been tested.

Status (2026-11-23):
- Phase 0 — Environment inspection & initialization: DONE.
- Phase 1 — Camera system: DONE. Levels 1 (code written) and 2 (automated tests passing) were reached by the agent. Levels 3 (camera device opened on this Mac) and 4 (live video observed and confirmed by the user) were reached on 2026-11-22, when the user ran `src/camera_test.py` from their own terminal on this Mac and confirmed live video, a visible FPS indicator and the window closing with Q or ESC. Not reported by the user, and therefore not recorded: the FPS value, the probe output, closing the window with the mouse, minimizing it, and Ctrl+C on the real device. No frame rate of the camera test is recorded in this repository. The unit tests cover `Camera` (including device-not-found and lost-camera paths), `list_cameras`, `FpsMeter`, the overlay, CLI parsing, the probe loop, the host-app hint, and the live window loop (`run_viewer`) and `main()` exit paths, all with fakes (fake capture device, fake clock, fake OpenCV GUI calls). Real AVFoundation capture, the real Cocoa window, window focus and real key presses are not covered by tests and are checked only by the user's live run.
- Phase 1 code after the Phase 2 refactor: with the owner's approval, `src/camera_test.py` now imports its shared helpers from `src/ui/` (and `Camera` gained the read-only, purely additive `failed_reads` property). Its Phase 1 tests are unchanged and pass, and a test checks that its overlay is pixel-identical to Phase 1 (SHA-256 hashes recorded from the pre-refactor code). On 2026-11-23 the user ran the refactored camera test live from Terminal.app and confirmed that it works (the check asked for live video, the FPS indicator and closing with Q or ESC), so it reached levels 3 and 4 again; no FPS value was reported. The 2026-11-22 confirmation remains the historical record for the pre-refactor code.
- Phase 2 — Target selection: DONE (confirmed by the user on 2026-11-23). `src/target_selection.py` - IMPLEMENTED at level 1 (code written), level 2 (hardware-free automated tests passing, also with `-W error -X dev` and with plain `-m unittest`), level 3 (the session logs of the user's two runs from Terminal.app on 2026-11-23 show that the app opened the real camera, delivered 1920x1080, ran display loops of about 30 frames/s, logged F events, applied the refractory filter, wrote commit records and ended cleanly with Q; the files are git-ignored) and level 4 (the user confirmed that the app works and that the "Selections" counter ended at 6 in session 2, matching the 6 logged selections). Not reported by the user, and therefore not recorded as observed: the amber highlight on each tap, how many counter increments the hold produced, that every label was visible (at least the bottom-right status label was, because the user read the counter from it), and the FPS value on screen. The 6 accepted and 29 rejected F events are consistent with 5 taps plus 1 for the hold and with macOS key auto-repeat during the hold, but this is not verified. Record and cross-check in section 13. Not covered by automated tests: the real camera, the real Cocoa window and its focus, real key presses, macOS key repeat, real disk errors; the 2026-11-23 runs exercised the real camera, the real window and real key presses live, in two exploratory developer self-test sessions, while macOS key repeat remains unverified and real disk errors untested.

## 2. Roadmap (canonical names; everything after Phase 2 is TENTATIVE)

Each phase is gated by validation of the previous one. Do not start a phase without the user's confirmation.

- Phase 0 — Environment inspection & initialization: DONE.
- Phase 1 — Camera system (live video + measured FPS + Q/ESC exit): DONE (confirmed by the user on 2026-11-22; the camera test was refactored in Phase 2 and re-confirmed live by the user on 2026-11-23).
- Phase 2 — Target selection: fixed central reticle (crosshair) + the F key as an experimental proxy for a voluntary focus intention + local event logging (session files under `data/sessions/`, never committed). DONE (confirmed by the user on 2026-11-23; levels 1 to 4 reached).
- Phase 3 — Visual object detection: a local, Apple-Silicon-compatible detector to identify the object under the reticle (model choice to be evaluated; weights never committed). Not started; needs the owner's separate authorization and an approved model download.
- Phase 4 — Focus mode: candidate target-specific assistance (for example highlighting, magnification, contrast enhancement or de-emphasis of distractors around the selected target) plus metrics. Which assistance helps, if any, is an open question.
- Phase 5 — Pilot experiment following `RESEARCH_PLAN.md`, still using the keyboard proxy.
- Later, exploratory tracks, each entering through `IDEAS_BACKLOG.md` and the idea lifecycle: eye tracking; non-invasive EEG acquisition and offline classification of voluntary intention; BCI integration; topics not yet imagined. Invasive neural interfaces are only a subject of specialized clinical research by qualified institutions, never personal experimentation and never implemented in this repository.

## 3. Project philosophy

- Long-term vision (a research direction, not a capability): investigate how technology might interact with specific processes of the human brain to assist and, eventually, improve functions such as perception, attention, learning and memory, and others that may emerge during development. Whether this is possible is itself the research question.
- FocusBCI must stay open, modular, extensible and evolutionary: new ideas are added as independent modules without rebuilding the application. There is no fixed number of functions and no definitive scientific architecture.
- Investigating an idea does not make it scientifically possible. Always distinguish demonstrated capabilities, hypotheses, speculative concepts and implemented functions (labels below).
- Avoid over-engineering: build only the interfaces and separations the current phase needs. Do not implement future modules or ideas on your own initiative.

## 4. Evidence labels and verification levels

Use these labels for claims about capabilities, evidence and results in documents, reports and, where relevant, code comments:

| Label | Meaning |
|---|---|
| IMPLEMENTED | Exists in this repository's code and has been tested here. Always state how it was tested and the verification level reached. |
| DEMONSTRATED | Established by peer-reviewed external evidence, not by this project. |
| HYPOTHESIS | A testable, falsifiable claim not yet tested by this project. |
| SPECULATIVE | A long-term concept without a current evidence base or a clear technological path. |

Example: "Camera capture - IMPLEMENTED (unit tests with a fake capture device and fake clock, level 2; live video confirmed by the user, level 4)."

A DEMONSTRATED label needs a peer-reviewed source that has been checked; without one, use HYPOTHESIS or SPECULATIVE. Evidence that something works elsewhere does not show that it works in FocusBCI.

Verification levels for a phase: (1) code written, (2) automated tests passed, (3) device/hardware verified, (4) observed and confirmed by the user. Never skip or merge levels. Always report the highest level actually reached. A phase is finished only after level 4. Passing unit tests never proves that a device works; a device opening never proves that the user saw correct output.

## 5. Ideas: lifecycle and statuses

The catalogue lives in `IDEAS_BACKLOG.md`; the core research question and pilot design live in `RESEARCH_PLAN.md`. Every new idea, including ideas proposed by an AI session, follows the owner's 8 steps:

1. Register the idea. 2. Analyse scientific background. 3. Analyse technological feasibility. 4. Define testable hypotheses. 5. Design an experiment, when applicable. 6. Independent prototype (under `experiments/`). 7. Tests and measurement of results. 8. Integration into the system, only if justified.

Step 4 hypotheses must be falsifiable: name the measurable variables (for example task accuracy or response time), the conditions compared, and the outcome that would count against the hypothesis, and fix them before any data is collected. Never assume that an effect exists or what size it has.

Statuses: PROPOSED, RESEARCHING, EXPERIMENTAL, VALIDATED, REJECTED, INTEGRATED. Guidance for using them (not part of the owner's canonical definitions):
- PROPOSED: registered (step 1) only.
- RESEARCHING: background, feasibility, hypotheses or experiment design in progress (steps 2-5).
- EXPERIMENTAL: an independent prototype or experiment is being built, run or measured (steps 6-7).
- VALIDATED: this project's measured results support the stated hypotheses under the tested conditions. It is not proof of general scientific validity.
- REJECTED: not supported or abandoned; possible at any step.
- INTEGRATED: merged into the system after step 8, with the user's approval.

Register an idea or change its status only with the user's agreement, and record the reason in `IDEAS_BACKLOG.md`.

IDs: IDEA-000 Voluntary Targeted Attention Interface (RESEARCHING: a research plan exists, and Phases 1 and 2 are done; the Phase 1 camera code and the Phase 2 target-selection code are infrastructure, not a test of any IDEA-000 hypothesis, and no attention assistance exists); IDEA-001 Visual Perception & Neuroplasticity (PROPOSED); IDEA-002 AI-Assisted Cognitive Augmentation (PROPOSED). The catalogue is open: these are only its first entries. New ideas take the next free number; IDs are never reused, including for REJECTED ideas. Registering an idea is not permission to implement it, and IDEA-001 and IDEA-002 must not be implemented yet.

Idea-specific limits from the owner:
- IDEA-001: the goal is to investigate whether specific perceptual training, sensory stimuli or assistive technologies produce measurable improvements in visual tasks and, only where evidence and appropriate clinical supervision exist, to study possible relevance for rehabilitation. Do not assume that myopia, astigmatism or any form of blindness can be corrected by brain training. Do not implement brain stimulation.
- IDEA-002: do not assume automatic IQ gains, perfect memory, direct knowledge transfer or 100 % concentration. Implantable interfaces belong only to future specialized clinical research.

## 6. Repository map

```
CLAUDE.md, README.md, RESEARCH_PLAN.md, IDEAS_BACKLOG.md   # documentation
requirements.txt          # pinned runtime dependencies (opencv-python, numpy)
.gitignore                # excludes .venv, caches, secrets, data/ (except .gitkeep), recordings, model weights
src/__init__.py
src/camera_test.py        # Phase 1 app: live window or headless probe; writes nothing
src/target_selection.py   # Phase 2 app: live window, central reticle, F key, session log (EXIT_SESSION_LOG_ERROR = 5)
src/vision/__init__.py    # exports Camera, CameraConfig, CameraDevice, errors, list_cameras, FpsMeter
src/vision/camera.py      # Camera (incl. read-only failed_reads), CameraConfig, list_cameras, CameraError/CameraOpenError/CameraNotFoundError/CameraReadError
src/vision/fps.py         # FpsMeter
src/ui/__init__.py        # shared UI helpers of both apps (extracted from the camera test in Phase 2)
src/ui/overlay.py         # format_fps, draw_label, draw_hud, reticle_rects, draw_reticle
src/ui/window.py          # GuiError, QUIT_KEYS, is_quit_key, window_visible, close_windows, WindowCloseWatcher
src/ui/cli.py             # shared exit codes 0/3/4/130, positive_int, non_negative_int, host_app_hint, permission_help, print_camera_error, print_gui_error
src/selection/__init__.py # exports Reticle, ROI_FRACTION, FOCUS_KEYS, is_focus_key, FocusKeyFilter, KeyDecision
src/selection/reticle.py  # Reticle, ROI_FRACTION
src/selection/focus_key.py  # FOCUS_KEYS, is_focus_key, FocusKeyFilter, KeyDecision, REFRACTORY_RULE
src/session/__init__.py   # exports SessionLog, NullSessionLog, SessionLogError
src/session/schema.py     # focusbci.session.v1 constants, REQUIRED_FIELDS, DEFINITIONS
src/session/event_log.py  # SessionLog, NullSessionLog, SessionLogError, prepare_sessions_dir
src/session/metadata.py   # collect_metadata, git_info, git_check_ignored
src/session/summary.py    # session file validator and descriptive summary CLI: read_session, describe, main
tests/                    # unittest: fakes.py (FakeClock, FakeGui, FakeCamera, FakeGitRunner, FaultyWriter), test_camera.py, test_fps.py,
                          # test_camera_test_app.py, test_ui.py, test_selection.py, test_event_log.py, test_session_metadata.py,
                          # test_session_summary.py, test_target_selection_app.py
data/sessions/            # private session files; git-ignored except .gitkeep
experiments/              # future independent prototypes and protocols
```

Respect the existing structure: do not rename, move, delete or restructure existing files and folders, and do not change public names (`Camera`, `CameraConfig`, the error classes, `FpsMeter`, the names in `__all__` of `src/camera_test.py` (including the objects it re-exports from `src/ui/`) and of the `src/vision`, `src/selection` and `src/session` packages, CLI options of both apps — for `src/target_selection.py`: `--camera-index`, `--width`, `--height`, `--refractory-ms`, `--lighting`, `--no-log` — and exit codes, including exit code 5 (session log error in `src/target_selection.py`; invalid or unreadable file in `src/session/summary.py`; `src/camera_test.py` never returns it)), without the user's approval. The session file schema `focusbci.session.v1` is also a public contract: adding optional fields or record types keeps v1 (readers ignore what they do not know); renaming or removing a field, or changing its meaning or unit, requires v2; adding any participant field requires v2 and the owner's approval.

Phase 1 behaviour to preserve unless a phase requires a change and the user approves it:
- `Camera`: AVFoundation backend on macOS (`CAP_ANY` elsewhere); `open()` waits for the first valid frame up to `startup_timeout_s` (default 5.0 s); `read()` retries failed reads for up to `read_timeout_s` (default 2.0 s, time-based so a blocking backend cannot freeze the window for long) and then raises `CameraReadError`; when a device cannot be opened, `list_cameras()` (OpenCV 5 device enumeration, no capture involved) separates `CameraNotFoundError` (no camera at that index) from a generic `CameraOpenError` (permission or device busy); `open()`/`release()` are idempotent; `release()` is safe after a failed `open()`; OpenCV backend errors are wrapped in camera errors; context manager; injectable `capture_factory`, `device_lister`, `clock` and `sleep`. The read-only `failed_reads` property (added in Phase 2) counts unsuccessful read calls inside `read()` since the last `open()`; it is neither a stall duration nor a count of dropped frames.
- `FpsMeter`: frames / elapsed seconds over 0.5 s windows on `time.monotonic`, exponential smoothing across windows, `None` until a full window has been measured. Never display an FPS value that was not measured.
- `src/camera_test.py`: overlay title "FOCUSBCI — CAMERA TEST" (OpenCV 5 renders the em dash) top-left, "FPS: --" then measured FPS top-right, "Q / ESC: quit" bottom-left, each label on a darkened box with a single font weight (in OpenCV 5, `putText` thickness selects font weight, so thick-outline tricks misalign). The OS window name stays ASCII ("FOCUSBCI - CAMERA TEST") because UTF-8 in the macOS title bar is unverified. Keys are read with `cv2.waitKeyEx` and compared without 8-bit masking; exits on Q, q, ESC or window close; Ctrl+C handled; camera released in a `finally` block ("Camera released." is printed only if it was opened). `--width` and `--height` must be given together. `--probe-frames N` reads N frames without any window and prints the measured capture FPS. Exit codes: 0 ok, 1 unexpected error (Python traceback), 2 invalid arguments (argparse), 3 window/GUI error, 4 camera error, 130 Ctrl+C; it never returns 5. Nothing is recorded, saved or transmitted (a test checks that it writes no file).
- Since Phase 2 the shared overlay, window and CLI helpers live in `src/ui/`; `src/camera_test.py` imports them and re-exports the same objects. `draw_hud` with `status=None` must stay pixel-identical to the Phase 1 overlay (a test checks SHA-256 hashes recorded from the pre-refactor code); overlay shapes are drawn as filled rectangles only (OpenCV 5 line widths are not linear in thickness). The one user-visible text change of the refactor: argparse's error for a non-integer value names `positive_int` / `non_negative_int` (formerly `_positive_int` / `_non_negative_int`); exit code 2 is unchanged.

Phase 2 behaviour to preserve unless a phase requires a change and the user approves it:
- `src/target_selection.py` (IMPLEMENTED: hardware-free automated tests, level 2; live runs by the user on 2026-11-23, levels 3 and 4, record in section 13): OS window name "FOCUSBCI - TARGET SELECTION" (ASCII), overlay title "FOCUSBCI — TARGET SELECTION" top-left, "FPS: --" then measured FPS top-right, controls "F: select   Q / ESC: quit" bottom-left, status "Selections: N | Log: on" (or "off") bottom-right, moved to the line above the controls when it would overlap them. Reticle: crosshair with a central gap plus L-shaped corner marks on a square region of interest (ROI) centred on `(w // 2, h // 2)`, side 20 % of the shorter frame side (`ROI_FRACTION = 0.2`, no CLI option), half-open box `[x0, y0, x1, y1)` in the delivered, unmirrored frame, origin top-left. Phase 2 knows nothing about what lies in the ROI (object identity comes with Phase 3).
- F or f is an experimental proxy for a voluntary focus intention: a deliberate key press, never thought detection. An accepted F turns the reticle amber with thicker corner marks for 0.4 s (one steady change, no flashing; a new acceptance only extends it; every acceptance gets at least one highlighted frame) and increments the counter. Refractory rule: an F event less than `refractory` after the previous F event of any kind (accepted or rejected) is rejected (`reject_reason = "refractory"`); default 500 ms, an engineering default for exploratory runs that must be frozen in a protocol before any confirmatory H-T4 run; `--refractory-ms` 0..5000 (0 accepts every event). Open question (session 2 of 2026-11-23, one exploratory session, not a finding about any hypothesis): the largest gap of a rejected F event to the previous F event was 482.2 ms, 17.8 ms below the 500 ms refractory period, and a gap just above 500 ms would have counted as an extra selection; if that gap is macOS's delay before key repeat starts (likely, not verified), a longer "Delay until repeat" setting would make a held F count as more than one selection (a read-only check found no custom key-repeat value set on this Mac; the macOS default values were not verified). The 500 ms default is not changed on the basis of one session; the question is left to the protocol phase (Phase 5) or a later change the owner approves. Every raw F event is logged so data can be re-scored offline. After each frame's `cv2.waitKeyEx(1)`, up to 8 queued keys are handled (drained with further `waitKeyEx(1)` calls), each timestamped when dequeued; Q/q/ESC end the session; other key codes are only counted, never stored. OpenCV reports no key-up event, no repeat flag and no event timestamp, so a held key cannot be told apart from rapid taps and the physical press time is unknown; keys arrive only while the video window has keyboard focus.
- Logging is on by default; `--no-log` writes nothing (no folder, no git call, no file). One file per session, format `focusbci.session.v1` (ASCII JSON Lines; record types `session_start`, `frame`, `focus_key`, `selection_commit`, `reticle`, `session_end`; every record has `seq`, `type`, `t_s`). All `*_s` times are seconds since t0, the monotonic clock reading at file creation (t0 is not stored); the UTC wall clock is stored only at start and end, to the second. The operational definitions are stored in each file and must not change meaning within v1: a committed selection means the `os.write` call carrying the complete accepted `focus_key` line has returned (survives an app crash, not a power loss; one `F_FULLFSYNC`, fallback `fsync`, at close, never inside the loop); `system_latency_s = t_commit_s - t_key_s` is software latency only (it excludes OS input handling, queue wait, display and capture latency); `t_poll_s` is not a display time; a key's `frame_index` is the last frame passed to `imshow` before the `waitKeyEx` call that returned it (the perceived frame is unknown); `failed_read_attempts` are not dropped frames.
- Exit codes: 0 normal end (Q/q/ESC or window closed), 1 unexpected error (traceback; `session_end` with reason `unexpected_error` written first when possible), 2 invalid arguments, 3 window/GUI error, 4 camera error, 5 session log error (preflight refused, or the file could not be created, written, synced or closed, when that is the first failure), 130 Ctrl+C. The first failure decides the exit code; a later log failure only prints a secondary message. `session_end.exit_code` is decided before the final sync/close; if that sync/close then fails after a normal end, the process exits 5 (reported on stderr only).
- `src/session/summary.py` validates a session file and prints a "DESCRIPTIVE ONLY" summary (status complete / incomplete / invalid, issues, counts, n / min / median / max of timing quantities). It computes no percentiles, thresholds or hypothesis tests, prints no wall-clock fields or folders, and echoes text values from the file only when they are known values. Exit codes: 0 parsed (complete or incomplete), 5 invalid or unreadable, 2 invalid arguments.

## 7. Environment and exact commands

Verified environment (2026-11-22): Apple M4 (arm64, native, no Rosetta), macOS 27.0.1 (build 26A434), one built-in MacBook Air camera detected by `system_profiler`. Project venv `.venv/` from CPython 3.12.15 arm64 (a uv-managed interpreter already on the machine), pip 25.0.1, Git 2.54.0, branch `main`, no remote. Dependencies in `requirements.txt`: `opencv-python==5.1.0.95` (AVFoundation video I/O, Cocoa GUI backend) and `numpy==2.5.5` (pinned transitive dependency). The system Python 3 (3.9.6, Xcode-provided, end-of-life) was not used or modified and must stay that way. Never use sudo. Homebrew is present but not used; uv is available. Always run Python through `.venv/bin/python`.

Run everything from the repository root:

```sh
python3.12 -m venv .venv                          # or: uv venv --python 3.12 --seed .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v  # hardware-free tests (plain `-m unittest` also works)
.venv/bin/python -W error -X dev -m unittest discover -s tests   # same tests, warnings as errors
.venv/bin/python -m src.camera_test               # live window (also: .venv/bin/python src/camera_test.py)
.venv/bin/python -m src.camera_test --probe-frames 90   # headless: reads N frames, prints measured capture FPS
.venv/bin/python -m src.camera_test --help        # options: --camera-index, --width, --height, --probe-frames
.venv/bin/python -m src.target_selection          # Phase 2 live window; logs to data/sessions/ (also: .venv/bin/python src/target_selection.py)
.venv/bin/python -m src.target_selection --no-log # practice run: writes nothing
.venv/bin/python -m src.target_selection --help   # options: --camera-index, --width, --height, --refractory-ms, --lighting {dim,typical,bright,unspecified}, --no-log
.venv/bin/python -m src.session.summary data/sessions/<file>.jsonl   # validate one session file, print descriptive aggregates only
```

At exit, `src.target_selection` prints the repository-relative path of the session file, the summary command and the `rm data/sessions/<file>` command that deletes it.

### Camera access rule (macOS privacy)

When Python was launched from a Claude Code shell on this Mac, macOS attributed the camera request to the Claude Code command-line bundle, which declares no camera usage description; OpenCV reported "not authorized to capture video (status 0)" and the device was not opened. The live window, `--probe-frames` and `src.target_selection` all open the device through `Camera.open()`, so the same restriction is expected for all of them (observed for `--probe-frames`; observed on 2026-11-23 for `src.target_selection`, which passed its logging preflight with the real git, then failed to open the camera with exit 4 and created no session file; that run is NOT device verification). Device enumeration (`list_cameras()`) did work from that shell, because it captures nothing. Therefore:
- Do not run camera commands from the agent shell expecting success, and never treat that failure as a code bug or as device verification.
- Ask the user to run the command in Terminal.app (Applications > Utilities > Terminal) or another terminal app they grant camera access to, and to report the output and what they saw.
- First run from Terminal: macOS shows a camera-permission dialog; the user clicks Allow and runs the command again. If access is enabled manually in System Settings > Privacy & Security > Camera, the user quits Terminal (Cmd+Q) and reopens it before retrying.
- Never try to bypass, reset or script around macOS privacy controls, and never change system or security settings.

## 8. Python conventions

- Python 3.12. English names for classes, functions and variables. Type hints where useful; `from __future__ import annotations` as in existing modules. Short docstrings that state behaviour and limits.
- Small modules with one responsibility each. Reuse `Camera`, `FpsMeter`, the helpers in `src/ui/`, `Reticle`, `FocusKeyFilter` and `SessionLog`; never duplicate capture, timing, overlay, key-handling or logging logic. No module may be named `logging` or `select` (they would shadow the standard library).
- Hardware, clocks and git stay behind injectable dependencies (as the `VideoCaptureLike` and `FrameSource` protocols, the `CaptureFactory` callable type, the injectable `clock`/`sleep` and the git runner of `src/session/metadata.py` do), and logic is kept apart from GUI calls (for example `format_fps`, `draw_overlay`, `Reticle`, `FocusKeyFilter`), so tests remain hardware-free and need no display.
- Tests use the standard-library `unittest` with fakes (shared ones in `tests/fakes.py`: fake clock, GUI, camera, git runner and a faulty writer). Tests must never need a camera, a display, the network or real participant data. Every session file a test writes is synthetic and goes to a temporary folder; a guard checks that the real `data/sessions/` is untouched. Add or update tests with every behaviour change and run the full suite before reporting. Do not add pytest. Do not hardcode or report a fixed test count in documents.
- Minimal dependencies. A new dependency requires a written justification, the user's approval, a native macOS arm64 build for Python 3.12, and an exact `==` pin in `requirements.txt`. Install only into `.venv`, never globally. Keep `opencv-python` (not the headless build), because the live window needs `cv2.imshow`.
- Inspect any existing file before modifying it. Avoid large blocks of code that the task does not need.

## 9. Modular architecture and where future work goes

- Current separation (Phase 2): `src/vision/` holds reusable capture and measurement components with no window code; `src/ui/` holds the overlay, window and CLI helpers shared by the apps and depends only on cv2, numpy, `src/selection` and `src/vision` (camera errors), never on `src/session` or an app; `src/selection/` (reticle geometry, F-key filter) and `src/session/` (schema, writer, metadata, validator and summary) use the standard library only; `src/camera_test.py` and `src/target_selection.py` are the application layer (CLI, loop, feedback, exit codes) and depend on `src/ui`, `src/selection`, `src/session` and `src/vision`, never the reverse; `tests/` exercises all of them without hardware.
- Possible future modules named by the owner: object detection, target selection, focus mode, eye tracking, visual assistance, machine learning, EEG processing, cognitive experiments, memory research, BCI integration, and areas not yet imagined. Only target selection exists (Phase 2, done, level 4); none of the others exists. Each is added only when its phase or idea is approved, behind a small interface, without rebuilding existing modules.
- Conceptual long-term chain from the owner: Smart Lens / Eye Tracking -> Visual Target Identification -> Brain–Computer Interface -> Voluntary Intention Classification -> AI Processing -> Target-Specific Focus Assistance. As an integrated system it is SPECULATIVE and none of it is implemented; label each component separately. Phases 2-5 stand in for eye tracking with the fixed central reticle and for the BCI with the F key.
- Prototypes for ideas or experiments start under `experiments/` (for example one folder per idea ID), are independent, and are not imported by `src/`.
- New subpackages under `src/` (for example for detection or focus mode) are created only when an approved phase needs them, as Phase 2 did with `src/ui/`, `src/selection/` and `src/session/`, never as empty placeholders.
- Session and event logs go only under `data/sessions/`, which is private and git-ignored, and are written only through `src/session/` (rules in section 11).
- Model weights are downloaded only with the user's approval, from a trusted source, kept local and never committed (the `.gitignore` already excludes common weight formats anywhere, and root-level `/models/`, `/weights/`, `/checkpoints/`; artifact folder rules are anchored to the root so a source package such as `src/vision/models/` is never silently ignored).

## 10. Apple Silicon, free and local tools

- Prefer native arm64 code and wheels; no Rosetta or x86_64 workarounds. Use the AVFoundation capture backend on macOS.
- Prefer free, open-source tools that run locally and offline. No paid APIs, cloud inference, telemetry or accounts by default. Any network use needs the user's explicit approval for that specific purpose.
- Before adopting a detector or library in a later phase, evaluate it on this hardware and record the result with the correct label and verification level.

## 11. Security and privacy

- Do not record or save camera frames, images or video unless a phase explicitly requires it and the user approves. `src/camera_test.py` records, saves and transmits nothing. `src/target_selection.py` transmits nothing and writes only the session file described below; a test checks that no source file references image or video writing APIs.
- `data/` is private and git-ignored (only `.gitkeep` is tracked). Never commit participant data, session files, recordings, captures or video files, and never move them outside the repository's ignored folders. Any frame, capture or biosignal a future phase saves goes under `data/` (raw arrays such as `.npy`/`.npz` and EEG formats are also ignored everywhere, but `data/` is the rule). Session files must not contain names or other direct identifiers; use pseudonymous participant IDs. Phase 2 session files have no participant field at all.
- What `src/target_selection.py` writes (logging on, the default): one file per session, `data/sessions/session_<YYYYMMDDTHHMMSSZ>_<6 hex>.jsonl` (UTC start time to the second), created exclusively (never overwritten) with mode 0600; `data/sessions/` is created with mode 0700 only if missing (an existing folder keeps its permissions). Its content is timing records, frame indices, F events, reticle geometry and an allowlist of metadata (among it: random session id, session kind `developer_self_test`, analysis role `exploratory`, configuration including the enumerated `--lighting` value, git commit hash plus two booleans for tracked changes and untracked files, Python/OpenCV/NumPy versions, OS version and machine type, camera backend and delivered resolution). Never written to a session file: images, pixel values, video, device names, hostname, username, absolute paths, environment variables, exception text (stderr only; `error_class` is a class name), key codes other than F/f, participant data, free text. Keep this allowlist; extend it only with the user's approval and the schema rule in section 6. `--no-log` writes nothing.
- Preflight (logging on, before the camera opens): the app refuses with exit 5 if `data/` or `data/sessions/` is a symbolic link or not a folder, resolves outside the repository, is not writable, or, inside a git work tree, if git cannot confirm that session files are git-ignored (fail-closed: an unknown answer also refuses). Git runs locally and read-only (`--no-optional-locks`). Never weaken or bypass the preflight.
- Agent access to session files (owner decision, 2026-11-23): AI agents may run `.venv/bin/python -m src.session.summary` on real session files and read only its aggregate output. Agents never read, cat, grep or otherwise open raw files in `data/sessions/`, because whatever an agent reads is sent to the model provider's servers. Files of future participants are never read by agents.
- Retention: developer self-test session files stay local until the owner decides after the Phase 2 report (the decision on the two files of 2026-11-23 is pending); they are deleted with `rm data/sessions/<file>`. `git clean -x` and `git clean -X` would delete session files; never run them without the user's explicit approval. The owner states that the repository folder is not synced to iCloud or another cloud service (not checked by an agent).
- No network or cloud by default. No secrets, keys, tokens or `.env` files in the repository.
- Git: commit only when the user asks, and keep commits local. Never add a remote, push, open pull requests or publish anything without the user's explicit request.
- Documents use repository-relative paths only. Never write absolute paths, usernames, real names or e-mail addresses into any file.

## 12. Safety and scientific integrity

- No brain stimulation of any kind, no invasive or clinical procedures, no medical claims. Invasive neural interfaces are only a subject of specialized clinical research by qualified institutions; never personal experimentation and never implemented here.
- Experiments with human participants, including pilots, require informed consent and appropriate ethics review before any data is collected, and must collect only the minimum necessary data.
- Never invent experimental results, measurements, FPS values, accuracy figures, participant data or test counts. Report only what was actually run and observed, and say who observed it.
- Never claim a verification level that was not reached. Never present a hypothesis, a future phase or a speculative concept as an existing or demonstrated capability.
- Never describe any FocusBCI component as reading thoughts or minds. Classifying voluntary intention from non-invasive EEG is, for this project, a HYPOTHESIS until tested here.
- Never build fictitious systems or simulations presented as real experiments. Simulated or synthetic data must be labelled as such everywhere it appears.
- Cite specific literature only when highly confident it exists (authors, year, venue); never fabricate DOIs, URLs or page numbers; prefer naming research areas. Every references section must state that citations must be verified against the original sources before being relied on.

## 13. Working method and phase-end report

- Work autonomously only on authorized tasks. Stop when a physical action (such as running the camera test or target selection from Terminal) or a user confirmation is needed.
- Keep documentation current with the code, and keep an understandable record of progress and limitations.
- At the end of every phase, present a report with exactly these sections: **Completed**, **Files Created**, **Environment**, **Tests**, **Limitations**, **Next Step**. In it, distinguish code written, code tested automatically, device opened correctly and video actually observed by the user.
- Do not advance to the next phase without the user's explicit confirmation.
- Phase 2 completion record (DONE, confirmed by the user on 2026-11-23; single-session exploratory developer self-tests, run and observed by the user on 2026-11-23, not participant data and not under a protocol): (1) regression check after the refactor: the user ran `.venv/bin/python -m src.camera_test` in Terminal.app and confirmed that it works (the check asked for live video, the FPS indicator and Q/ESC exit; no FPS value was reported); (2) the user ran `.venv/bin/python -m src.target_selection --lighting typical` in Terminal.app twice with logging on: session 1 (about 10 s, no F presses, so no F feedback could be observed in it) and session 2 (about 34 s, full routine: click the video window, about 10 s without presses, 5 slow taps of F at least 1 s apart, hold F about 2 s, wait about 2 s, Q); the user confirmed that the "Selections" counter ended at 6; whether an unlogged `--no-log` practice run was also made is unknown; (3) with the owner's approval the agent ran the summary tool on both files (aggregate output only; nobody read the raw files) and cross-checked: status complete with no issues, reason `quit_key` and exit code 0 in both; delivered 1920x1080; mean display-loop rates computed from frame timestamps 29.82 and 29.93 frames/s (not the FPS shown on screen); in session 2, 35 raw F events, 6 accepted = the user's counter, 29 rejected = 35 - 6; first F event 18.4 s after the first poll instead of about 10 s (the user waited longer than asked: a deviation, not an error); (4) not reported by the user, so not recorded as observed: the amber highlight on each tap, how many counter increments the hold produced, that every label was visible (at least the bottom-right status label was), the FPS value on screen, the printed file name; that the 6 accepted events are the 5 taps plus 1 for the hold and the 29 rejected events macOS key auto-repeat is consistent with the aggregates but not verified (the summary does not say which event came from which action); (5) code identity: the files record commit 7611b90 with tracked changes and untracked files present, so that commit does not fully identify the code that ran; commit `746ed13` does (checked by file modification times, not by a hash); both sessions recorded research plan version 0.1.2, correct when they ran (future sessions record 0.1.3); (6) the owner's retention decision on the two files is pending (section 11). Nothing here tests H-T2, H-T3, H-T4 or any other hypothesis, and no thresholds exist.
- Report every value from a session file as "single-session exploratory developer self-test, run and observed by the user on <date>"; if tracked changes were present, say that the commit stored in the file does not fully identify the code that ran. Summary output is descriptive only and never a test of a hypothesis.
- Phase 3 (object detection) is TENTATIVE and not started: it needs the owner's separate authorization and an approved model download.
