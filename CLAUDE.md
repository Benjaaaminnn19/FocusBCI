# CLAUDE.md - Permanent instructions for AI sessions in FocusBCI

Read this file in full before acting. These rules apply to every session. When a rule is unclear or a task needs a physical action or a decision, stop and ask the user.

## 1. Project summary and current status

FocusBCI is an experimental, local-first research platform for AI, computer vision, neural interfaces and human cognitive capacities. Its first track, IDEA-000 "Voluntary Targeted Attention Interface", explores a system in which a person looks at an object and voluntarily expresses the intention "I want to focus on this", and the system identifies the visual target and activates assistance specific to it. Whether such assistance helps is an open question. The first prototype is planned to be fully non-invasive: the Mac camera, Python and OpenCV, a fixed central reticle for target selection, the keyboard key F as an experimental proxy for voluntary intention, object detection in later phases, and local event and metric logging. The F key is NOT thought detection and must never be described as such. Only the Phase 1 camera code exists today; the reticle, the F key, logging, detection and any attention assistance are NOT implemented.

Status (2026-11-22):
- Phase 0 — Environment inspection & initialization: DONE.
- Phase 1 — Camera system: DONE. Levels 1 (code written) and 2 (automated tests passing) were reached by the agent. Levels 3 (camera device opened on this Mac) and 4 (live video observed and confirmed by the user) were reached on 2026-11-22, when the user ran `src/camera_test.py` from their own terminal on this Mac and confirmed live video, a visible FPS indicator and the window closing with Q or ESC. Not reported by the user, and therefore not recorded: the FPS value, the probe output, closing the window with the mouse, minimizing it, and Ctrl+C on the real device. No frame rate is recorded in this repository. The unit tests cover `Camera` (including device-not-found and lost-camera paths), `list_cameras`, `FpsMeter`, the overlay, CLI parsing, the probe loop, the host-app hint, and the live window loop (`run_viewer`) and `main()` exit paths, all with fakes (fake capture device, fake clock, fake OpenCV GUI calls). Real AVFoundation capture, the real Cocoa window, window focus and real key presses are not covered by tests and are checked only by the user's live run.

## 2. Roadmap (canonical names; everything after Phase 1 is TENTATIVE)

Each phase is gated by validation of the previous one. Do not start a phase without the user's confirmation.

- Phase 0 — Environment inspection & initialization: DONE.
- Phase 1 — Camera system (live video + measured FPS + Q/ESC exit): DONE (confirmed by the user on 2026-11-22).
- Phase 2 — Target selection: fixed central reticle (crosshair) + the F key as an experimental proxy for a voluntary focus intention + local event logging (session files under `data/sessions/`, never committed).
- Phase 3 — Visual object detection: a local, Apple-Silicon-compatible detector to identify the object under the reticle (model choice to be evaluated; weights never committed).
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

IDs: IDEA-000 Voluntary Targeted Attention Interface (RESEARCHING: a research plan exists and Phase 1 groundwork has started; the Phase 1 camera code is shared infrastructure, not a test of any IDEA-000 hypothesis, and no attention assistance exists); IDEA-001 Visual Perception & Neuroplasticity (PROPOSED); IDEA-002 AI-Assisted Cognitive Augmentation (PROPOSED). The catalogue is open: these are only its first entries. New ideas take the next free number; IDs are never reused, including for REJECTED ideas. Registering an idea is not permission to implement it, and IDEA-001 and IDEA-002 must not be implemented yet.

Idea-specific limits from the owner:
- IDEA-001: the goal is to investigate whether specific perceptual training, sensory stimuli or assistive technologies produce measurable improvements in visual tasks and, only where evidence and appropriate clinical supervision exist, to study possible relevance for rehabilitation. Do not assume that myopia, astigmatism or any form of blindness can be corrected by brain training. Do not implement brain stimulation.
- IDEA-002: do not assume automatic IQ gains, perfect memory, direct knowledge transfer or 100 % concentration. Implantable interfaces belong only to future specialized clinical research.

## 6. Repository map

```
CLAUDE.md, README.md, RESEARCH_PLAN.md, IDEAS_BACKLOG.md   # documentation
requirements.txt          # pinned runtime dependencies (opencv-python, numpy)
.gitignore                # excludes .venv, caches, secrets, data/ (except .gitkeep), recordings, model weights
src/__init__.py
src/camera_test.py        # Phase 1 app: live window or headless probe
src/vision/__init__.py    # exports Camera, CameraConfig, CameraDevice, errors, list_cameras, FpsMeter
src/vision/camera.py      # Camera, CameraConfig, list_cameras, CameraError/CameraOpenError/CameraNotFoundError/CameraReadError
src/vision/fps.py         # FpsMeter
tests/                    # test_camera.py, test_fps.py, test_camera_test_app.py (unittest)
data/sessions/            # private experimental data; git-ignored except .gitkeep
experiments/              # future independent prototypes and protocols
```

