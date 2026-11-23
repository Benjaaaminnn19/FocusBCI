# FocusBCI

Status (2026-11-22): experimental research platform at a very early stage. Phase 0 is done. Phase 1 (camera system) is done: its code is written, its automated tests pass, and on 2026-11-22 the user confirmed live video with a visible FPS indicator and a clean Q/ESC exit on the target Mac. Apart from the Phase 1 camera test, nothing described in this README (including everything under [Long-Term Vision](#long-term-vision) and every phase after Phase 1 in the [Research Roadmap](#research-roadmap)) exists yet.

## Project documents

| Document | Purpose |
| --- | --- |
| `README.md` | This overview: what exists, how to install and run it, and what is planned. |
| `CLAUDE.md` | Working rules for contributors and AI agents, including the definitions of the evidence labels and verification levels used in every document. |
| `RESEARCH_PLAN.md` | Research plan for the core track IDEA-000 (Voluntary Targeted Attention Interface). |
| `IDEAS_BACKLOG.md` | Catalogue of registered research ideas and the idea lifecycle every new idea must follow. |

## What is FocusBCI?

FocusBCI is an **experimental research platform** for artificial intelligence, computer vision, neural interfaces and human cognitive capabilities. It is not a product, not a medical device and not a finished system.

Its long-term question is how technology might interact with specific processes of the human brain to assist, and eventually improve, functions related to perception, attention, learning, memory and other capabilities that may come up during development. Whether any of this is possible is an open research question. The project does **not** assume that an idea is scientifically possible just because it is being investigated, and it never presents a hypothesis or a future phase as an existing capability.

FocusBCI is meant to be **open, modular, extensible and evolving**. There is no fixed number of functions and no definitive scientific architecture. The aim is to add new ideas over time without rebuilding the application, but each one goes through a documented lifecycle (see [Idea lifecycle](#idea-lifecycle)) before anything is integrated.

What exists today is small: the code for a local camera test intended to show live video with a measured frame rate (Phase 1). It passes hardware-free automated tests, and on 2026-11-22 the project owner ran it on the real camera and confirmed live video with a visible FPS indicator and a clean exit with Q or ESC. Everything else is planned, tentative or speculative, and is labelled as such.

### Evidence labels

The repository's documents classify claims about capabilities and evidence with these labels (defined in `CLAUDE.md`):

| Label | Meaning |
| --- | --- |
| IMPLEMENTED | Exists in this repository's code and has been tested here (the document states how it was tested). |
| DEMONSTRATED | Established by peer-reviewed external evidence, not by this project. |
| HYPOTHESIS | A testable, falsifiable claim not yet tested by this project. |
| SPECULATIVE | A long-term concept without a current evidence base or a clear technological path. |

### Verification levels

A phase is reported against four levels, which are never skipped or merged:

1. Code written.
2. Automated tests passed.
3. Device/hardware verified.
4. Observed and confirmed by the user.

## Research Motivation

The first research track, IDEA-000 **Voluntary Targeted Attention Interface**, starts from one scenario: a person looks at an object and voluntarily expresses the intention "I want to focus on this". In that scenario, a system would identify the visual target and activate assistance specific to it. No such system exists yet.

This scenario touches several established research areas, among them selective visual attention, visual search, eye tracking, object detection in computer vision, assistive technology, human-computer interaction and non-invasive brain-computer interfaces. Analysing the scientific background of these areas is step 2 of the idea lifecycle and belongs in `RESEARCH_PLAN.md`; any citation used there must be verified against the original source before being relied on.

The motivation is to find out, one step at a time and with measurable outcomes, whether parts of this scenario are feasible and useful, starting with components that can be built and tested without any neural signal. The initial research question, developed in `RESEARCH_PLAN.md`, is:

> "Can a non-invasive system combine visual target information with a voluntary focus command to activate target-specific attentional assistance?"

The scenario breaks down into separate hypotheses, summarized below; the authoritative formulations are the numbered hypotheses in `RESEARCH_PLAN.md`. All three are labelled **HYPOTHESIS**: none has been tested, no results exist, and thresholds and analyses are to be fixed in advance, as `RESEARCH_PLAN.md` describes, before any data is collected.

- **Target identification** (Phases 2 and 3, tentative; `RESEARCH_PLAN.md` H-T1 and H-T2). When the intended object is placed under a fixed central reticle and the F key is pressed, a local object detector identifies that object.
  - Measured: the proportion of F-key selections in which the detected object matches the instructed target, and the time from key press to identification.
  - Not supported if: the match rate does not reach the minimum set in advance.
- **Target-specific assistance** (Phases 4 and 5, tentative; `RESEARCH_PLAN.md` H-P1 to H-P4, tested two-sided because assistance could also hurt performance). In a defined visual task, at least one candidate assistance (highlighting, magnification, contrast enhancement or de-emphasis of distractors) improves performance compared with a no-assistance control condition.
  - Measured: response time and error rate in the task; optionally, self-reported workload.
  - Not supported if: no candidate shows an improvement under the analysis specified in advance. A pilot (Phase 5) can only check feasibility and estimate variability; it cannot establish such an effect on its own.
- **Non-invasive intention classification** (later exploratory track only; outside the current version of `RESEARCH_PLAN.md` and not addressed by the current code). A voluntary "focus on this" intention can be classified offline from non-invasive signals, for example EEG, better than chance.
  - Measured: offline classification accuracy on cue-labelled trials, compared with chance level estimated, for example, by permutation testing.
  - Not supported if: accuracy does not exceed chance under the test specified in advance.

The project starts fully non-invasive and with a **keyboard proxy**: in Phase 2 the F key is planned to stand in for a voluntary focus intention. This lets target selection, assistance and measurement be studied before any neural signal is involved. A key press is an explicit manual action. It is **not** detection of thoughts, and it must never be described as such.

## Long-Term Vision

The owner's conceptual future architecture for IDEA-000 is:

```text
Smart Lens / Eye Tracking
  -> Visual Target Identification
  -> Brain–Computer Interface
  -> Voluntary Intention Classification
  -> AI Processing
  -> Target-Specific Focus Assistance
```

As a whole, this chain is **SPECULATIVE**. None of its components exists in this repository. The first prototype is planned to replace each stage with a non-invasive, locally running stand-in; so far only the camera input has code:

| Conceptual stage | First non-invasive stand-in | Current state |
| --- | --- | --- |
| Visual input (not a stage of the chain; needed by every stand-in) | Mac camera, Python, OpenCV | Phase 1: done; live video confirmed by the user |
| Smart lens / eye tracking | Fixed central reticle (crosshair) | Phase 2, tentative; not implemented |
| Visual target identification | Local object detector compatible with Apple Silicon | Phase 3, tentative; not implemented; model not chosen |
| Brain–computer interface and voluntary intention classification | The F key as an experimental proxy | Phase 2, tentative; not implemented; not thought detection |
| AI processing | Local processing of camera frames (detection and assistance logic), no cloud | Phases 3 and 4, tentative; not implemented |
| Target-specific focus assistance | Candidate techniques such as highlighting, magnification, contrast enhancement or de-emphasis of distractors | Phase 4, tentative; not implemented; whether any of them helps is a HYPOTHESIS |
| Measurement | Local event logging and metrics | Phases 2 to 5, tentative; not implemented |

### Registered research ideas

The catalogue lives in `IDEAS_BACKLOG.md`. The ideas below are its first entries, not the limits of the project, and none of them is implemented.

| ID | Idea | Status | Notes |
| --- | --- | --- | --- |
| IDEA-000 | Voluntary Targeted Attention Interface | RESEARCHING | Has a research plan; Phase 1 groundwork has started. Nothing of the attention assistance exists yet. |
| IDEA-001 | Visual Perception & Neuroplasticity | PROPOSED | Whether specific perceptual training, sensory stimuli or assistive technologies produce measurable improvements in visual tasks. Any relevance to rehabilitation would be studied only where evidence and appropriate clinical supervision exist. It does not assume that myopia or astigmatism can be corrected, or that any form of blindness can be reversed, through brain training. No brain stimulation. |
| IDEA-002 | AI-Assisted Cognitive Augmentation | PROPOSED | Whether AI-assisted interfaces could in future support voluntary attention, encoding, consolidation and retrieval of information, or adaptive learning. The long-term ambition, including bidirectional communication between brain and technology, is SPECULATIVE. It does not assume automatic IQ gains, perfect memory, direct transfer of knowledge or 100 % concentration. Implantable interfaces belong only to specialized clinical research by qualified institutions, never to this repository. |

New ideas take the next free ID; IDs are never reused. Idea statuses are PROPOSED, RESEARCHING, EXPERIMENTAL, VALIDATED, REJECTED and INTEGRATED.

### Idea lifecycle

Every idea follows these eight steps:

1. Register the idea.
2. Analyse the scientific background.
3. Analyse technological feasibility.
4. Define testable hypotheses.
5. Design an experiment, when applicable.
6. Build an independent prototype (under `experiments/`).
7. Test and measure results.
8. Integrate into the system, only if justified.

### Boundaries

- This repository contains no brain stimulation and no invasive or clinical procedures, and it never will.
- Invasive neural interfaces are a subject only for specialized clinical research by qualified institutions. They are never a matter for personal experimentation and are never implemented here.
- Any study with human participants, including the Phase 5 pilot, requires informed consent and appropriate ethics review before any data is collected.
- Simulations or synthetic data are never presented as real experiments or real results.

## Current Proof of Concept

**Phase 1: Camera system.** A local camera test meant to show live video with a measured FPS and to exit cleanly with Q or ESC. Its code is written and its automated tests pass. On 2026-11-22 the user ran it on the development Mac and confirmed live video, a visible FPS indicator and the window closing with Q or ESC (verification level 4). The FPS value seen was not reported, so no reference frame rate is recorded.

**Covered by hardware-free automated tests** (IMPLEMENTED at verification level 2 only: standard-library `unittest` with a fake capture device, a fake clock and fake OpenCV GUI calls; no camera and no window are used):

- **Camera access** (`tests/test_camera.py`): configuration validation; selection of the AVFoundation backend on macOS; opening a camera by index (0 by default) and reporting the delivered resolution; applying a requested width and height; idempotent `open()` and `release()`; waiting for the first valid frame during warm-up, with a 5 s startup timeout by default; reporting "no camera found at index N" (with the list of available cameras) when device enumeration shows no camera at that index, and a permission/busy error otherwise; releasing the device when opening fails, times out or is interrupted; tolerating transient failed reads and raising a read error after 2 s without frames (time-based, so a backend that blocks on each failed read cannot freeze the window for long); converting OpenCV backend exceptions (while opening, configuring or reading) into camera errors; release by the context manager when an exception occurs.
- **FPS measurement** (`tests/test_fps.py`): FPS is measured, not assumed. Frames are counted over 0.5 s windows with a monotonic clock, the rate is frames / elapsed seconds, and successive windows are smoothed exponentially. The tests cover: no value before a full window has been measured, a constant rate, smoothing and rejection of invalid parameters.
- **Application** (`tests/test_camera_test_app.py`): the FPS label (`FPS: --` until a measurement exists); the overlay on frames of several sizes, including a legibility check on bright frames; command-line parsing and rejection of invalid values; the headless probe; the host-app hint used in permission messages, including the Claude Code case; the quit keys (Q, q, ESC, and non-Latin key codes that must *not* quit); the display loop with a fake window (quit keys, window closed, unsupported visibility property, window errors); and the program entry point's exit paths (success, probe, open failure with permission help, camera not found, camera lost, Ctrl+C, window error), checking that the camera is released exactly once on each.

**Not covered by any automated test** (to be checked by the user's live run): the real AVFoundation device, the real Cocoa window and its appearance, window focus, real key presses and real window-close behaviour.

Phase 1 records, saves and transmits nothing (see [Privacy](#privacy)).

Verification status:

| Level | Status |
| --- | --- |
| 1. Code written | Done |
| 2. Automated tests passed | Done (standard-library `unittest`, hardware-free) |
| 3. Device/hardware verified | Done on 2026-11-22, through the user's own run from their terminal. It cannot be done from Claude Code: when Python was launched from there, OpenCV reported that capture was not authorized and the device was not opened (see [Camera Permissions](#camera-permissions)). |
| 4. Observed and confirmed by the user | Done on 2026-11-22: live video, a visible FPS indicator and the window closing with Q or ESC. The FPS value was not reported and is not recorded. |

Phase 1 counts as complete only when the user confirms live video with a visible FPS value and a clean exit with Q or ESC.

## Architecture

```text
FocusBCI/
├── .gitignore
├── CLAUDE.md               # rules, evidence labels, verification levels
├── README.md
├── RESEARCH_PLAN.md        # research plan for IDEA-000
├── IDEAS_BACKLOG.md        # idea catalogue and lifecycle
├── requirements.txt        # pinned runtime dependencies
├── src/
│   ├── __init__.py
│   ├── camera_test.py      # Phase 1 application: live window / headless probe
│   └── vision/
│       ├── __init__.py     # public API of the vision subpackage
│       ├── camera.py       # Camera, CameraConfig, list_cameras, camera errors
│       └── fps.py          # FpsMeter
├── data/
│   └── sessions/           # private experimental data, git-ignored (.gitkeep only)
├── experiments/            # future independent prototypes and protocols
└── tests/
    ├── __init__.py
    ├── test_camera.py
    ├── test_fps.py
    └── test_camera_test_app.py
```

### Modules

- **`src/vision/camera.py`**: the reusable camera interface. `CameraConfig` holds and validates the settings (device index, requested width and height, backend, startup timeout, read timeout). `Camera` opens the device, waits for the first valid frame, returns BGR frames from `read()` and releases the device. `open()` and `release()` are idempotent, and `Camera` works as a context manager. `list_cameras()` lists the cameras a backend can see without opening them (OpenCV 5 device enumeration; it returns `None` when enumeration is unavailable). Errors are raised as `CameraError` (the base class, also raised by `read()` before `open()`), `CameraOpenError` (device not opened, for example because of permission or because it is busy, or no frame during startup), its subclass `CameraNotFoundError` (enumeration shows no camera at that index) and `CameraReadError` (an open device stopped delivering frames). The capture factory, device lister, clock and sleep function can be injected, which is what lets the tests run without hardware. This module contains no window or GUI code.
- **`src/vision/fps.py`**: `FpsMeter`, which measures the real rate at which its `tick()` is called (once per processed frame), based on `time.monotonic`. It has no dependency on OpenCV.
- **`src/vision/__init__.py`**: re-exports the public names of the vision subpackage.
- **`src/camera_test.py`**: the Phase 1 application. It handles command-line options, the live window and its overlay, the headless probe, keyboard and window-close handling, error messages and exit codes. It depends on `src/vision`; nothing in `src/vision` depends on it.

Phase 1 data flow:

```text
cv2.VideoCapture (AVFoundation)
   -> Camera.read()                       src/vision/camera.py  (BGR frame)
   -> FpsMeter.tick()                     src/vision/fps.py     (measured FPS or None)
   -> draw_overlay() / imshow / waitKeyEx src/camera_test.py    (window, Q/ESC/close)
```

### How future modules plug in

The structure is kept deliberately minimal. Only the separations Phase 1 needs exist today. Modules the project may need later include object detection, target selection, focus mode, eye tracking, visual assistance, machine learning, EEG processing, cognitive experiments, memory research, BCI integration and areas not yet imagined. None of them exists, and none is created before its phase or idea has been approved. The intended rules are:

- **New subpackages only when a phase needs them.** A future phase adds its own subpackage under `src/` (for example for target selection or object detection) at the point where that phase is authorised and actually requires it. There are no empty placeholder packages and no plugin framework.
- **Frames are the shared boundary.** Consumers get frames through `Camera.read()`, and the application loop depends only on a minimal `read() -> frame` interface (the `FrameSource` protocol in `src/camera_test.py`). The intent is that later modules process frames without changing capture code.
- **Prototypes start in `experiments/`.** New ideas are first built as independent prototypes under `experiments/` (lifecycle step 6), separate from `src/`. They move into `src/` only if step 8 justifies integration.
- **Hardware stays injectable.** New hardware-dependent code should follow the camera's pattern (injectable device factory and clock), so that it can be tested automatically without the device.
- **Data stays local.** Session data written by future phases goes under `data/sessions/`, which is git-ignored.

## Requirements

- **macOS on Apple Silicon.** Development used macOS 27.0.1 (build 26A434) on an Apple M4 (arm64, running natively, no Rosetta). Other platforms are untested. On non-macOS systems the code falls back to OpenCV's automatic backend selection, but this has not been verified.
- **Python 3.12.** Development used CPython 3.12.15 (arm64) in a project virtual environment `.venv/`. Do not use or modify the system `python3` that ships with Xcode (Python 3.9.6, end-of-life). No sudo or global installs are needed. Homebrew is not required. `uv` is optional.
- **A camera.** On the development machine, `system_profiler` detects one built-in MacBook Air camera.
- **Python packages** (pinned in `requirements.txt`):
  - `opencv-python==5.1.0.95`: camera capture (AVFoundation) and the GUI window (Cocoa). The full package is needed, not `opencv-python-headless`, because the live window uses `cv2.imshow`.
  - `numpy==2.5.5`: installed as a dependency of OpenCV and pinned for reproducibility.
- **No other dependencies.** The tests use the standard-library `unittest`; pytest is not required.

## Installation

All commands run from the repository root.

1. Create the virtual environment with Python 3.12, using either of these:

   ```bash
   python3.12 -m venv .venv
   ```

   ```bash
   uv venv --python 3.12 --seed .venv
   ```

2. Install the pinned dependencies into the virtual environment:

   ```bash
   .venv/bin/python -m pip install -r requirements.txt
   ```

3. Optional: check the interpreter version (it should report 3.12.x):

   ```bash
   .venv/bin/python --version
   ```

4. Run the automated tests. They are hardware-free, using a fake capture device and a fake clock, so they need no camera or camera permission:

   ```bash
   .venv/bin/python -m unittest discover -s tests -v
   ```

## How to Run

Run from the repository root, in **Terminal.app** or another terminal app that has camera access (see [Camera Permissions](#camera-permissions)).

**Live camera test.** Either form works:

```bash
.venv/bin/python -m src.camera_test
```

```bash
.venv/bin/python src/camera_test.py
```

The first form runs the file as a module of the `src` package. The second runs it as a script; the file then adds the repository root to the import path itself, so the `src.vision` imports still resolve.

**Headless check.** This reads 90 frames without opening any window, prints the measured capture rate and exits. It still needs camera permission:

```bash
.venv/bin/python -m src.camera_test --probe-frames 90
```

**Help:**

```bash
.venv/bin/python -m src.camera_test --help
```

Options:

| Option | Default | Meaning |
| --- | --- | --- |
| `--camera-index N` | `0` | Camera device index as enumerated by the backend (integer >= 0). |
| `--width W` | none | Requested frame width (positive integer). Must be given together with `--height`; the device may ignore it. |
| `--height H` | none | Requested frame height (positive integer). Must be given together with `--width`; the device may ignore it. |
| `--probe-frames N` | none | Headless check: read N frames (positive integer) without a window, report the measured FPS and exit. |

At start the program prints the camera index and backend it is opening. Once the camera has delivered a first frame, it prints the delivered resolution (and a note if it differs from a requested `--width`/`--height`). When the live window is quit normally, it prints the last measured display-loop rate, if one exists. If the camera was opened, it prints `Camera released.` on exit; if the camera never opened, it does not.

Exit codes:

| Code | Meaning |
| --- | --- |
| `0` | OK (quit normally, or probe finished). |
| `1` | Unexpected error (a Python traceback is shown; please report it). |
| `2` | Invalid command-line arguments (standard `argparse` behaviour). |
| `3` | Window/GUI error (the OpenCV window could not be created or updated). |
| `4` | Camera error (no camera at that index, device could not be opened, no frames, or frames stopped). |
| `130` | Interrupted with Ctrl+C. |

The exit paths of the program are covered by automated tests with a fake camera and a fake window. On the real device only quitting with Q or ESC has been observed (by the user, 2026-11-22); the exit codes themselves were not reported.

## Camera Permissions

On macOS, camera access is granted to the **app that launched Python**, such as Terminal, not to Python itself.

- **First run.** The first time you run the camera test from Terminal, macOS shows a camera-permission dialog. Click **Allow**, then run the command again.
- **Manual setting.** You can also enable the app in **System Settings > Privacy & Security > Camera**. If you change this setting while the app is open, quit it completely (Cmd+Q) and reopen it before trying again.
- **Launching from Claude Code.** On the development Mac, Python was launched from Claude Code, the AI agent's shell inside the Claude desktop app. macOS attributed the camera request to the Claude Code command-line bundle, which declares no camera usage description. OpenCV reported "not authorized to capture video (status 0)" and the device was not opened. **Run the live test from Terminal.app** (Applications > Utilities > Terminal) or from another terminal app that you grant camera access to. When the program detects that it was launched from Claude Code, its error message says so.
- **Never bypass privacy controls.** Do not try to work around macOS privacy controls. Grant access only through the system dialog or System Settings.

If the camera cannot be opened on macOS, the program prints the likely host app together with the steps above. Further troubleshooting, following the program's own error messages:

- **Camera in use.** If access is already granted, close other apps that may be using the camera and retry.
- **Wrong device.** If there is no camera at the requested index, the program says so and lists the available cameras with their indices (this listing captures no image and worked even without camera permission in testing). Pass one of them with `--camera-index`.
- **`tccutil reset Camera`.** OpenCV itself may print a hint to run this command. It resets camera permission for **all** apps on the Mac; prefer System Settings.
- **No frames.** If the device opens but delivers no frames within the startup timeout, check the permission, whether another app is using the camera, and whether the camera is still connected.
- **Window error.** If the window cannot be created or updated (exit code `3`), the live window needs a graphical macOS session: run the test from Terminal on the Mac itself.

## Controls

| Input | Effect |
| --- | --- |
| `Q` or `q` | Quit (the video window must have keyboard focus). |
| `ESC` | Quit (the video window must have keyboard focus). |
| Closing the video window | Quit. |
| `Ctrl+C` in the terminal | Interrupt; the camera is still released and the program exits with code `130`. |

Q and ESC are read by the OpenCV window, not by the terminal. Click the video window first so that it has keyboard focus. ESC works with any keyboard layout; on non-Latin layouts (for example Cyrillic) the physical Q key may produce another character and not quit. In every case the code releases the camera before the program exits. These controls are covered by tests with a fake window. On the real device the user confirmed on 2026-11-22 that the window closes with Q or ESC; closing the window with the mouse and Ctrl+C have not been reported.

## Current Limitations

- **Real-device check covers the basics only.** On 2026-11-22 the user confirmed live video, a visible FPS indicator and the window closing with Q or ESC. Not reported: the FPS value, the probe output, closing the window with the mouse, minimizing it, and Ctrl+C on the real device.
- **Tests use fakes only.** The automated tests replace the camera, clock and OpenCV window calls with fakes. They exercise the display loop and the program's exit paths, but not the real AVFoundation device, the real Cocoa window, window focus or real key presses.
- **No camera access from Claude Code.** Capture was not authorized when Python was launched from Claude Code; the live test must be run from Terminal or another terminal app with camera access.
- **Two different FPS measurements.** The on-screen FPS measures the whole display loop (read, overlay, show, key polling), not the camera's nominal frame rate. The probe measures the rate of frame reads without a window. Both depend on the device, its settings and system load, and no reference values are recorded in this repository.
- **FPS appears after a delay.** `FPS: --` is shown until the first 0.5 s measurement window is complete.
- **Requested resolution is not guaranteed.** The device may ignore `--width` and `--height`; the delivered resolution is printed when the camera opens.
- **One camera at a time, selected by index.** Available cameras are listed only when the requested index does not exist; there is no separate listing command.
- **Timeouts are not exposed as options.** The startup timeout (5 s) and the read timeout (2 s without frames) are defaults in `CameraConfig` and cannot be set from the command line.
- **Window-close detection depends on OpenCV.** Closing the window with the mouse is detected through OpenCV's window-visibility property, which is trusted only after the window has been seen visible. On macOS, minimizing the window may also be reported as "not visible" and end the session (not yet verified).
- **Window name in ASCII.** The overlay shows the title `FOCUSBCI — CAMERA TEST`, but the operating-system window name is `FOCUSBCI - CAMERA TEST`, because UTF-8 handling in the macOS title bar has not been verified.
- **Only macOS on Apple Silicon.** The automated tests have been run only on the development Mac (macOS, Apple Silicon). Other operating systems and architectures are untested.
- **Nothing beyond the camera test exists.** There is no reticle, F-key handling, event logging, object detection, focus assistance, eye tracking, EEG processing or BCI integration. No experiment has been run and no experimental data exists.
- **Local repository only.** Git runs locally on branch `main` with no remote and no continuous integration; nothing has been published.

## Research Roadmap

Each step is gated by validation of the previous one. Work does not move to the next phase automatically. **Everything after Phase 1 is tentative** and may change, be reordered or be dropped depending on results.

| Phase | Scope | Status |
| --- | --- | --- |
| Phase 0: Environment inspection & initialization | Inspect the development environment and initialize the repository and virtual environment. | DONE |
| Phase 1: Camera system | Live video, measured FPS, Q/ESC exit. | DONE (live video, visible FPS and Q/ESC exit confirmed by the user on 2026-11-22). |
| Phase 2: Target selection (tentative) | Fixed central reticle (crosshair), the F key as an experimental proxy for a voluntary focus intention, local event logging (session files under `data/sessions/`, never committed). | Not started |
| Phase 3: Visual object detection (tentative) | A local, Apple-Silicon-compatible detector to identify the object under the reticle. Model choice to be evaluated; weights are never committed. | Not started |
| Phase 4: Focus mode (tentative) | Candidate target-specific assistance (for example highlighting, magnification, contrast enhancement or de-emphasis of distractors around the selected target) plus metrics. Which assistance helps, if any, is an open question. | Not started |
| Phase 5: Pilot experiment (tentative) | A pilot experiment following `RESEARCH_PLAN.md`, still using the keyboard proxy. Requires informed consent and appropriate ethics review before any participant data is collected. | Not started |

Later exploratory tracks (tentative). Each enters through `IDEAS_BACKLOG.md` and the idea lifecycle, and none is planned for implementation yet:

- Eye tracking.
- Non-invasive EEG acquisition and offline classification of voluntary intention.
- BCI integration.
- Topics not yet imagined.

Any of these tracks that involves people (for example EEG recordings) is subject to the same requirement of informed consent and appropriate ethics review. Invasive neural interfaces are not part of this roadmap: they remain only a subject of specialized clinical research by qualified institutions, never personal experimentation, and are never implemented here (see [Boundaries](#boundaries)).

## Privacy

- Phase 1 records, saves and transmits nothing. It processes frames in memory, runs locally and uses no network or cloud service. Its code contains no file-writing, recording or network calls; this is a property of the code, not something a test checks.
- Experimental data is private by default. Everything under `data/` is git-ignored except the `.gitkeep` placeholders, and future session files under `data/sessions/` are never committed.
- Data from human participants may be collected only with their informed consent and after appropriate ethics review, and is kept local.
- `.gitignore` also excludes the virtual environment, caches, editor folders, `.env` and other local or sensitive configuration, keys, temporary files and logs, camera recordings and captures, video files, and downloaded or generated model weights.
