# FocusBCI

Status (2026-11-23): experimental research platform at a very early stage. Phase 0 is done. Phase 1 (camera system) is done: its code is written, its automated tests pass, and on 2026-11-22 the user confirmed live video with a visible FPS indicator and a clean Q/ESC exit on the target Mac; the camera test was refactored for Phase 2, and the user re-confirmed the refactored version live on 2026-11-23. Phase 2 (target selection: fixed central reticle, the F key as an experimental proxy, local session logging) is **done** (confirmed by the user on 2026-11-23): its code is written, its hardware-free automated tests pass, its session log shows that it opened the real camera on the development Mac, and the user confirmed that it works. The live check was a single-person exploratory developer self-test in two short sessions, under no protocol and not a test of any hypothesis, and some details were not separately reported (see [Current Proof of Concept](#current-proof-of-concept)). Phase 3 (visual object detection) is **in progress**: an optional local object detector (`--model`) is written and passes hardware-free automated tests, and its model file was downloaded with the owner's approval and verified, but it has **not yet run with the camera** (see [Phase 3](#phase-3-visual-object-detection-in-progress)). Apart from these two applications, the optional detector, its probe and the session summary tool, nothing described in this README (including everything under [Long-Term Vision](#long-term-vision) and every phase after Phase 3 in the [Research Roadmap](#research-roadmap)) exists yet.

## Project documents

| Document | Purpose |
| --- | --- |
| `README.md` | This overview: what exists, how to install and run it, and what is planned. |
| `CLAUDE.md` | Working rules for contributors and AI agents, including the definitions of the evidence labels and verification levels used in every document. |
| `RESEARCH_PLAN.md` | Research plan for the core track IDEA-000 (Voluntary Targeted Attention Interface). |
| `IDEAS_BACKLOG.md` | Catalogue of registered research ideas and the idea lifecycle every new idea must follow. |
| `THIRD_PARTY_NOTICES.md` | Attribution and licence (Apache-2.0) of the code adapted from the OpenCV Zoo for the Phase 3 detector. |
| `experiments/IDEA-000/phase3_detector_protocol.md` | Draft Phase 3 protocol for hypotheses H-T1 and H-T3; every threshold and trial-design item is still to be fixed by the owner. |
| `experiments/IDEA-000/deviations.md` | Deviation log for the IDEA-000 protocols (no entry yet). |

## What is FocusBCI?

FocusBCI is an **experimental research platform** for artificial intelligence, computer vision, neural interfaces and human cognitive capabilities. It is not a product, not a medical device and not a finished system.

Its long-term question is how technology might interact with specific processes of the human brain to assist, and eventually improve, functions related to perception, attention, learning, memory and other capabilities that may come up during development. Whether any of this is possible is an open research question. The project does **not** assume that an idea is scientifically possible just because it is being investigated, and it never presents a hypothesis or a future phase as an existing capability.

FocusBCI is meant to be **open, modular, extensible and evolving**. There is no fixed number of functions and no definitive scientific architecture. The aim is to add new ideas over time without rebuilding the application, but each one goes through a documented lifecycle (see [Idea lifecycle](#idea-lifecycle)) before anything is integrated.

What exists today is small:

- **Phase 1:** a local camera test that shows live video with a measured frame rate. On 2026-11-22 the project owner ran it on the real camera and confirmed live video with a visible FPS indicator and a clean exit with Q or ESC. Its code has since been refactored to share helpers with Phase 2, and on 2026-11-23 the owner confirmed that the refactored version still works live.
- **Phase 2 (done, confirmed by the user on 2026-11-23):** a target-selection application with a fixed central reticle and the F key as an experimental proxy for a voluntary focus intention, which logs timing and F-key events to a local session file, plus a tool that validates and summarises such a file. It passes hardware-free automated tests, and on 2026-11-23 the owner ran it on the real camera in an exploratory developer self-test and confirmed that it works.
- **Phase 3 (in progress):** an optional, local, CPU-only object detector inside the target-selection application (`--model`). When it is on, the name of the everyday object under the reticle centre is shown and logged at each accepted F; no image is stored and `person` is never shown or logged. It passes hardware-free automated tests; it has not yet run with the camera.

Everything else is planned, tentative or speculative, and is labelled as such.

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

- **Target identification** (Phase 2 done, Phase 3 in progress; `RESEARCH_PLAN.md` H-T1 to H-T3). When the intended object is held under a fixed central reticle and the F key is pressed, a local object detector identifies that object.
  - Measured: presented-object selection accuracy, the proportion of cued live trials in which the logged object at the F press matches the cued object (system level; no frames are stored, so the detector's accuracy on its own is not measured), the time from key press to the logged selection, and, with the detector on, the display-loop rate and the age of the object label.
  - Not supported if: the match rate does not reach the minimum set in advance.
- **Target-specific assistance** (Phases 4 and 5, tentative; `RESEARCH_PLAN.md` H-P1 to H-P4, tested two-sided because assistance could also hurt performance). In a defined visual task, at least one candidate assistance (highlighting, magnification, contrast enhancement or de-emphasis of distractors) improves performance compared with a no-assistance control condition.
  - Measured: response time and error rate in the task; optionally, self-reported workload.
  - Not supported if: no candidate shows an improvement under the analysis specified in advance. A pilot (Phase 5) can only check feasibility and estimate variability; it cannot establish such an effect on its own.
- **Non-invasive intention classification** (later exploratory track only; outside the current version of `RESEARCH_PLAN.md` and not addressed by the current code). A voluntary "focus on this" intention can be classified offline from non-invasive signals, for example EEG, better than chance.
  - Measured: offline classification accuracy on cue-labelled trials, compared with chance level estimated, for example, by permutation testing.
  - Not supported if: accuracy does not exceed chance under the test specified in advance.

The project starts fully non-invasive and with a **keyboard proxy**: in Phase 2 the F key stands in for a voluntary focus intention (Phase 2 done; used by the owner in an exploratory developer self-test on the device on 2026-11-23). This lets target selection, assistance and measurement be studied before any neural signal is involved. A key press is an explicit manual action. It is **not** detection of thoughts, and it must never be described as such.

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

As a whole, this chain is **SPECULATIVE**. None of its components exists in this repository. The first prototype is planned to replace each stage with a non-invasive, locally running stand-in; so far only the camera input (Phase 1), the reticle, F-key proxy and event log (Phase 2, done on 2026-11-23) and an optional object detector (Phase 3, in progress, not yet run with the camera) have code:

| Conceptual stage | First non-invasive stand-in | Current state |
| --- | --- | --- |
| Visual input (not a stage of the chain; needed by every stand-in) | Mac camera, Python, OpenCV | Phase 1: done; live video confirmed by the user on 2026-11-22, and for the refactored camera test again on 2026-11-23 |
| Smart lens / eye tracking | Fixed central reticle (crosshair) | Phase 2: done; the user confirmed on 2026-11-23 that the app works; it knows nothing about what lies under it |
| Visual target identification | Local object detector compatible with Apple Silicon | Phase 3, in progress: YOLOX-S from the OpenCV Zoo on the CPU, optional (`--model`); code passes hardware-free automated tests; not yet run with the camera |
| Brain–computer interface and voluntary intention classification | The F key as an experimental proxy | Phase 2: done; used live by the user on 2026-11-23; a deliberate key press, not thought detection |
| AI processing | Local processing of camera frames (detection and assistance logic), no cloud | Detection: Phase 3, in progress (not yet run with the camera); assistance: Phase 4, tentative, not implemented |
| Target-specific focus assistance | Candidate techniques such as highlighting, magnification, contrast enhancement or de-emphasis of distractors | Phase 4, tentative; not implemented; whether any of them helps is a HYPOTHESIS |
| Measurement | Local event logging and metrics | Phase 2: local session file (JSON Lines) and a descriptive summary tool; used on the device for two exploratory developer self-test sessions on 2026-11-23. Phase 3: detector timing and the object under the reticle added to the session file (not yet used on the device). Metrics of Phases 4 and 5: tentative; not implemented |

### Registered research ideas

The catalogue lives in `IDEAS_BACKLOG.md`. The ideas below are its first entries, not the limits of the project, and none of them is implemented.

| ID | Idea | Status | Notes |
| --- | --- | --- | --- |
| IDEA-000 | Voluntary Targeted Attention Interface | RESEARCHING | Has a research plan; Phases 1 and 2 are done and Phase 3 (object detection) is in progress. Nothing of the attention assistance exists yet. |
| IDEA-001 | Visual Perception & Neuroplasticity | PROPOSED | Whether specific perceptual training, sensory stimuli or assistive technologies produce measurable improvements in visual tasks. Any relevance to rehabilitation would be studied only where evidence and appropriate clinical supervision exist. It does not assume that myopia or astigmatism can be corrected, or that any form of blindness can be reversed, through brain training. No brain stimulation. |
| IDEA-002 | AI-Assisted Cognitive Augmentation | PROPOSED | Whether AI-assisted interfaces could in future support voluntary attention, encoding, consolidation and retrieval of information, or adaptive learning. The long-term ambition, including bidirectional communication between brain and technology, is SPECULATIVE. It does not assume automatic IQ gains, perfect memory, direct transfer of knowledge or 100 % concentration. Implantable interfaces belong only to specialized clinical research by qualified institutions, never to this repository. |
| IDEA-003 | Interactive Session Explorer & Smart-Lens Interface Simulation | PROPOSED | Registered on 2026-11-23. A dark, dashboard-style explorer of logged session events, in which clicking a node opens a panel describing what happened at that moment, and a simulated smart-lens-style heads-up interface in which the camera view and the central reticle stand in for a smart lens. Interface mockups were shown only in a chat conversation; nothing of this idea exists in this repository. Points are events (frames, key presses), not neurons: no brain imagery implying neural data, the F key is shown as a key press and never as a detected intention, and object labels are never faked. Local only: no server, network or cloud. Whether such interfaces help users or researchers is a HYPOTHESIS; a smart lens as an interface component is SPECULATIVE. |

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

**Phase 1: Camera system.** A local camera test meant to show live video with a measured FPS and to exit cleanly with Q or ESC. Its code is written and its automated tests pass. On 2026-11-22 the user ran it on the development Mac and confirmed live video, a visible FPS indicator and the window closing with Q or ESC (verification level 4). The FPS value seen was not reported, so no reference frame rate of the camera test is recorded (the mean display-loop rates of the 2026-11-23 target-selection sessions, below, are a separate measure computed from frame timestamps).

**Covered by hardware-free automated tests** (IMPLEMENTED at verification level 2 only: standard-library `unittest` with a fake capture device, a fake clock and fake OpenCV GUI calls; no camera and no window are used):

- **Camera access** (`tests/test_camera.py`): configuration validation; selection of the AVFoundation backend on macOS; opening a camera by index (0 by default) and reporting the delivered resolution; applying a requested width and height; idempotent `open()` and `release()`; waiting for the first valid frame during warm-up, with a 5 s startup timeout by default; reporting "no camera found at index N" (with the list of available cameras) when device enumeration shows no camera at that index, and a permission/busy error otherwise; releasing the device when opening fails, times out or is interrupted; tolerating transient failed reads and raising a read error after 2 s without frames (time-based, so a backend that blocks on each failed read cannot freeze the window for long); converting OpenCV backend exceptions (while opening, configuring or reading) into camera errors; release by the context manager when an exception occurs.
- **FPS measurement** (`tests/test_fps.py`): FPS is measured, not assumed. Frames are counted over 0.5 s windows with a monotonic clock, the rate is frames / elapsed seconds, and successive windows are smoothed exponentially. The tests cover: no value before a full window has been measured, a constant rate, smoothing and rejection of invalid parameters.
- **Application** (`tests/test_camera_test_app.py`): the FPS label (`FPS: --` until a measurement exists); the overlay on frames of several sizes, including a legibility check on bright frames; command-line parsing and rejection of invalid values; the headless probe; the host-app hint used in permission messages, including the Claude Code case; the quit keys (Q, q, ESC, and non-Latin key codes that must *not* quit); the display loop with a fake window (quit keys, window closed, unsupported visibility property, window errors); and the program entry point's exit paths (success, probe, open failure with permission help, camera not found, camera lost, Ctrl+C, window error), checking that the camera is released exactly once on each.

**Not covered by any automated test** (to be checked by the user's live run): the real AVFoundation device, the real Cocoa window and its appearance, window focus, real key presses and real window-close behaviour.

Phase 1 records, saves and transmits nothing (see [Privacy](#privacy)).

Verification status (Phase 1):

| Level | Status |
| --- | --- |
| 1. Code written | Done |
| 2. Automated tests passed | Done (standard-library `unittest`, hardware-free) |
| 3. Device/hardware verified | Done on 2026-11-22, through the user's own run from their terminal. It cannot be done from Claude Code: when Python was launched from there, OpenCV reported that capture was not authorized and the device was not opened (see [Camera Permissions](#camera-permissions)). |
| 4. Observed and confirmed by the user | Done on 2026-11-22: live video, a visible FPS indicator and the window closing with Q or ESC. The FPS value was not reported and is not recorded. |

Phase 1 counts as complete only when the user confirms live video with a visible FPS value and a clean exit with Q or ESC.

**After the Phase 2 refactor.** With the owner's approval, the camera test's window, overlay and command-line helpers were moved to `src/ui/` so that Phase 2 can share them, and `Camera` gained a read-only `failed_reads` counter (purely additive). A test checks that the overlay is pixel-identical to Phase 1 (SHA-256 hashes recorded from the pre-refactor code), and the Phase 1 tests pass unchanged. The only user-visible change: argparse's error for a non-integer value now names `positive_int` / `non_negative_int` instead of `_positive_int` / `_non_negative_int` (exit code `2` unchanged). Because the code changed after the 2026-11-22 confirmation, the refactored camera test stood at verification level 2 until the user ran it live once more. On 2026-11-23 the user ran `.venv/bin/python -m src.camera_test` in Terminal.app and confirmed that it still works: live video, the FPS indicator and closing with Q or ESC (verification level 4 for the refactored code). The FPS value was again not reported. The level 4 confirmation above remains the record of the pre-refactor code.

**Phase 2: Target selection** (`src/target_selection.py`; IMPLEMENTED; done, confirmed by the user on 2026-11-23). The application shows the live video with a fixed central reticle. Pressing F marks "I want to focus on what is under the reticle": the F key is an experimental proxy for a voluntary focus intention. It is a deliberate key press, **not** thought detection.

- **Reticle:** a crosshair with a central gap plus L-shaped corner marks on a square region of interest (ROI) centred on the frame centre; the ROI side is 20 % of the shorter frame side (fixed, no option). Coordinates refer to the delivered, unmirrored frame, origin top-left. Phase 2 knows nothing about what lies in the ROI; object identity comes with the optional Phase 3 detector (see [Phase 3](#phase-3-visual-object-detection-in-progress)).
- **F key and feedback:** an accepted F turns the reticle amber with thicker corner marks for 0.4 s (one steady change, no flashing) and increments the `Selections: N` counter.
- **Refractory rule:** an F event less than the refractory period after the previous F event of any kind (accepted or rejected) is rejected. The default of 500 ms is an engineering default for exploratory runs (`--refractory-ms`, 0 to 5000; 0 accepts every event); it must be frozen in a protocol before any confirmatory run of hypothesis H-T4. Every raw F event is logged, so data can be re-scored offline.
- **Session log:** on by default, one local JSON Lines file per session under `data/sessions/` with per-frame timings, every F event and its decision, and allowlisted metadata (see [Session files and privacy](#session-files-and-privacy)). `--no-log` writes nothing.
- **Definitions** (also stored in each file): a selection is *committed* once the write call carrying its complete record has returned (it survives an app crash, not a power loss). `system_latency_s = t_commit_s - t_key_s` covers the filter decision, building and serialising the record and one write. It is software latency only: it excludes OS input handling, the time the key waited in the queue, display latency and capture latency.
- **Summary tool** (`src/session/summary.py`): validates a session file and prints a descriptive summary of that one session (see [How to Run](#how-to-run)).

**Covered by hardware-free automated tests** (verification level 2: standard-library `unittest` with fakes from `tests/fakes.py` for the clock, the OpenCV GUI calls, the camera, git and the file writer; every session file a test writes is synthetic and goes to a temporary folder, and a guard checks that the real `data/sessions/` is untouched):

- **Reticle, overlay and refractory filter** (`tests/test_selection.py`, `tests/test_ui.py`): reticle geometry and drawing; the placement of the status label; the refractory filter.
- **Session writer and preflight** (`tests/test_event_log.py`): exclusive creation, mode 0600 under any umask, short writes, disk full, idempotent close, sync failure; the preflight checks.
- **Metadata** (`tests/test_session_metadata.py`): the metadata allowlist and git failures.
- **Summary tool** (`tests/test_session_summary.py`): every validator rule and the summary text.
- **Application** (`tests/test_target_selection_app.py`): the display loop (write order and the latency path, the cap on keys handled per frame, feedback, frame-size change), every exit path including Ctrl+C during cleanup, `--no-log`, the exact record fields, and an identifier scan of every test session file.
- **Shared code and Phase 1 regression** (`tests/test_ui.py`, `tests/test_camera.py`): the extraction contract and the pixel hashes; that the camera test writes no file; that no source file references OpenCV image or video writing APIs; `Camera.failed_reads`.

The tests also pass with `-W error -X dev`. In a mutation check, each of a set of deliberately inserted plausible bugs (for example dropping the t0 subtraction, moving the frame write before the key pass, or not releasing the camera) was caught by the tests.

**Not covered by any automated test**: the real camera, the real Cocoa window and its keyboard focus, real key presses, macOS key repeat and real disk errors. The live self-test of 2026-11-23 (below) exercised the real camera, window and key presses; it did not verify macOS key repeat (see [Current Limitations](#current-limitations)) and did not exercise disk errors.

Verification status (Phase 2):

| Level | Status |
| --- | --- |
| 1. Code written | Done (2026-11-23) |
| 2. Automated tests passed | Done (standard-library `unittest`, hardware-free) |
| 3. Device/hardware verified | Done on 2026-11-23, through the user's two logged runs of `.venv/bin/python -m src.target_selection --lighting typical`. The session log shows that the app opened the real camera, delivered 1920x1080, ran a display loop at about 30 frames/s, logged F events, applied the refractory filter, wrote commit records and ended cleanly with Q (end reason `quit_key`, exit code `0`); the session files are git-ignored. An earlier run from Claude Code (2026-11-23) could not open the camera (capture not authorized, exit code `4`) and is not part of this verification. |
| 4. Observed and confirmed by the user | Done on 2026-11-23: the user confirmed that the target-selection app works and that the `Selections` counter ended at 6 in session 2, matching the 6 logged selections. Not separately reported, and so not recorded as observed: the amber highlight with thicker corners on each tap, how many counter increments the hold produced, that every label was visible (the bottom-right status label carrying the counter was read, so at least that label was visible) and the FPS value on screen. |

**Completion check (2026-11-23).** The user re-ran the camera test from Terminal.app and confirmed live video, the FPS indicator and Q/ESC exit (regression check after the refactor). The user then ran target selection twice: session 1 (about 10 s, no F presses) ended without any F press, so the F feedback could not be observed in that logged run; session 2 (about 34 s, full routine) followed the routine of clicking the video window, waiting about 10 s without presses, 5 slow taps of F at least 1 s apart, holding F for about 2 s, waiting about 2 s and pressing Q. The printed file name was not reported. The agent ran the summary tool on both files (the raw files were not read) and checked: status complete with no issues, reason `quit_key` and exit code 0 in both sessions; accepted selections equal to the user's counter (6 = 6, session 2); rejected = raw - accepted (29 = 35 - 6). The first F came 18.4 s after the first poll, not about 10 s: the user waited longer than asked, a deviation from the routine, not an error. The user confirmed Phase 2 on 2026-11-23.

**First live self-test (2026-11-23).** Single-session exploratory developer self-test (session kind `developer_self_test`, analysis role `exploratory`, no protocol), one person, one machine, not participant data. These are descriptive values printed by the summary tool; they are not a test of any hypothesis (H-T2, H-T3, H-T4 or any other), and no thresholds exist. Both sessions recorded research plan version 0.1.2 (correct when they ran; sessions now record the current plan version, 0.2.0), Python 3.12.15, OpenCV 5.1.0, NumPy 2.5.5, a 500 ms refractory period, 0.4 s feedback, lighting `typical` and a delivered resolution of 1920x1080.

| Measure (session 2, about 34 s, full routine) | Value |
| --- | --- |
| Status | Complete, no issues; end reason `quit_key`; exit code `0` |
| Exposure (last poll minus first poll) | 33.9529 s |
| Frames | 1018; failed read attempts 0 |
| F events | 35 raw: 6 accepted (6 `selection_commit` records), 29 rejected; other keys 0 |
| First F after the first poll | 18.3869 s (the routine asked for about 10 s) |
| Mean display-loop rate from frame timestamps | 29.93 frames/s |
| Loop interval | n = 1017; min 23.1 ms, median 33.4 ms, max 65.0 ms |
| Time blocked in `camera.read` | n = 1018; min 1.8 ms, median 12.7 ms, max 30.4 ms |
| `imshow` plus the first `waitKeyEx` | n = 1018; min 6.8 ms, median 19.9 ms, max 39.2 ms |
| System latency (`t_commit_s - t_key_s`, software only) | n = 6; min 0.071 ms, median 0.112 ms, max 0.139 ms |
| Poll window of rank-0 F events (`t_key_s - t_prev_poll_s`) | n = 35 (every F event was the first key of its poll); min 16.3 ms, median 21.9 ms, max 30.2 ms |
| Gap of rejected F events to the previous F event | n = 29; min 63.5 ms, median 96.0 ms, max 482.2 ms |

Session 1 (about 10 s, no F presses): complete, no issues, `quit_key`, exit code 0; 299 frames, exposure 9.96687 s, no F events and no other keys, 0 failed read attempts, mean display-loop rate 29.82 frames/s, loop interval n = 298 (min 25.6 ms, median 33.5 ms, max 79.1 ms).

How to read these values: the 29.82 and 29.93 frames/s are mean display-loop rates computed by the summary tool from frame timestamps, not the FPS shown on screen (which was not reported). The poll window bounds when, within the preceding interval, a key reached the window queue; it is neither a display time nor the physical press time. The 6 accepted events are consistent with the 5 taps plus 1 for the hold, and the 29 rejected events with macOS key auto-repeat during the hold, but neither is verified: the summary gives only aggregates, so which event came from which action is not known. The code that ran in both sessions is commit `746ed13` (checked by file modification times, not by a hash); the commit stored in the session files, `7611b90` with tracked changes and untracked files present, does not fully identify it, because the Phase 2 code was not yet committed when it ran.

### Phase 3: Visual object detection (in progress)

Phase 3 started on 2026-11-23 with the owner's authorization; the owner approved its design and the model download the same day. Nothing of Phase 3 has run with the camera yet.

**What exists** (IMPLEMENTED at verification level 2; level 3a only on synthetic input without a camera, see the table below):

- **Optional detector in target selection.** `src/target_selection.py` turns the detector on with `--model models/object_detection_yolox_2022nov.onnx`. Without `--model` the application behaves, draws and logs exactly as in Phase 2.
- **Model.** YOLOX-S from the OpenCV Zoo (`object_detection_yolox_2022nov.onnx`: 80 COCO object classes, 640x640 input, Apache-2.0), run on the CPU by OpenCV's DNN module, which is part of the already installed `opencv-python`. No new package was added. The model file is **not part of the repository**: it lives in `models/`, which is git-ignored, and it is never committed.
- **Verified loading.** At every start, before the camera opens, the file must be a registered name directly inside `models/` (no symbolic links), git must confirm that it is ignored, and its size and SHA-256 must match the registered values; the model is then parsed from exactly the bytes that were checked. There is no option to skip these checks. If any check or the loading fails, the program exits with code `6` before anything is created (no camera opened, no session file).
- **Background inference.** The detector runs on one background thread. A new frame is handed to it only when it is idle and its previous result has been picked up, so the video loop does not wait for an inference to finish (it still shares the CPU; how much this slows the loop has not been measured).
- **What you see.** A white label under the reticle: `Object: <label>` (the smallest detected box with a score of at least 0.5 that contains the reticle centre), `Object: none` (nothing there), `Object: --` (no result yet) or `Object: -- (stale)` (the result is older than 1.0 s, or was computed for another frame size). No score and no box are drawn. `--hide-target-label` runs and logs the detector without drawing the label. The class `person` is never shown, logged or counted, so `Object: none` is expected when only you are under the reticle.
- **What is logged** (logging on): see [Session files and privacy](#session-files-and-privacy). The summary tool adds descriptive detector lines.
- **Probe.** `src/detector_probe.py` checks and loads the model and times inferences on synthetic input (zeros and a fixed numeric pattern) without a camera or window; it writes nothing.
- **Provisional settings.** The score and overlap thresholds (0.5 and 0.5) follow the OpenCV Zoo demo; the other settings, including the 1.0 s limit on result age, have no source. All of them are engineering defaults for exploratory runs until a protocol freezes them.

**Covered by hardware-free automated tests** (verification level 2; no test needs the model file, a camera, a window or the network): box geometry and the boundary cases of the object-under-reticle rule (`tests/test_detection_geometry.py`, `tests/test_detection_target.py`); suppression of overlapping boxes (`tests/test_detection_nms.py`); decoding of synthetic model outputs, including that a `person` detection is dropped (`tests/test_detection_decode.py`); the model-file checks on synthetic bytes in temporary folders (`tests/test_model_file.py`); the worker hand-off with real threads (`tests/test_detection_worker.py`); the registry (`tests/test_detection_registry.py`); the probe with a fake detector (`tests/test_detector_probe.py`); the application with a fake detector (the logged object equals the drawn label on the same frame, every label status, exit code `6`, no worker thread on startup failures, the worker joined after Q and Ctrl+C) in `tests/test_target_selection_app.py`; the summary's detector lines and its `person` guard (`tests/test_session_summary.py`); the overlay, pixel-identical to Phase 2 with the detector off, and the label placement (`tests/test_ui.py`); and static checks of the layering, of the single model-parsing call and of the absence of network, deserialiser and model-dump code (`tests/test_detection_layering.py`).

**Not verified**: inference on real camera frames, the real inference time inside the application, the labels on held-up objects, the effect of the detector on the display-loop rate, the result ages in live use, and memory use inside the application (only the probe process's peak on synthetic input was measured; see the table below).

Verification status (Phase 3):

| Level | Status |
| --- | --- |
| 1. Code written | Done (2026-11-23) |
| 2. Automated tests passed | Done (2026-11-23; standard-library `unittest`, hardware-free, also with `-W error -X dev`) |
| 3. Device/hardware verified | Partly (level 3a only: a feasibility check before the code was written, and the probe of the implemented code after it). On 2026-11-23 the model file was downloaded with the owner's approval and its size (35,858,002 bytes) and SHA-256 matched the published values exactly. In the agent's shell, without a camera, OpenCV parsed the verified bytes and a synthetic 640x640 input gave the expected output shape; the forward pass alone (20 synthetic random inputs after one warm-up, no pre- or post-processing) took min 54.8 ms, median 55.8 ms, max 72.4 ms. These values are not from camera frames, not from inside the application and not a frame rate. After the code was written, the lead agent ran the probe of the implemented code with the real model (`.venv/bin/python -m src.detector_probe --model models/object_detection_yolox_2022nov.onnx --iterations 20`, exit 0) in the agent's shell, with no camera, no window and no display loop, on synthetic 1920x1080 input (zeros and a fixed numeric pattern), on battery with other processes active: `detect()` on the background worker, including pre- and post-processing, median 66.4 ms (zeros) and 69.3 ms (pattern), n = 20 each; main-thread tick-interval medians 6.26 ms with no worker and 6.28 ms with the worker inferring continuously; peak resident set size of the probe process 420,610,048 bytes (all values and conditions in `RESEARCH_PLAN.md`). These values are not from camera frames, not from the application's display loop and not H-T3; they test no hypothesis. The application with `--model` has not been run with the real model. Level 3b, the application with the camera and `--model` run by the owner in Terminal.app, is pending. |
| 4. Observed and confirmed by the user | Pending |

**What Phase 3 does not do.** It does not measure the detector's accuracy on its own, because that would need stored, labelled images, which the project does not keep; hypothesis H-T1 will instead be measured as presented-object selection accuracy in live cued trials that store no frames, in Phase 3 or Phase 5 (the owner decides). It has no cues and tests no hypothesis. The Phase 3 protocol (`experiments/IDEA-000/phase3_detector_protocol.md`) is a draft whose thresholds are all still to be fixed by the owner.

## Architecture

```text
FocusBCI/
├── .gitignore
├── CLAUDE.md               # rules, evidence labels, verification levels
├── README.md
├── RESEARCH_PLAN.md        # research plan for IDEA-000
├── IDEAS_BACKLOG.md        # idea catalogue and lifecycle
├── THIRD_PARTY_NOTICES.md  # attribution and Apache-2.0 text for adapted OpenCV Zoo code
├── requirements.txt        # pinned runtime dependencies
├── src/
│   ├── __init__.py
│   ├── camera_test.py      # Phase 1 application: live window / headless probe
│   ├── target_selection.py # Phase 2 application: reticle, F key, session log; Phase 3: optional detector (--model)
│   ├── detector_probe.py   # Phase 3 probe: model check and synthetic-input timing, no camera
│   ├── detection/          # Phase 3 object detection (cv2 only in opencv_dnn.py)
│   │   ├── __init__.py
│   │   ├── result.py       # Detection, DetectionResult, Detector protocol, errors
│   │   ├── geometry.py     # half-open pixel boxes
│   │   ├── nms.py          # suppression of overlapping boxes (pure Python)
│   │   ├── target.py       # object-under-reticle rule and label texts
│   │   ├── model_file.py   # verified model loading (location, git-ignore, size, SHA-256)
│   │   ├── registry.py     # the one registered model and its settings
│   │   ├── yolox_decode.py # decoding of the model output (NumPy)
│   │   ├── opencv_dnn.py   # OpenCV DNN runtime
│   │   └── worker.py       # background inference thread
│   ├── ui/                 # shared by both applications
│   │   ├── __init__.py
│   │   ├── cli.py          # shared exit codes, argument types, error messages
│   │   ├── overlay.py      # labels, heads-up display, reticle drawing
│   │   └── window.py       # quit keys, window-close detection, GuiError
│   ├── selection/          # standard library only
│   │   ├── __init__.py
│   │   ├── focus_key.py    # F-key proxy and refractory filter
│   │   └── reticle.py      # Reticle (ROI geometry)
│   ├── session/            # standard library only
│   │   ├── __init__.py
│   │   ├── schema.py       # session file format and definitions
│   │   ├── detection_schema.py # shared detector constants (class names, statuses, rule)
│   │   ├── event_log.py    # session file writer and preflight
│   │   ├── metadata.py     # allowlisted software, platform and git metadata
│   │   └── summary.py      # validator and descriptive summary tool
│   └── vision/
│       ├── __init__.py     # public API of the vision subpackage
│       ├── camera.py       # Camera, CameraConfig, list_cameras, camera errors
│       └── fps.py          # FpsMeter
├── data/
│   └── sessions/           # local session files, git-ignored (only .gitkeep is tracked)
├── models/                 # local model file, git-ignored, never committed (not in the repository)
├── experiments/            # independent prototypes and protocols
│   └── IDEA-000/
│       ├── phase3_detector_protocol.md  # draft protocol for H-T1 and H-T3
│       └── deviations.md                # deviation log
└── tests/
    ├── __init__.py
    ├── fakes.py            # fake clock, GUI, camera, git runner, file writer, detector and detection runner
    ├── test_camera.py
    ├── test_fps.py
    ├── test_camera_test_app.py
    ├── test_ui.py
    ├── test_selection.py
    ├── test_event_log.py
    ├── test_session_metadata.py
    ├── test_session_summary.py
    ├── test_target_selection_app.py
    ├── test_detection_geometry.py, test_detection_target.py, test_detection_nms.py
    ├── test_detection_decode.py, test_detection_worker.py, test_detection_registry.py
    ├── test_detection_layering.py, test_model_file.py
    └── test_detector_probe.py
```

### Modules

- **`src/vision/camera.py`**: the reusable camera interface. `CameraConfig` holds and validates the settings (device index, requested width and height, backend, startup timeout, read timeout). `Camera` opens the device, waits for the first valid frame, returns BGR frames from `read()` and releases the device. `open()` and `release()` are idempotent, and `Camera` works as a context manager. `list_cameras()` lists the cameras a backend can see without opening them (OpenCV 5 device enumeration; it returns `None` when enumeration is unavailable). Errors are raised as `CameraError` (the base class, also raised by `read()` before `open()`), `CameraOpenError` (device not opened, for example because of permission or because it is busy, or no frame during startup), its subclass `CameraNotFoundError` (enumeration shows no camera at that index) and `CameraReadError` (an open device stopped delivering frames). The read-only `failed_reads` property counts unsuccessful read calls (they are retried every 10 ms; this is not a count of dropped frames). The capture factory, device lister, clock and sleep function can be injected, which is what lets the tests run without hardware. This module contains no window or GUI code.
- **`src/vision/fps.py`**: `FpsMeter`, which measures the real rate at which its `tick()` is called (once per processed frame), based on `time.monotonic`. It has no dependency on OpenCV.
- **`src/vision/__init__.py`**: re-exports the public names of the vision subpackage.
- **`src/ui/`**: code shared by both applications. `overlay.py` draws the FPS label, text labels, the heads-up display (without a status line it is pixel-identical to the Phase 1 overlay) and the reticle, using filled rectangles only. `window.py` holds `GuiError`, the quit keys and window-close detection. `cli.py` holds the shared exit codes `0`, `3`, `4` and `130`, the integer argument types and the camera and GUI error messages, including the host-app hint for permission problems.
- **`src/selection/`**: `reticle.py` (`Reticle`, `ROI_FRACTION`) computes the reticle and ROI geometry; `focus_key.py` (`FOCUS_KEYS`, `FocusKeyFilter`, `REFRACTORY_RULE`) recognises F and f and applies the refractory rule. Standard library only.
- **`src/session/`**: `schema.py` defines the session file format `focusbci.session.v1`, its required fields and the stored definitions; `event_log.py` holds the session file writer (`SessionLog`), the writer used with `--no-log` (`NullSessionLog`) and the preflight (`prepare_sessions_dir`); `metadata.py` collects the allowlisted software, platform and git metadata; `summary.py` is the validator and summary tool. Standard library only.
- **`src/camera_test.py`**: the Phase 1 application. It handles command-line options, the live window, the headless probe, keyboard and window-close handling, error messages and exit codes. It imports its window, overlay and command-line helpers from `src/ui/` and re-exports the same objects; its behaviour, options and exit codes are unchanged.
- **`src/target_selection.py`**: the Phase 2 application: command-line options, the display loop with the reticle, F-key handling and feedback, the session log and exit codes (including `5`, session log error). Since Phase 3 it also connects the optional detector to the reticle (`--model`, `--hide-target-label`, exit code `6`).
- **`src/detection/`** (Phase 3): `model_file.py` verifies a model file before it is used; `registry.py` holds the one registered model with its size, SHA-256, source, licence and settings; `opencv_dnn.py` parses the verified bytes with OpenCV's DNN module and runs inference (the only module of `src/detection` that imports OpenCV); `yolox_decode.py` decodes the model output with NumPy; `nms.py`, `geometry.py` and `target.py` suppress overlapping boxes, handle pixel boxes and apply the object-under-reticle rule; `worker.py` runs inference on one background thread; `result.py` holds the result types and errors. Importing the package loads neither OpenCV nor NumPy.
- **`src/session/detection_schema.py`** (Phase 3): the single definition of the detector constants shared by the detector, the session schema and the summary tool (COCO class names, label statuses, rule and processing ids, excluded classes). Standard library only.
- **`src/detector_probe.py`** (Phase 3): checks and loads the registered model and times inferences on synthetic input on a background thread; no camera, no window, nothing written.

Layering: the applications depend on `src/ui`, `src/selection`, `src/session`, `src/vision` and, since Phase 3, `src/detection`. `src/ui` depends on OpenCV, NumPy, `src/selection` and `src/vision` (camera errors), never on `src/session`, `src/detection` or an application. `src/selection` and `src/session` use the standard library only, and `src/vision` has no window code. `src/detection` uses the standard library, NumPy and (in `opencv_dnn.py` only) OpenCV, and from `src/session` only `detection_schema.py`; `src/session`, `src/ui`, `src/selection` and `src/vision` never import it. Only the applications connect the detector to the reticle. A test checks these rules. No module is named `logging` or `select`, which would shadow the standard library.

Phase 1 data flow:

```text
cv2.VideoCapture (AVFoundation)
   -> Camera.read()                       src/vision/camera.py  (BGR frame)
   -> FpsMeter.tick()                     src/vision/fps.py     (measured FPS or None)
   -> draw_overlay() / imshow / waitKeyEx src/camera_test.py    (window, Q/ESC/close)
```

Phase 2 data flow (per loop iteration):

```text
Camera.read()                              src/vision/camera.py      (BGR frame)
   -> draw_reticle() / draw_hud()          src/ui/overlay.py         (reticle, labels, counter)
   -> imshow / waitKeyEx (up to 8 keys)    src/target_selection.py   (F, Q/ESC, close)
   -> FocusKeyFilter.register()            src/selection/focus_key.py (accept or reject F)
   -> SessionLog                           src/session/event_log.py  (focus_key, selection_commit, frame records)
```

Phase 3 data flow with `--model` (per loop iteration; the worker thread runs inference in parallel):

```text
Camera.read()                              src/vision/camera.py      (BGR frame)
   -> take a new result, if any            src/detection/worker.py   (detection record logged)
   -> submit a frame copy, if idle         src/detection/worker.py   (worker: opencv_dnn.py, yolox_decode.py)
   -> choose_target() once                 src/detection/target.py   (object under the reticle centre)
   -> draw_reticle() / draw_hud() / label  src/ui/overlay.py         (Object: <label>)
   -> imshow / waitKeyEx                   src/target_selection.py   (an accepted F logs that same choice)
```

### How future modules plug in

The structure is kept deliberately minimal. Only the separations Phases 1 to 3 need exist today; object detection was added in Phase 3 as its own subpackage, `src/detection/`. Modules the project may need later include focus mode, eye tracking, visual assistance, machine learning, EEG processing, cognitive experiments, memory research, BCI integration and areas not yet imagined. None of them exists, and none is created before its phase or idea has been approved. The intended rules are:

- **New subpackages only when a phase needs them.** A phase adds its own subpackage under `src/` at the point where that phase is authorised and actually requires it, as Phase 2 did with `src/selection/` and `src/session/` and Phase 3 with `src/detection/`. There are no empty placeholder packages and no plugin framework.
- **Frames are the shared boundary.** Consumers get frames through `Camera.read()`, and each application loop depends only on a minimal `read() -> frame` interface (the `FrameSource` protocol in `src/camera_test.py`, `SelectionFrameSource` in `src/target_selection.py`). The intent is that later modules process frames without changing capture code.
- **Prototypes start in `experiments/`.** New ideas are first built as independent prototypes under `experiments/` (lifecycle step 6), separate from `src/`. They move into `src/` only if step 8 justifies integration.
- **Hardware stays injectable.** New hardware-dependent code should follow the camera's pattern (injectable device factory and clock), so that it can be tested automatically without the device.
- **Data stays local.** Session data (Phase 2 and later) goes under `data/sessions/`, which is git-ignored.

## Requirements

- **macOS on Apple Silicon.** Development used macOS 27.0.1 (build 26A434) on an Apple M4 (arm64, running natively, no Rosetta). Other platforms are untested. On non-macOS systems the code falls back to OpenCV's automatic backend selection, but this has not been verified.
- **Python 3.12.** Development used CPython 3.12.15 (arm64) in a project virtual environment `.venv/`. Do not use or modify the system `python3` that ships with Xcode (Python 3.9.6, end-of-life). No sudo or global installs are needed. Homebrew is not required. `uv` is optional.
- **A camera.** On the development machine, `system_profiler` detects one built-in MacBook Air camera.
- **Python packages** (pinned in `requirements.txt`):
  - `opencv-python==5.1.0.95`: camera capture (AVFoundation) and the GUI window (Cocoa). The full package is needed, not `opencv-python-headless`, because the live window uses `cv2.imshow`.
  - `numpy==2.5.5`: installed as a dependency of OpenCV and pinned for reproducibility.
- **Git** (target selection with logging on, inside a git work tree): run locally and read-only to confirm that session files are git-ignored and to record the commit hash. If git cannot confirm this, the program exits with code `5` before opening the camera (`--no-log` runs without git, unless `--model` is given: git must then confirm that the model file is ignored, or the program exits with code `6`).
- **Model file (Phase 3, only for `--model` and the probe).** `models/object_detection_yolox_2022nov.onnx` (YOLOX-S from the OpenCV Zoo, Apache-2.0, 35,858,002 bytes, SHA-256 `c5c2d13e59ae883e6af3b45daea64af4833a4951c92d116ec270d9ddbe998063`; the pinned source URL is in `src/detection/registry.py`). It is not included in the repository and is never committed; on the development Mac it was downloaded with the owner's approval and verified. It is downloaded again only with the owner's approval. The program checks its size and SHA-256 at every start.
- **No other dependencies.** The detector uses OpenCV's DNN module from the `opencv-python` package above and NumPy; no other package is needed. The tests use the standard-library `unittest`; pytest is not required, and the tests do not need the model file.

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

4. Run the automated tests. They are hardware-free, using a fake capture device, a fake clock, fake OpenCV window calls and a fake git runner, so they need no camera or camera permission; the session files they write are synthetic and go to a temporary folder:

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

The first form runs the file as a module of the `src` package. The second runs it as a script; the file then adds the repository root to the import path itself, so the `src` package imports (`src.ui`, `src.vision` and, for target selection, `src.selection` and `src.session`) still resolve.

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

Exit codes of the camera test (it never returns `5`):

| Code | Meaning |
| --- | --- |
| `0` | OK (quit normally, or probe finished). |
| `1` | Unexpected error (a Python traceback is shown; please report it). |
| `2` | Invalid command-line arguments (standard `argparse` behaviour). |
| `3` | Window/GUI error (the OpenCV window could not be created or updated). |
| `4` | Camera error (no camera at that index, device could not be opened, no frames, or frames stopped). |
| `130` | Interrupted with Ctrl+C. |

The exit paths of the program are covered by automated tests with a fake camera and a fake window. On the real device only quitting with Q or ESC has been observed (by the user, on 2026-11-22 before the Phase 2 refactor and on 2026-11-23 after it); the exit codes themselves were not reported.

**Target selection (Phase 2; done, confirmed by the user on 2026-11-23; optional Phase 3 detector in progress).** Either `.venv/bin/python -m src.target_selection` or `.venv/bin/python src/target_selection.py` works. Examples:

```bash
.venv/bin/python -m src.target_selection --lighting typical
```

```bash
.venv/bin/python -m src.target_selection --no-log            # practice run: writes nothing
```

```bash
.venv/bin/python -m src.target_selection --refractory-ms 300
```

With the optional Phase 3 detector (needs the model file in `models/`; not yet run with the camera):

```bash
.venv/bin/python -m src.target_selection --lighting typical --model models/object_detection_yolox_2022nov.onnx
```

```bash
.venv/bin/python -m src.target_selection --model models/object_detection_yolox_2022nov.onnx --hide-target-label   # detector runs and logs, no label drawn
```

Options (there are no participant, notes or log-folder options):

| Option | Default | Meaning |
| --- | --- | --- |
| `--camera-index N` | `0` | Camera device index (integer >= 0). |
| `--width W` / `--height H` | none | Requested frame size (positive integers, given together); the device may ignore it. |
| `--refractory-ms MS` | `500` | Reject an F event closer than MS milliseconds to the previous F event, accepted or rejected (0 to 5000; 0 accepts every event). |
| `--lighting LEVEL` | `unspecified` | Room lighting recorded in the session file: `dim`, `typical`, `bright` or `unspecified` (the research plan lists lighting as a Phase 2 variable to record; no free text). |
| `--no-log` | off | Write nothing: no folder, no file; no git call unless `--model` is given (git then only confirms that the model file is ignored). |
| `--model PATH` | off | Phase 3: turn on the local object detector with a registered model file directly inside `models/` (for example `models/object_detection_yolox_2022nov.onnx`). Its location, git-ignore rule, size and SHA-256 are checked at every start, before the camera opens. |
| `--hide-target-label` | off | With `--model` only: run and log the detector but do not draw the object label. The session file does not record whether this option was used (a hidden-label run and a visible-label run write the same fields), so note it for each run; recording it would need the owner's approval of an additive session field before any exploratory run. |

At start the program says whether logging is on and what is and is not written, reminds you to click the video window, and prints the camera index, backend and delivered resolution and, when logging, the session file's repository-relative path. At exit it prints the number of accepted selections out of all F events, the last smoothed display-loop rate (display only, never logged) and, when logging, the session file path, the summary command and the `rm` command that deletes the file.

With `--model`, the program first prints what the detector does and what it logs, checks and loads the model ("Detector ready: ... verified ..., parsed and warmed up in ... s") and only then opens the camera; at exit it also prints how many completed inferences were picked up. What to observe in a live run: live video with the reticle at the centre; the title `FOCUSBCI — TARGET SELECTION` top-left and the FPS label top-right; `F: select   Q / ESC: quit` bottom-left and `Selections: N | Log: on` (or `off`) bottom-right, moved above the controls on narrow frames; on each accepted F the reticle turns amber for 0.4 s and the counter increases; Q or ESC ends the session. In the self-test of 2026-11-23 the user confirmed that the app works and read the final counter (6) in the bottom-right label; the amber highlight, the counter increments produced by a held F, the visibility of every other label and the on-screen FPS value were not separately reported.

Exit codes of target selection (the first failure decides the code, also when Ctrl+C is pressed while the detection worker is being stopped; a later log failure only prints a secondary message):

| Code | Meaning |
| --- | --- |
| `0` | Normal end (Q, q or ESC, or the window was closed). |
| `1` | Unexpected error (a Python traceback is shown; a `session_end` record with reason `unexpected_error` is written first when possible). |
| `2` | Invalid command-line arguments. |
| `3` | Window/GUI error. |
| `4` | Camera error. |
| `5` | Session log error: the preflight refused, or the session file could not be created, written, synced or closed. |
| `6` | Detector error (only with `--model`): the model file failed a check (location, git-ignore rule, size or SHA-256) or could not be loaded, in which case nothing was created; or inference failed during the session (also when the failure is stored just before the session ends with Q or a closed window, or while the worker is being stopped after Q or a closed window), in which case the session file is closed cleanly with reason `detector_error`. |
| `130` | Interrupted with Ctrl+C. |

These exit paths are covered by automated tests with fakes. Exit code `6` has not been seen on the device. On the real machine, exit code `4` was seen in a run from Claude Code, where the camera cannot be opened, and both logged live sessions of 2026-11-23 recorded end reason `quit_key` and exit code `0`; no other exit path has been reported on the device.

**Session summary.** This validates one session file and prints a summary of it:

```bash
.venv/bin/python -m src.session.summary data/sessions/<file>.jsonl
```

It checks the schema, record order and time order, field types, finite numbers, event times, selection records and their commits, frame-index continuity, counts against records, a wall-clock versus monotonic-clock mismatch above 2 s, a truncated last line and a missing `session_end`. It prints a `DESCRIPTIVE ONLY` header, the status (complete, incomplete or invalid), any issues, the counts, the exposure time (last poll minus first poll), the time of the first F after the first poll, a mean display-loop rate from the frame timestamps, and n / min / median / max of the loop interval, the time blocked in `camera.read`, `imshow` plus the first `waitKeyEx`, the system latency, the poll window of rank-0 F events and the gap of rejected F events. For a file written with the detector on, it also prints the model and rule (only if they are known values), the detector settings recorded in the file (score threshold, candidate floor, maximum result age, and whether the excluded classes are as registered), the number of detection records, n / min / median / max of the inference duration, of both result ages and of the frame lag at accepted selections, the label-status counts and the object-label counts (a label is printed only if it is a COCO class name that is not excluded, so `person` is never printed; labels of other overlapping detections are never printed). It computes no percentiles, applies no thresholds, runs no hypothesis tests and prints no wall-clock fields or folders. Exit codes: `0` parsed (complete or incomplete), `2` invalid arguments, `5` invalid or unreadable file.

**Detector probe (Phase 3).** This checks and loads the model and times inferences on synthetic input (zeros and a fixed numeric pattern) on a background thread, then measures the main thread's tick intervals with the worker off and on; it also prints one parse-and-warm-up time, detection totals and the process's peak resident set size. It opens no camera and no window, writes nothing and needs no camera permission. Its numbers describe synthetic input in that process: they are not camera frames, not the application's display loop and not a test of H-T3. The lead agent's measured run with the real model (2026-11-23, agent's shell, no camera, exit 0) is in the Phase 3 verification table above.

```bash
.venv/bin/python -m src.detector_probe --model models/object_detection_yolox_2022nov.onnx --iterations 20
```

Options: `--iterations N` (default 20), `--width W` and `--height H` of the synthetic frames (default 1920x1080), `--ticks N` (default 200). Exit codes: `0` ok, `1` unexpected error (Python traceback), `2` invalid arguments, `6` detector error, `130` Ctrl+C.

### Session files and privacy

- **What is written.** Unless `--no-log` is given, each run writes one file, `data/sessions/session_<YYYYMMDDTHHMMSSZ>_<6 hex>.jsonl` (UTC start time to the second in the name). It is created exclusively (never overwritten) with mode 0600; `data/sessions/` is created with mode 0700 only if it is missing, and an existing folder keeps its permissions. The format `focusbci.session.v1` is ASCII JSON Lines with the record types `session_start`, `frame`, `focus_key`, `selection_commit`, `reticle` (only when the frame size changes) and `session_end`. All times are seconds since the monotonic clock reading at file creation; the UTC wall clock is stored only at start and end, to the second. `session_start` holds allowlisted metadata only, for example a random session id, the session kind (developer self-test) and analysis role (exploratory), the configuration (including the refractory period and lighting), the stored definitions, the git commit hash and two booleans (tracked changes, untracked files), the Python, OpenCV and NumPy versions, the OS name, macOS version and machine type, the camera backend and delivered resolution, and the reticle geometry.
- **What is never written.** Images, pixel values, video, device names, hostname, username, absolute paths, environment variables, exception text (it goes to stderr only), key codes other than F/f, participant data and free text.
- **With the detector on (`--model`, Phase 3).** The same file additionally records `phase` 3; in `session_start`, the model's name, file name (without any folder), size, SHA-256, source URL and licence, the runtime and threshold settings, the rule, the excluded classes and the time taken to parse the model and run one warm-up pass (`warmup_duration_s`); one `detection` record per completed inference picked up by the display loop (an inference still running, or completed but not yet picked up, when the session ends is not logged), with frame indices, times and the number of detections only; at each accepted F, the label status, the object under the reticle centre (class, label, score and box) or none, the age of the result used, and the detections that overlapped the reticle box (for re-scoring offline); and the number of results at the end. Never written: frames, crops, pixels of the reticle box, model tensors or raw model outputs, the model's folder, and any detection of `person`, not even a count. Frames are processed in memory only. Without `--model` the file is exactly as in Phase 2.
- **Preflight.** Before the camera opens, the program exits with code `5` (it does not continue without logging) if `data/` or `data/sessions/` is a symbolic link or not a folder, resolves outside the repository or is not writable, or, inside a git work tree, if git cannot confirm that session files are git-ignored (an unknown answer also refuses). Git runs locally and read-only.
- **Retention and deletion.** Self-test session files stay local until the owner decides after the Phase 2 report; for the two files recorded on 2026-11-23 the owner decided, on the same day, to keep them locally (no retention period is set). Delete one with `rm data/sessions/<file>` (the exact command is printed at exit). Note that `git clean -x` or `git clean -X` would also delete session files.
- **Model file.** `models/` is git-ignored; the model file stays local, is never committed and is downloaded again only with the owner's approval.
- **AI agents.** AI agents may run the summary tool on real session files and read only its aggregate output; they never read, `cat` or `grep` the raw files in `data/sessions/`, and files of future participants are never read by agents, because whatever an agent reads is sent to the model provider's servers.
- **Cloud sync.** According to the owner, the development copy of the repository is not synced to iCloud or another cloud service (not checked by the agent).

## Camera Permissions

On macOS, camera access is granted to the **app that launched Python**, such as Terminal, not to Python itself.

- **First run.** The first time a FocusBCI program (the camera test or target selection) opens the camera from a given terminal app, macOS shows a camera-permission dialog; the permission belongs to that terminal app, so it covers both programs. Click **Allow**, then run the command again.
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
| `F` or `f` (target selection only) | Select the target under the reticle: an experimental proxy for a voluntary focus intention, not thought detection. Accepted unless it follows the previous F event by less than the refractory period. With `--model`, an accepted F also logs the object shown under the reticle centre at that moment. |
| `Q` or `q` | Quit (the video window must have keyboard focus). |
| `ESC` | Quit (the video window must have keyboard focus). |
| Closing the video window | Quit. |
| `Ctrl+C` in the terminal | Interrupt; the camera is still released and the program exits with code `130`. |

All keys are read by the OpenCV window, not by the terminal. Click the video window first so that it has keyboard focus; keys typed in the terminal go to the shell. OpenCV offers no keyboard-focus property, so presses made while the window lacks focus are lost without the program noticing. ESC works with any keyboard layout; F and Q are recognised by the character they produce, so they depend on the layout and modifier keys, and on non-Latin layouts (for example Cyrillic) the physical keys may produce other characters and not select or quit. In target selection, up to 8 queued keys are handled after each frame; other keys are only counted, never stored. OpenCV reports no key-up event and no repeat flag, so a held F cannot be told apart from rapid taps. In every case the code releases the camera before the program exits. These controls are covered by tests with a fake window. On the real device the user confirmed on 2026-11-22 that the camera test's window closes with Q or ESC (before the Phase 2 refactor) and confirmed it again on 2026-11-23 after the refactor. In target selection, session 2 of the 2026-11-23 self-test recorded F events, and both logged sessions ended with Q (end reason `quit_key`). Closing the window with the mouse and Ctrl+C have not been reported for either program.

## Current Limitations

- **Phase 1 real-device check covers the basics only.** On 2026-11-22 the user confirmed live video, a visible FPS indicator and the window closing with Q or ESC. Not reported: the FPS value, the probe output, closing the window with the mouse, minimizing it, and Ctrl+C on the real device. That check ran on the pre-refactor code; on 2026-11-23 the user re-confirmed the refactored camera test live (live video, FPS indicator, Q/ESC exit), again without reporting the FPS value.
- **Phase 2 device check is limited to two exploratory self-test sessions.** On 2026-11-23 the user confirmed that target selection works and that the counter ended at 6 in session 2, matching the 6 logged selections. Not separately reported, and so not recorded as observed: the amber highlight on each tap, how many counter increments the hold produced, that every label was visible (only the bottom-right status label is known to have been read) and the on-screen FPS value. The measured values are descriptive values of single exploratory developer self-test sessions, and no hypothesis has been tested.
- **Tests use fakes only.** The automated tests replace the camera, clock, OpenCV window calls, git and the file writer with fakes. They exercise the display loops and the programs' exit paths, but not the real AVFoundation device, the real Cocoa window, window focus, real key presses, macOS key repeat or real disk errors.
- **No camera access from Claude Code.** Capture was not authorized when Python was launched from Claude Code; both live applications must be run from Terminal or another terminal app with camera access.
- **Two different FPS measurements.** The on-screen FPS measures the whole display loop (read, overlay, show, key polling), not the camera's nominal frame rate. The probe measures the rate of frame reads without a window. Both depend on the device, its settings and system load, and no on-screen FPS or probe value has been reported or recorded in this repository. The mean display-loop rates of the 2026-11-23 self-test sessions are a separate measure, computed by the summary tool from frame timestamps.
- **FPS appears after a delay.** `FPS: --` is shown until the first 0.5 s measurement window is complete.
- **Requested resolution is not guaranteed.** The device may ignore `--width` and `--height`; the delivered resolution is printed when the camera opens.
- **One camera at a time, selected by index.** Available cameras are listed only when the requested index does not exist; there is no separate listing command.
- **Timeouts are not exposed as options.** The startup timeout (5 s) and the read timeout (2 s without frames) are defaults in `CameraConfig` and cannot be set from the command line.
- **Window-close detection depends on OpenCV.** Closing the window with the mouse is detected through OpenCV's window-visibility property, which is trusted only after the window has been seen visible. On macOS, minimizing the window may also be reported as "not visible" and end the session (not yet verified).
- **Window name in ASCII.** The overlays show the titles `FOCUSBCI — CAMERA TEST` and `FOCUSBCI — TARGET SELECTION`, but the operating-system window names are `FOCUSBCI - CAMERA TEST` and `FOCUSBCI - TARGET SELECTION`, because UTF-8 handling in the macOS title bar has not been verified.
- **Window size.** The target-selection window uses OpenCV's autosize mode and may be larger than the screen at high camera resolutions; `--width` and `--height` are the remedy.
- **Only macOS on Apple Silicon.** The automated tests have been run only on the development Mac (macOS, Apple Silicon). Other operating systems and architectures are untested.
- **The F key is a motor proxy.** It measures a deliberate key press, not a neural signal, and is never thought detection.
- **Key timing and key repeat.** Keys are polled once per frame (plus draining the queue); OpenCV gives no event timestamp, no key-up and no repeat flag, so the physical press time is unknown. A held F yields more than one selection if the OS initial key-repeat delay is at least the refractory period; the program does not read the key-repeat settings. The 500 ms refractory default is an engineering choice, not a validated value.
- **Refractory margin (open question).** In session 2 of the 2026-11-23 self-test the largest gap of a rejected F event to the previous F event was 482.2 ms, 17.8 ms below the 500 ms refractory period; if that gap is the macOS delay before key repeat starts (likely, not verified; the development Mac uses the macOS default key-repeat settings, whose values were not verified), a longer "Delay until repeat" setting would make a held F count as more than one selection. The 500 ms default is not changed on the basis of one session; this remains an open question for the protocol phase (Phase 5) or a later change the owner approves.
- **Latency is software latency only.** `system_latency_s` excludes OS input handling, queueing, display and capture latency. The frame the user actually perceived and the capture-to-display latency are not measured; a key's `frame_index` is the last frame passed to `imshow` before the `waitKeyEx` call that returned the key, and no display offset is assumed.
- **Other measurement limits.** `failed_read_attempts` counts unsuccessful read calls, not dropped frames. `time.monotonic` is believed, but not verified, not to advance during system sleep; the summary tool flags a wall-clock mismatch above 2 s. Loop intervals include logging overhead and are not comparable with the Phase 1 viewer.
- **Durability.** A committed selection survives an app crash, not a power loss. SIGTERM, SIGHUP, SIGKILL or a power loss leave a file without `session_end`, which the summary tool reports as incomplete.
- **Phase 3 is not verified on the device.** The detector is tested only with fakes, synthetic arrays and synthetic model bytes. The model file was checked and run on synthetic input outside the application (no camera: a forward-only check and the probe of the implemented code); its speed inside the application, its effect on the display-loop rate, the age of its labels and the labels it gives for objects held up to the camera are unknown until the owner's runs in Terminal.app. Published accuracy figures for YOLOX-S come from COCO photographs and do not carry over to this setup.
- **No detector accuracy on its own.** Because no images are stored, the detector's accuracy in isolation is not measured; the planned measure (presented-object selection accuracy in live cued trials) depends on how the object is held and cannot separate detector errors from alignment errors.
- **Detector limits.** Only the 80 COCO classes; `person` is always excluded; the label shows the smallest detected box that contains the reticle centre, so a small false detection at the centre wins; thresholds are provisional engineering defaults; the detector shares the CPU with the video loop; whether macOS Center Stage moves the camera's field of view in OpenCV capture is not verified.
- **What Phase 2 cannot answer.** The Phase 2 check consisted of two single-developer, single-hardware exploratory self-test sessions, so bias is possible. Hypothesis H-T4 cannot be tested until a protocol defines no-intent periods; user latency and missed selections need cues (Phase 5); target identity needs the detector (Phase 3, in progress). The built-in camera faces the user, so bringing an object under the reticle may be impractical (an open question from the research plan).
- **Nothing beyond Phases 1 to 3 exists.** Object detection exists only as the optional Phase 3 detector, not yet run with the camera. There is no focus assistance, eye tracking, EEG processing or BCI integration. No experiment has been run and no experimental data exists (the two Phase 2 session files of 2026-11-23 are exploratory developer self-tests, not participant data and not under a protocol).
- **Private repository.** Git runs on branch `main`. Since 2026-12-09, at the owner's request, it has one remote, a private GitHub repository, pushed to only when the owner asks; there is no continuous integration and nothing has been published. Model weights and session files are git-ignored and never pushed.

## Research Roadmap

Each step is gated by validation of the previous one. Work does not move to the next phase automatically. Phase 2 is done (confirmed by the user on 2026-11-23), Phase 3 is in progress, and **everything after Phase 3 is tentative** and may change, be reordered or be dropped depending on results.

| Phase | Scope | Status |
| --- | --- | --- |
| Phase 0: Environment inspection & initialization | Inspect the development environment and initialize the repository and virtual environment. | DONE |
| Phase 1: Camera system | Live video, measured FPS, Q/ESC exit. | DONE (live video, visible FPS and Q/ESC exit confirmed by the user on 2026-11-22); the camera test was refactored in Phase 2, and the user re-confirmed it live on 2026-11-23. |
| Phase 2: Target selection | Fixed central reticle (crosshair), the F key as an experimental proxy for a voluntary focus intention, local event logging (session files under `data/sessions/`, never committed). | DONE (confirmed by the user on 2026-11-23): code written, hardware-free automated tests pass, device verified through the session log of an exploratory developer self-test, and confirmed by the user; some details were not separately reported (see [Current Proof of Concept](#current-proof-of-concept)). |
| Phase 3: Visual object detection | A local, Apple-Silicon-compatible detector to identify the object under the reticle: YOLOX-S from the OpenCV Zoo on the CPU, optional (`--model`); weights are never committed. | IN PROGRESS (authorized, design and model download approved on 2026-11-23): code written and hardware-free automated tests pass; model file downloaded and verified; level 3a done on synthetic input without a camera; the owner's live runs with the camera (levels 3b and 4) are pending |
| Phase 4: Focus mode (tentative) | Candidate target-specific assistance (for example highlighting, magnification, contrast enhancement or de-emphasis of distractors around the selected target) plus metrics. Which assistance helps, if any, is an open question. | Not started |
| Phase 5: Pilot experiment (tentative) | A pilot experiment following `RESEARCH_PLAN.md`, still using the keyboard proxy. Requires informed consent and appropriate ethics review before any participant data is collected. | Not started |

Later exploratory tracks (tentative). Each enters through `IDEAS_BACKLOG.md` and the idea lifecycle, and none is planned for implementation yet:

- Eye tracking.
- Non-invasive EEG acquisition and offline classification of voluntary intention.
- BCI integration.
- Topics not yet imagined.

Any of these tracks that involves people (for example EEG recordings) is subject to the same requirement of informed consent and appropriate ethics review. Invasive neural interfaces are not part of this roadmap: they remain only a subject of specialized clinical research by qualified institutions, never personal experimentation, and are never implemented here (see [Boundaries](#boundaries)).

## Privacy

- Phase 1 records, saves and transmits nothing. It processes frames in memory, runs locally and uses no network or cloud service. A test checks that the camera test writes no file, and another that no source file references OpenCV's image or video writing APIs; the absence of network calls is a property of the code, and since Phase 3 a test also checks that no module under `src/` imports a network module (see below).
- Phase 2 writes one local session file per run unless `--no-log` is given, and never stores images, pixel values or video (see [Session files and privacy](#session-files-and-privacy)). It runs locally, calls git only locally and read-only, and transmits nothing.
- Phase 3 (the optional detector) processes frames in memory only, on this Mac's CPU, and stores no image, crop or model output; `person` is never shown or logged. The model file is read from `models/` only after its size and SHA-256 have been checked; the program contains no download code. Since Phase 3, a test fails if any module under `src/` imports a network or deserialiser module (for example `socket`, `http`, `urllib`, `ssl` or `pickle`); git is still run locally as a separate program.
- Experimental data is private by default. Everything under `data/` is git-ignored except the `.gitkeep` placeholders, and session files under `data/sessions/` are never committed.
- Data from human participants may be collected only with their informed consent and after appropriate ethics review, and is kept local.
- `.gitignore` also excludes the virtual environment, caches, editor folders, `.env` and other local or sensitive configuration, keys, temporary files and logs, camera recordings and captures, video files, and downloaded or generated model weights (including the root folder `models/`).