Respect the existing structure: do not rename, move, delete or restructure existing files and folders, and do not change public names (`Camera`, `CameraConfig`, the error classes, `FpsMeter`, CLI options, exit codes), without the user's approval.

Phase 1 behaviour to preserve unless a phase requires a change and the user approves it:
- `Camera`: AVFoundation backend on macOS (`CAP_ANY` elsewhere); `open()` waits for the first valid frame up to `startup_timeout_s` (default 5.0 s); `read()` retries failed reads for up to `read_timeout_s` (default 2.0 s, time-based so a blocking backend cannot freeze the window for long) and then raises `CameraReadError`; when a device cannot be opened, `list_cameras()` (OpenCV 5 device enumeration, no capture involved) separates `CameraNotFoundError` (no camera at that index) from a generic `CameraOpenError` (permission or device busy); `open()`/`release()` are idempotent; `release()` is safe after a failed `open()`; OpenCV backend errors are wrapped in camera errors; context manager; injectable `capture_factory`, `device_lister`, `clock` and `sleep`.
- `FpsMeter`: frames / elapsed seconds over 0.5 s windows on `time.monotonic`, exponential smoothing across windows, `None` until a full window has been measured. Never display an FPS value that was not measured.
- `src/camera_test.py`: overlay title "FOCUSBCI — CAMERA TEST" (OpenCV 5 renders the em dash) top-left, "FPS: --" then measured FPS top-right, "Q / ESC: quit" bottom-left, each label on a darkened box with a single font weight (in OpenCV 5, `putText` thickness selects font weight, so thick-outline tricks misalign). The OS window name stays ASCII ("FOCUSBCI - CAMERA TEST") because UTF-8 in the macOS title bar is unverified. Keys are read with `cv2.waitKeyEx` and compared without 8-bit masking; exits on Q, q, ESC or window close; Ctrl+C handled; camera released in a `finally` block ("Camera released." is printed only if it was opened). `--width` and `--height` must be given together. `--probe-frames N` reads N frames without any window and prints the measured capture FPS. Exit codes: 0 ok, 1 unexpected error (Python traceback), 2 invalid arguments (argparse), 3 window/GUI error, 4 camera error, 130 Ctrl+C. Nothing is recorded, saved or transmitted.

## 7. Environment and exact commands

Verified environment (2026-11-22): Apple M4 (arm64, native, no Rosetta), macOS 27.0.1 (build 26A434), one built-in MacBook Air camera detected by `system_profiler`. Project venv `.venv/` from CPython 3.12.15 arm64 (a uv-managed interpreter already on the machine), pip 25.0.1, Git 2.54.0, branch `main`, no remote. Dependencies in `requirements.txt`: `opencv-python==5.1.0.95` (AVFoundation video I/O, Cocoa GUI backend) and `numpy==2.5.5` (pinned transitive dependency). The system Python 3 (3.9.6, Xcode-provided, end-of-life) was not used or modified and must stay that way. Never use sudo. Homebrew is present but not used; uv is available. Always run Python through `.venv/bin/python`.

Run everything from the repository root:

```sh
python3.12 -m venv .venv                          # or: uv venv --python 3.12 --seed .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v  # hardware-free tests (plain `-m unittest` also works)
.venv/bin/python -m src.camera_test               # live window (also: .venv/bin/python src/camera_test.py)
.venv/bin/python -m src.camera_test --probe-frames 90   # headless: reads N frames, prints measured capture FPS
.venv/bin/python -m src.camera_test --help        # options: --camera-index, --width, --height, --probe-frames
```

### Camera access rule (macOS privacy)

When Python was launched from a Claude Code shell on this Mac, macOS attributed the camera request to the Claude Code command-line bundle, which declares no camera usage description; OpenCV reported "not authorized to capture video (status 0)" and the device was not opened. The live window and `--probe-frames` both open the device through `Camera.open()`, so the same restriction is expected for both (observed for `--probe-frames`). Device enumeration (`list_cameras()`) did work from that shell, because it captures nothing. Therefore:
- Do not run camera commands from the agent shell expecting success, and never treat that failure as a code bug or as device verification.
- Ask the user to run the command in Terminal.app (Applications > Utilities > Terminal) or another terminal app they grant camera access to, and to report the output and what they saw.
- First run from Terminal: macOS shows a camera-permission dialog; the user clicks Allow and runs the command again. If access is enabled manually in System Settings > Privacy & Security > Camera, the user quits Terminal (Cmd+Q) and reopens it before retrying.
- Never try to bypass, reset or script around macOS privacy controls, and never change system or security settings.

## 8. Python conventions

- Python 3.12. English names for classes, functions and variables. Type hints where useful; `from __future__ import annotations` as in existing modules. Short docstrings that state behaviour and limits.
- Small modules with one responsibility each. Reuse `Camera` and `FpsMeter`; never duplicate capture, timing or overlay logic.
- Hardware and clocks stay behind injectable dependencies (as the `VideoCaptureLike` and `FrameSource` protocols, the `CaptureFactory` callable type and the injectable `clock`/`sleep` do), and logic is kept apart from GUI calls (for example `format_fps`, `draw_overlay`), so tests remain hardware-free and need no display.
- Tests use the standard-library `unittest` with fakes (fake capture device, fake clock). Tests must never need a camera, a display, the network or real participant data. Add or update tests with every behaviour change and run the full suite before reporting. Do not add pytest. Do not hardcode or report a fixed test count in documents.
- Minimal dependencies. A new dependency requires a written justification, the user's approval, a native macOS arm64 build for Python 3.12, and an exact `==` pin in `requirements.txt`. Install only into `.venv`, never globally. Keep `opencv-python` (not the headless build), because the live window needs `cv2.imshow`.
- Inspect any existing file before modifying it. Avoid large blocks of code that the task does not need.

## 9. Modular architecture and where future work goes

- Current separation (Phase 1): `src/vision/` holds reusable capture and measurement components with no window code; `src/camera_test.py` is the application layer (CLI, window, overlay, exit codes); `tests/` exercises both without hardware. Application code depends on `src/vision/`, never the reverse.
- Possible future modules named by the owner: object detection, target selection, focus mode, eye tracking, visual assistance, machine learning, EEG processing, cognitive experiments, memory research, BCI integration, and areas not yet imagined. None exists. Each is added only when its phase or idea is approved, behind a small interface, without rebuilding existing modules.
- Conceptual long-term chain from the owner: Smart Lens / Eye Tracking -> Visual Target Identification -> Brain–Computer Interface -> Voluntary Intention Classification -> AI Processing -> Target-Specific Focus Assistance. As an integrated system it is SPECULATIVE and none of it is implemented; label each component separately. Phases 2-5 stand in for eye tracking with the fixed central reticle and for the BCI with the F key.
- Prototypes for ideas or experiments start under `experiments/` (for example one folder per idea ID), are independent, and are not imported by `src/`.
- New subpackages under `src/` (for example for target selection, detection or focus mode) are created only when an approved phase needs them, never as empty placeholders.
- Session and event logs (once Phase 2 is approved) go under `data/sessions/`, which is private and git-ignored.
- Model weights are downloaded only with the user's approval, from a trusted source, kept local and never committed (the `.gitignore` already excludes common weight formats anywhere, and root-level `/models/`, `/weights/`, `/checkpoints/`; artifact folder rules are anchored to the root so a source package such as `src/vision/models/` is never silently ignored).

## 10. Apple Silicon, free and local tools

- Prefer native arm64 code and wheels; no Rosetta or x86_64 workarounds. Use the AVFoundation capture backend on macOS.
- Prefer free, open-source tools that run locally and offline. No paid APIs, cloud inference, telemetry or accounts by default. Any network use needs the user's explicit approval for that specific purpose.
- Before adopting a detector or library in a later phase, evaluate it on this hardware and record the result with the correct label and verification level.

## 11. Security and privacy

- Do not record or save camera frames, images or video unless a phase explicitly requires it and the user approves. Phase 1 records, saves and transmits nothing.
- `data/` is private and git-ignored (only `.gitkeep` is tracked). Never commit participant data, session files, recordings, captures or video files, and never move them outside the repository's ignored folders. Any frame, capture or biosignal a future phase saves goes under `data/` (raw arrays such as `.npy`/`.npz` and EEG formats are also ignored everywhere, but `data/` is the rule). Session files must not contain names or other direct identifiers; use pseudonymous participant IDs.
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

- Work autonomously only on authorized tasks. Stop when a physical action (such as running the camera test from Terminal) or a user confirmation is needed.
- Keep documentation current with the code, and keep an understandable record of progress and limitations.
- At the end of every phase, present a report with exactly these sections: **Completed**, **Files Created**, **Environment**, **Tests**, **Limitations**, **Next Step**. In it, distinguish code written, code tested automatically, device opened correctly and video actually observed by the user.
- Do not advance to the next phase without the user's explicit confirmation.
