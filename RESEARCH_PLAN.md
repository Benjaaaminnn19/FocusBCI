# FocusBCI Research Plan

**Track:** IDEA-000, Voluntary Targeted Attention Interface (idea status: RESEARCHING)
**Plan version:** 0.2.0 (draft; a plan revision, see [Document History](#document-history); internal integrity review only, no external scientific review; not pre-registered)
**Date:** 2026-11-23
**Data collected under this plan:** none under a protocol (no protocol has been frozen; the Phase 3 protocol in `experiments/IDEA-000/` is an unfrozen draft). Two exploratory developer self-test sessions of Phase 2 (2026-11-23) exist only as local session files, which are never committed; they are not participant data and test no hypothesis. No Phase 3 session data exist.

> This plan describes research that has **not been carried out yet**. It contains no research
> results: the only measured values in it are descriptive values from the two exploratory
> developer self-test sessions of Phase 2 (2026-11-23) and from two Phase 3 engineering checks of
> the model file on synthetic input (2026-11-23, no camera: a forward-only check before the code
> was written and the probe of the implemented code), none of which tests a hypothesis.
> Every hypothesis below is untested by this project. The keyboard key F is an experimental
> **proxy** for a voluntary focus intention; it is a deliberate key press, **not** detection of
> thoughts or of any neural signal.

---

## About This Document

### Purpose

This document defines the research question, testable hypotheses, variables, experimental
design, metrics and integrity rules for the first FocusBCI track (IDEA-000). It is the protocol
that Phase 5 (pilot experiment) follows. It is versioned with the repository; any change after
data collection has started is recorded as a deviation (see [Scientific Integrity](#scientific-integrity)).
Version 0.2.0 is recorded as a plan revision, not a deviation, by the project owner's ruling of
2026-11-23 (decision O6 (a)): it was approved before any Phase 3 data existed, and the Phase 2
self-test sessions test no Phase 3 hypothesis.

### Evidence labels and verification levels

This plan uses the evidence labels and verification levels defined in `CLAUDE.md`:

| Label | Meaning (summary) |
| --- | --- |
| IMPLEMENTED | Exists in this repository's code and has been tested here (how it was tested and the verification level reached are stated). |
| DEMONSTRATED | Established by peer-reviewed external evidence, not by this project. |
| HYPOTHESIS | A testable, falsifiable claim not yet tested by this project. |
| SPECULATIVE | A long-term concept without a current evidence base or a clear technological path. |

Verification levels for a phase: (1) code written, (2) automated tests passed, (3) device/hardware
verified, (4) observed and confirmed by the user. Levels are never skipped or merged.

### Status at a glance

| Phase | Name | Status |
| --- | --- | --- |
| Phase 0 | Environment inspection & initialization | DONE |
| Phase 1 | Camera system (live video + measured FPS + Q/ESC exit) | DONE (live video, visible FPS and Q/ESC exit confirmed by the user on 2026-11-22); the camera test refactored in Phase 2 was re-confirmed live by the user on 2026-11-23 |
| Phase 2 | Target selection (central reticle + F key proxy + local event logging) | DONE (working target-selection app and a final selection counter of 6, matching the 6 logged selections, confirmed by the user on 2026-11-23); the items the user did not report are listed under level 4 below |
| Phase 3 | Visual object detection (local, Apple-Silicon-compatible detector) | IN PROGRESS (design approved at stop point S1 on 2026-11-23; code at verification level 2; model file downloaded and verified; level-3a checks on synthetic input measured, a load check before the code was written and a probe of the implemented code; levels 3b and 4 pending, see below) |
| Phase 4 | Focus mode (candidate target-specific assistance + metrics) | Tentative; not started |
| Phase 5 | Pilot experiment following this plan, still using the keyboard proxy | Tentative; not started |

Phases 4 and 5 are tentative, and each phase is gated by validation of the previous one. Phase 2
was confirmed by the user on 2026-11-23. Phase 3 started on 2026-11-23 with the project owner's
authorization, and its design and the model download were approved the same day (see below).

Phase 1 verification levels:

| Level | Status |
| --- | --- |
| 1. Code written | Reached: `src/vision/camera.py`, `src/vision/fps.py`, `src/camera_test.py`. |
| 2. Automated tests passed | Reached: hardware-free `unittest` suite in `tests/` (fake capture device, fake clock and fake OpenCV window calls), all passing at the time of writing. It covers the camera layer, the FPS meter, the overlay, argument parsing, the headless probe, the live window loop and the exit paths of the program entry point (`main()`); it does not exercise the real camera, the real window or real key presses. Run with `.venv/bin/python -m unittest discover -s tests -v`. |
| 3. Device/hardware verified | **Reached on 2026-11-22** through the user's own live run (see level 4). The agent could not reach it: when Python was launched from Claude Code's shell, macOS attributed the camera request to the Claude Code command-line bundle, which declares no camera usage description; OpenCV reported "not authorized to capture video (status 0)" and the device was not opened. |
| 4. Observed and confirmed by the user | **Reached on 2026-11-22:** the user ran `src/camera_test.py` from their own terminal on this Mac and confirmed live video, a visible FPS indicator and the window closing with Q or ESC (command: `.venv/bin/python -m src.camera_test` from the repository root, run outside the agent's shell). Not reported, and therefore not recorded: the FPS value, the probe output, closing the window with the mouse, minimizing it, and Ctrl+C on the real device. |

The Phase 1 levels 3 and 4 above are a historical record of the code as it was on 2026-11-22. In
Phase 2, with the project owner's approval, the shared overlay, window and CLI helpers of
`src/camera_test.py` were moved to `src/ui/` and `Camera.failed_reads` was added (additive). The
overlay is pixel-identical to Phase 1 (a test compares SHA-256 hashes recorded from the
pre-refactor code) and the Phase 1 tests are unchanged and pass. The only user-visible change:
argparse's error for a non-integer value names `positive_int` / `non_negative_int` instead of
`_positive_int` / `_non_negative_int` (exit code 2 unchanged). Because the code changed after the
user's confirmation, the refactored camera test fell back to level 2. On 2026-11-23 the user ran
it live again from Terminal.app (`.venv/bin/python -m src.camera_test`) as a regression check and
confirmed that it works (instructed checks: live video, the FPS indicator and closing with Q or
ESC), so the current camera test is again at levels 3 and 4. No FPS value was reported.

Phase 2 verification levels:

| Level | Status |
| --- | --- |
| 1. Code written | Reached: `src/target_selection.py`, `src/selection/` (reticle, F-key filter), `src/session/` (schema, event log, metadata, summary tool), `src/ui/` (shared overlay, window and CLI helpers). |
| 2. Automated tests passed | **Reached on 2026-11-23:** hardware-free `unittest` suite (fakes in `tests/fakes.py`: clock, window, camera, git runner, faulty writer), passing, also with `-W error -X dev` and with plain `python -m unittest`. It covers the reticle geometry and drawing, the refractory filter, the session writer and the preflight, the metadata allowlist and git failures, every validator rule and the summary text, the app loop (write order, latency path, key-pass cap, feedback, frame-size change, every exit path, `--no-log`) and the extraction contract. Every test session file is synthetic and written to a temporary folder; a guard checks that the real `data/sessions/` is untouched. In a mutation check, each of a set of deliberately inserted plausible bugs was caught by the suite. Not covered: the real camera, the real window and its keyboard focus, real key presses, macOS key repeat, real disk errors. |
| 3. Device/hardware verified | **Reached on 2026-11-23** through the user's own live runs from Terminal.app (see level 4). Established by the two session logs, read only through the summary tool: the app opened the real camera and the delivered resolution was 1920x1080; the display loop ran at about 30 frames/s (mean display-loop rate computed from frame timestamps, not the FPS shown on screen); both files are complete with no issues and ended with Q (`quit_key`, exit code 0); the session files are git-ignored. In session 2 the app logged the F events, applied the refractory filter and wrote the commit records. Earlier the same day the agent ran `.venv/bin/python -m src.target_selection` from its own shell: the logging preflight passed with the real git (session files confirmed git-ignored), then the camera open failed as expected (macOS does not authorize capture from Claude Code), exit 4, and no session file was created; that run was not device verification. |
| 4. Observed and confirmed by the user | **Reached on 2026-11-23:** the user ran `.venv/bin/python -m src.camera_test` (regression check after the refactor) and `.venv/bin/python -m src.target_selection --lighting typical` in Terminal.app and confirmed that both live tests worked. In the first logged run (session 1, about 10 s, no F presses) the user quit after about 10 s without pressing F, so the F feedback could not have been observed in it. The user repeated the run with the full routine (session 2, about 34 s: click the video window, about 10 s without presses, 5 slow single taps of F at least 1 s apart, one hold of F for about 2 s, about 2 s wait, Q) and confirmed that the "Selections" counter ended at 6, which equals the 6 accepted selections in the log. Not reported, and therefore not recorded: the amber highlight with thicker corner marks on each tap, how many counter increments the hold produced, that every label, including the bottom ones, was visible (the user read the counter in the bottom-right status label, so at least that label was visible), the FPS value on screen, and the printed file name. Whether the user also made an unlogged (`--no-log`) practice run is unknown. |

Phase 2 cross-check (`CLAUDE.md` section 13, Phase 2 completion record, item 3), made by the agent from the summary tool's
output for both session files (no raw session file was read): status complete with no issues, yes
(both sessions); end reason `quit_key`, yes (both); exit code 0, yes (both); accepted selections
equal to the user's counter, 6 = 6 (session 2); rejected = raw - accepted, 29 = 35 - 6
(session 2); first F about 10 s after the first poll, **no**: 18.4 s in session 2, because the
user waited longer than the routine asked (a deviation from the routine, not an error). The
descriptive values of both sessions, with the commit and plan-version notes, are under
[Dependent Variables](#dependent-variables).

Phase 3 (IN PROGRESS). The phase adds an optional, local, CPU-only object detector to the
target-selection app (`--model`, off by default; without it the app behaves and logs exactly as in
Phase 2): when the detector is on, each accepted F logs which COCO object class, if any, lay under
the reticle centre in the frame shown at that moment. The model is YOLOX-S from the OpenCV Zoo
(`object_detection_yolox_2022nov.onnx`, Apache-2.0), run with OpenCV's DNN module; no new
dependency was added. No image or video is stored, and the class `person` is never shown, logged
or counted. Stop points, each confirmed by the owner: **S1** design and download approval (done
on 2026-11-23); **S2** code with passing automated tests, then device checks (levels 3 and 4);
**S3** descriptive report of the exploratory runs, after which the owner fixes the numbers and the
trial design, rules on the cue scope and commits the protocol as v1.0; **S4** confirmatory runs and
the Phase 3 report. This revision (0.2.0) is to be committed by the owner before any exploratory
Phase 3 run (not committed at the time of writing).

Owner decisions at S1 (2026-11-23, all option (a)):

| Decision | Content |
| --- | --- |
| O1 | Design scope approved: the optional detector inside the target-selection app, CPU only, no new packages, no images stored, `person` never shown or logged, AGPL-licensed models excluded, and the engineering defaults of the design. |
| O2 | Download of the YOLOX-S model file approved (done; see level 3 below). |
| O3 | The detector's accuracy in isolation is **not measured** in Phase 3, because it would need stored, labelled frames, which the owner's rule forbids. H-T1 is measured later at system level ("presented-object selection accuracy") with live cued trials that store no frames; whether those trials run in Phase 3 or Phase 5 is the owner's ruling at S3. |
| O4 | H-T3 gains a result-age criterion: it passes only if both the display-loop-rate criterion and the result-age criterion hold (see [H-T3](#technical-feasibility-hypotheses-rq-t)); the numbers are fixed at S3. |
| O5 | Pilot rule: exploratory Phase 3 data may inform numeric thresholds only, and this is disclosed (see [Hypothesis](#hypothesis)). |
| O6 | This change of the plan is recorded as a revision, not a deviation (see [Purpose](#purpose)). |

Phase 3 verification levels:

| Level | Status |
| --- | --- |
| 1. Code written | Reached on 2026-11-23: `src/detection/` (verified model loading, YOLOX output decoding, pure-Python non-maximum suppression, the object-under-reticle rule, a background worker thread and the OpenCV DNN runtime), `src/session/detection_schema.py` (the shared detector constants), the level-3a probe `src/detector_probe.py`, and additive changes to `src/target_selection.py` (`--model`, `--hide-target-label`, exit code 6), `src/session/schema.py`, `src/session/summary.py` and `src/ui/overlay.py`. |
| 2. Automated tests passed | Reached on 2026-11-23: the hardware-free `unittest` suite passes, also with `-W error -X dev`. No test needs the model file, a camera, a window or the network: the detector and the worker are replaced by fakes, decoding is tested on synthetic arrays and the model-file checks on synthetic bytes in temporary folders. Covered: box geometry and the rule's boundary cases, suppression, decoding, the model-file checks (location, symbolic links, git-ignore answer, size, SHA-256), the worker hand-off with real threads, the app with the detector on (the logged target equals the drawn label, every target status, the exit-code-6 paths, no worker thread started by a startup failure, the worker joined after Q and Ctrl+C), the summary's detector lines and label guard, the overlay (pixel-identical to Phase 2 with the detector off), the layering, and static scans (no network or deserialiser imports, no model dumps, exactly one model-parsing call, from bytes). Not covered: the real model on camera frames, real inference speed, the real camera, window and key presses. |
| 3. Device/hardware verified | **Partly (level 3a: a feasibility check made before the code was written, and the probe of the implemented code after it).** The model file was downloaded on 2026-11-23 with the owner's approval from the pinned official URL (served by Hugging Face's CDN host `us.aws.cdn.hf.co` after one redirect); its size (35,858,002 bytes) and SHA-256 (`c5c2d13e59ae883e6af3b45daea64af4833a4951c92d116ec270d9ddbe998063`) matched the published values exactly; it is git-ignored by the `/models/` rule and not listed by `git status`. In the agent's shell, without a camera, `cv2.dnn.readNetFromONNX` parsed the verified bytes passed as a NumPy `uint8` buffer (opencv-python 5.1.0.95; load 0.046 s; `cv2.getNumThreads()` = 10), and a (1, 3, 640, 640) float32 input gave a (1, 8400, 85) float32 output. Forward time (`net.forward` only, no pre- or post-processing; synthetic random inputs; 20 runs after one warm-up): min 54.8 ms, median 55.8 ms, max 72.4 ms; first forward 66.3 ms. These values were measured in the agent's shell on synthetic input, not on camera frames and not inside the app, with no display loop running; they test no hypothesis (not H-T3). They imply (arithmetic only) that running the detector synchronously on every frame would hold the loop far below the about 30 frames/s of Phase 2, which supports the background-worker design. Probe of the implemented code (2026-11-23, run by the lead agent after the code was written): `.venv/bin/python -m src.detector_probe --model models/object_detection_yolox_2022nov.onnx --iterations 20` (defaults: synthetic 1920x1080 frames, 200 ticks), exit 0. Conditions: the agent's shell on the development Mac; no camera, no window and no display loop; synthetic input only (an all-zeros frame and a fixed numeric pattern, letterboxed to 640x640); on battery (53 %, discharging); other processes active (1-minute load average 5.21 before, 5.91 after). Output: model verified (size and SHA-256 matched, git-ignored); parse of the verified bytes plus warm-up on the main thread 0.109026 s (one measurement); output shape (1, 8400, 85), raw output dtype float32; runtime `opencv_dnn` with 10 threads (read from OpenCV); engine, backend and target left at the OpenCV defaults (`ENGINE_AUTO`, `DNN_BACKEND_DEFAULT`, `DNN_TARGET_CPU`): never set, and not queried. `detect()` time on the background worker thread, including pre- and post-processing: zeros n = 20, min 62.3 ms, median 66.4 ms, max 80.6 ms, 0 detections; pattern n = 20, min 65.8 ms, median 69.3 ms, max 204.9 ms, 0 detections. Main-thread tick intervals (5 ms sleep per tick), n = 200: min 5.02 ms, median 6.26 ms, max 6.35 ms with no worker thread yet; min 5.02 ms, median 6.28 ms, max 10.3 ms while the worker infers continuously. Peak resident set size of the probe process (`ru_maxrss`): 420,610,048 bytes. These values describe synthetic input in that process: they are not camera frames, not the app's display loop and not H-T3, and they test no hypothesis. An earlier, shorter probe run (`--iterations 3 --ticks 50`) was a functional check only. A later fix changed how the probe and the app start the worker thread (the thread is started only after the runner is stored) and did not change the detection code; the same command was then run once more on the final code on 2026-11-23, exit 0, under the same conditions except battery 25 % (discharging) and a 1-minute load average of 10.84 before and 10.53 after: parse plus warm-up 0.101359 s; `detect()` zeros n = 20, min 67.1 ms, median 75.4 ms, max 85.9 ms; pattern n = 20, min 92.8 ms, median 102.9 ms, max 110.9 ms; 0 detections; tick intervals median 6.26 ms (max 6.32 ms) with no worker and 6.28 ms (max 12.5 ms) with the worker busy; peak resident set size 419,135,488 bytes. The difference between the two runs shows that these times depend on the machine's load; neither run is a measurement of the app. The app with `--model` has not been run with the real model. **Level 3b** (the app with the camera and `--model`, run by the owner in Terminal.app): not reached. |
| 4. Observed and confirmed by the user | Not reached: the owner's level-4 routine in Terminal.app is pending. |

### Position in the idea lifecycle

| Lifecycle step | IDEA-000 status |
| --- | --- |
| 1. Register the idea | Done (registered as IDEA-000). |
| 2. Analyse scientific background | In progress (summarized in this plan; not a systematic review). |
| 3. Analyse technological feasibility | In progress (the Phase 1 camera code and the Phase 2 reticle, F-key and logging code are shared groundwork, not tests of any hypothesis in this plan; detector feasibility in progress: Phase 3 code at level 2 and level-3a checks on synthetic input (a load check of the model and the probe of the implemented code), no camera run yet). |
| 4. Define testable hypotheses | Drafted in this document (v0.1; H-T1 and H-T3 revised in v0.2.0). |
| 5. Design an experiment | Drafted in this document (v0.1); pilot not run. A draft Phase 3 protocol for H-T1 and H-T3, `experiments/IDEA-000/phase3_detector_protocol.md`, has every threshold and trial-design item marked TO BE FIXED BY OWNER and is not frozen. |
| 6. Independent prototype | Not started for the attention assistance. |
| 7. Tests and measurement of results | Not started. |
| 8. Integration into the system | Not applicable until justified by step 7. |

### Out of scope

IDEA-001 (Visual Perception & Neuroplasticity), IDEA-002 (AI-Assisted Cognitive Augmentation) and
IDEA-003 (Interactive Session Explorer & Smart-Lens Interface Simulation) are PROPOSED ideas and
are **not** tested by this plan. IDEA-003 would reuse this track's session data and reticle;
registering it changes neither this plan nor the IDEA-000 phase order. This plan makes no claim
about improving vision, memory, learning, intelligence or attention as a brain function. No brain
stimulation, no clinical procedure and no invasive technology is part of this plan.

---

## Research Question

The initial research question of FocusBCI is:

> **"Can a non-invasive system combine visual target information with a voluntary focus command to activate target-specific attentional assistance?"**

### Working definitions

| Term | Meaning in this plan |
| --- | --- |
| Non-invasive system | A laptop camera, software and a keyboard. Nothing touches or enters the body. |
| Visual target information | The part of the camera image under a fixed central reticle (Phase 2) and, from Phase 3 (optional, with `--model`), the object a local detector reports under the reticle centre. |
| Voluntary focus command | A deliberate press of the F key while the intended target is under the reticle. This is a **proxy** chosen for experimental control; it is not a neural signal and carries no information about brain activity. |
| Target-specific attentional assistance | A change to the displayed video that is applied to the selected target only (Phase 4 candidates: highlighting, magnification, contrast enhancement, de-emphasis of distractors around the target). "Attentional" describes the intended purpose of supporting the user's task; the system does not measure or alter attention in the brain. Which assistance helps, if any, is an open question. |

### Sub-questions

The question is split into two parts that are tested separately and in order:

- **RQ-T (technical feasibility):** Does the reticle + F key pipeline reliably associate the
  command with the intended target, quickly enough and with few unintended selections?
- **RQ-P (human performance):** In a defined visual task, does target-specific assistance change
  performance (reaction time and/or accuracy) relative to no assistance and to non-specific
  assistance?

RQ-P is only meaningful once RQ-T has been answered positively on the same hardware and software.
Replacing the keyboard proxy with a physiological signal is outside this plan version (see
[Future BCI Integration](#future-bci-integration)).

---

## Hypothesis

All hypotheses in this section are labelled **HYPOTHESIS**: none has been tested by this project.
Numeric thresholds are **not** fixed here, and no value is assumed now. Each threshold is written
into a versioned protocol under `experiments/` **before** the data that test it are collected:

- Technical thresholds (`p0`, minimum useful accuracy, `L_max`, `F_min`, the result-age bound
  `RA_max` and its percentile `q`, `R_max`): from the trial design, the requirements of the
  candidate task and exploratory engineering runs in Phases 2 and 3.
- Human-performance thresholds (significance level, smallest effect size of interest): from the
  Phase 5 pilot, frozen in the pre-registration.

Data used to choose a threshold are never reused to test the hypothesis that depends on it.

Pilot rule for Phase 3 exploratory data (owner decision O5 (a), 2026-11-23): the exploratory
Phase 3 runs (free selections, no cues, no trial list) may inform **numeric thresholds only**, for
example `max_result_age_s`, `F_min`, `RA_max`, percentile levels and the detector's thresholds; they
do not shape the trial design. The frozen protocol lists which values they informed. Confirmatory
data are collected only after the owner has committed the frozen protocol. Because the owner, as
developer and only participant, sees the object label during the exploratory runs and learns which
distances, grips and orientations work, this exposure is disclosed with any result.

### Background (context, not evidence for this system)

- DEMONSTRATED: in controlled laboratory tasks, cueing the location of an upcoming target changes
  detection speed (spatial cueing; Posner, 1980), and search among distractors becomes slower as
  the number of distractors grows for some target types (Treisman & Gelade, 1980).
- DEMONSTRATED: in gaze-based interaction, using the gaze itself as a selection command causes
  unintended selections, known as the "Midas touch" problem (Jacob, 1991).
- These findings make the hypotheses plausible but do **not** show that this system's assistance,
  on live camera video, has any effect. A positive result for H-P1 or H-P2 could largely reflect
  known cueing effects; H-P3 (comparison with non-specific assistance) is included to test whether
  the effect is specific to the selected target.

### Technical-feasibility hypotheses (RQ-T)

| ID | Hypothesis (H1) | Null hypothesis (H0) | Earliest phase | Threshold |
| --- | --- | --- | --- | --- |
| H-T1 | When the participant aligns the reticle with a cued target and presses F, the system's selected target matches the cued target at a rate above chance level `p0`. | Selection accuracy is less than or equal to `p0`. | Phase 3 or Phase 5 (needs object identity from the detector; whether the cued trials run in Phase 3 or Phase 5 is the owner's ruling at S3) | `p0` defined by the trial design (see the H-T1 note below: with one object held, `1/k` with `k` the number of cue categories, not of visible objects); a minimum useful accuracy is also pre-specified, because "above chance" alone is a low bar. |
| H-T2 | A pre-specified statistic (for example the 95th percentile) of the system latency, from the F key event registered by the application to the logged, committed selection, is below `L_max`. | That statistic is greater than or equal to `L_max`. | Phase 2 | `L_max` fixed before the confirmatory technical runs. |
| H-T3 | With the detector enabled on the reference hardware (Apple M4, macOS 27.0.1), both hold: (i) a pre-specified low percentile (for example the 5th) of the per-frame display-loop rate is at or above `F_min`, and (ii) the pre-specified `q`-th percentile of the per-frame result age over the displayed frames is at or below `RA_max`. | Statistic (i) is below `F_min`, or statistic (ii) is above `RA_max`. | Phase 3 | `F_min`, the rate percentile level and its computation method, `q` and `RA_max` fixed before the confirmatory technical runs. |
| H-T4 | During defined no-intent periods (free viewing, no cue), the rate of unintended selections is below `R_max` per minute. | The false activation rate is greater than or equal to `R_max`. | Phase 2 | `R_max` fixed before the confirmatory technical runs. |

Notes:

- H-T1 (revised in 0.2.0, decision O3 (a)): the built-in camera faces the user, so "aligns the
  reticle with a cued target" means "holds the cued object at the fixed reticle": the object is
  moved to the reticle, not a reticle pointed at the world. The measured quantity is
  **presented-object selection accuracy**, a system-level measure of the detector, the
  object-under-reticle rule, the participant's alignment and the lighting together. It is measured
  with live cued presentation trials that store no frames: a pre-generated trial list gives the
  cue, and the rule's output for the frame shown at the F press is logged. The scoring and
  exclusion rules are fixed by the owner in the Phase 3 protocol at S3 (proposed there: every
  output other than the cued label, including nothing at the centre, no result yet, a stale result
  or any other class, scores as incorrect). With one object held per trial and the cue balanced
  over `k` distinct categories, `p0 = 1/k`, where `k` is the number of cue categories, not the
  number of visible objects. The detector's accuracy in isolation is not measured in Phase 3,
  because it would need stored, labelled frames; H-T1 also cannot establish ground truth
  independent of the participant's compliance, or accuracy for a naive presenter. The trial design
  is fixed in the Phase 3 protocol.
- H-T3 (revised in 0.2.0, decision O4 (a)): with the detector running on a background thread, the
  display loop can stay fast while object labels lag, so smooth video with stale labels must not
  pass. Statistic form: (i) the per-frame display-loop rate is `1 / Δt`, with `Δt` between the
  `t_read_end_s` values of consecutive `frame` records, and a low percentile of it is compared with
  `F_min`; (ii) a displayed frame's result age is its `t_read_end_s` minus the `t_frame_read_end_s`
  of the detection result shown on it, reconstructed from the `frame` records and the
  `shown_from_frame_index` of the `detection` records, and its `q`-th percentile over the displayed
  frames is compared with `RA_max`. H-T3 passes only if both criteria pass. The numbers, the
  percentile computation method, the number and duration of runs, the warm-up exclusion and the
  power state are fixed in the Phase 3 protocol. For reference only, not a threshold: the two
  Phase 2 sessions had mean display-loop rates of 29.82 and 29.93 frames/s with logging and without
  a detector; the camera's own delivery rate was not measured.
- H-T4 is expected to be easy to satisfy with a keyboard. Its purpose is to establish a baseline
  for the Midas touch problem, against which any later selection method (dwell time, eye tracking,
  EEG) must be compared on the same metric.
- H-T4 data in Phase 2 (IMPLEMENTED; hardware-free tests and the user's live runs of
  2026-11-23, see [Status at a glance](#status-at-a-glance)): every raw F event is
  logged as a `focus_key` record with `accepted` and `reject_reason`, separately from the accepted
  selections, so data can be re-scored offline under another rule; the first and last poll times
  are logged, from which the summary tool derives the exposure time (last poll minus first poll).
  The Phase 2 app has no cues, so no-intent periods must be defined by a protocol before H-T4 can
  be tested. The refractory period (an F event less than it after the previous F event of any
  kind is rejected; default 500 ms, `--refractory-ms` 0 to 5000) is an engineering default for
  exploratory runs and must be frozen in a protocol before any confirmatory H-T4 run (see the open
  question on the refractory margin under [Current Limitations](#current-limitations)).
- H-T2 measures software latency only. Operational definitions (IMPLEMENTED in Phase 2, see
  [Status at a glance](#status-at-a-glance); stored in every session file under `definitions`): the **committed selection** is the moment the
  `os.write` call carrying the complete accepted `focus_key` line has returned (it survives an app
  crash, not a power loss; one `F_FULLFSYNC`, falling back to `fsync`, runs at close, never inside
  the loop); **`system_latency_s = t_commit_s - t_key_s`**, which covers the filter decision,
  record build, JSON serialization and one write, where `t_key_s` is the clock reading when the key
  was dequeued. It excludes OS input handling, the time the key waited in the queue (keys are
  polled once per displayed frame via `cv2.waitKeyEx`; for the first key of a poll the logged poll
  window `t_key_s - t_prev_poll_s` is an upper bound, except when the previous key pass stopped at
  the 8-key cap, which shows as a `focus_key` with `poll_rank` 7), display latency and capture latency, none of
  which software timestamps capture. Assistance-onset latency on screen (Phase 4) would need an
  external measurement (for example a photodiode or a high-speed camera) and is a separate, later
  hypothesis.

### Human-performance hypotheses (RQ-P)

These require a defined visual task (see [Experimental Design](#experimental-design)) and are
tested from Phase 5 onward, after RQ-T has been answered.

| ID | Hypothesis (H1) | Null hypothesis (H0) |
| --- | --- | --- |
| H-P1 | Task reaction time under target-specific assistance differs from reaction time under no assistance. | No difference in reaction time between target-specific assistance and no assistance. |
| H-P2 | Task accuracy under target-specific assistance differs from accuracy under no assistance. | No difference in accuracy between target-specific assistance and no assistance. |
| H-P3 | Reaction time and/or accuracy under target-specific assistance differ from non-specific assistance (the same image manipulation at the same strength, applied either to the whole frame or to a non-selected region of matched size; which of the two is fixed in the pre-registration). | No difference between target-specific and non-specific assistance. |
| H-P4 | Subjective workload differs between assistance conditions. | No difference in subjective workload between conditions. |

Notes:

- Hypotheses are two-sided by default, because assistance could also slow people down or distract
  them. A directional (one-sided) test may be used only if it is justified and written into the
  pre-registration before data collection.
- Reaction time and accuracy are analysed jointly to detect speed-accuracy trade-offs; a faster
  but less accurate condition is not reported as an improvement.
- A claim of "no meaningful effect" requires an equivalence test against a pre-specified smallest
  effect size of interest (Lakens, 2017); a non-significant difference alone is not evidence of
  absence.

---

## System Architecture

### Current non-invasive pipeline (IDEA-000, Phases 1 to 5)

Blocks in square brackets do not exist yet. The Phase 1 blocks and the three Phase 2 blocks
(reticle, F-key proxy, event log) have code; the Phase 2 blocks are tested with fakes (level 2)
and ran on the device in the user's live runs of 2026-11-23 (levels 3 and 4; see
[Status at a glance](#status-at-a-glance) for what was and was not reported). The Phase 3 object
detector (optional, `--model`) has code tested with fakes and synthetic arrays (level 2); it has
not yet run on camera frames.

```text
  +---------------------------+
  | Camera device             |  Phase 1 | IMPLEMENTED (unit-tested with a fake capture
  | built-in camera, OpenCV,  |          | device and fake clock); real device opened
  | AVFoundation backend      |          | on this Mac in the user's runs (2026-11-22,
  |                           |          | and 2026-11-23 after the Phase 2 refactor)
  +-------------+-------------+
                |
                v
  +---------------------------+
  | Frame (BGR) + live window |  Phase 1 | FPS meter, overlay, probe and window loop:
  | + measured FPS overlay    |          | IMPLEMENTED (unit-tested; window loop with a
  |                           |          | fake window); live video, FPS and Q/ESC exit
  |                           |          | confirmed by the user (2026-11-22);
  |                           |          | re-confirmed after the Phase 2 refactor
  |                           |          | (2026-11-23)
  +-------------+-------------+
                |
                v
  +---------------------------+
  | Central reticle           |  Phase 2 | IMPLEMENTED (unit-tested with synthetic
  | fixed square ROI at the   |          | frames); ran in the user's live runs
  | frame centre              |          | (2026-11-23); not separately reported
  +-------------+-------------+
                |
                v
  +---------------------------+
  | Object detector           |  Phase 3 | optional (--model); IMPLEMENTED at level 2
  | (optional, CPU, local)    |          | (fakes, synthetic arrays); not yet run on
  | YOLOX-S via OpenCV DNN    |          | camera frames; HYPOTHESIS (H-T1, H-T3)
  +-------------+-------------+
                |
                v
  +---------------------------+
  | F-key intention proxy     |  Phase 2 | IMPLEMENTED (fake window; real F presses
  | + refractory filter       |          | logged in the user's live run, 2026-11-23);
  |                           |          | a key press, NOT a neural signal;
  |                           |          | HYPOTHESIS (H-T2, H-T4), untested
  +-------------+-------------+
                |
                v
  +---------------------------+
  | Event log                 |  Phase 2 | IMPLEMENTED (fakes, temporary folders;
  | focusbci.session.v1       |          | two live session files, 2026-11-23);
  |                           |          | local files under data/sessions/,
  |                           |          | never committed
  +-------------+-------------+
                |
                v
  +---------------------------+
  | [Focus assistance         |  Phase 4 | not implemented; HYPOTHESIS (H-P1 to H-P4)
  |  + metrics]               |          |
  +---------------------------+
```

The F key is an input event, not a processing stage: for each accepted F event, the Phase 2 code
logs the frame index, the frame size, the reticle centre and the region-of-interest (ROI) box.
Without `--model` it knows nothing about what lies in the ROI. With `--model` (Phase 3), the
detector's latest result is cached once per loop iteration, the object-under-reticle rule is
applied to it, and an accepted F logs that same choice, so the logged target is by construction the
one drawn on that frame.

| Block | Phase | Implementation status | Evidence label | Location / how tested |
| --- | --- | --- | --- | --- |
| Camera device | 1 | Done; real device opened in the user's live runs (level 3; 2026-11-22, and 2026-11-23 after the Phase 2 refactor) | IMPLEMENTED (automated tests; user's live runs) | `src/vision/camera.py`: `Camera`, `CameraConfig`, `list_cameras`, `CameraError` / `CameraOpenError` / `CameraNotFoundError` / `CameraReadError`; AVFoundation backend on macOS; waits for the first valid frame within a timeout; retries failed reads for up to 2 s before reporting the camera as lost; separates "no camera at this index" (device enumeration, no capture) from permission or busy errors; idempotent open/release; context manager; read-only `failed_reads` counter of unsuccessful read calls (added in Phase 2, additive, unit-tested; both live target-selection sessions of 2026-11-23 logged 0 failed read attempts, so no non-zero count has been recorded on the device; non-zero counts are covered only by the tests). Tested in `tests/test_camera.py` with an injected fake capture factory, device lister, clock and sleep. Real device opened in the user's live run on 2026-11-22 and, with the refactored code, in the user's live runs on 2026-11-23. |
| Frame + live window + FPS | 1 | Done; live video confirmed by the user (level 4, 2026-11-22); refactored in Phase 2 and re-confirmed live by the user (levels 3 and 4, 2026-11-23) | IMPLEMENTED (automated tests, the window loop with a fake window; user's live runs of the pre-refactor code on 2026-11-22 and of the refactored code on 2026-11-23) | `src/vision/fps.py`: `FpsMeter` (frames / elapsed seconds over 0.5 s windows on `time.monotonic`, exponential smoothing across windows, `None` until a full window is measured). `src/camera_test.py` (shared overlay, window and CLI helpers in `src/ui/` since Phase 2): overlay title "FOCUSBCI — CAMERA TEST" top-left, FPS top-right ("FPS: --" until measured), "Q / ESC: quit" bottom-left; exits on Q, q, ESC or window close; headless `--probe-frames N` mode. Tested in `tests/test_fps.py` and `tests/test_camera_test_app.py` (fake window, fake camera; no real window or camera). On 2026-11-22 the user confirmed live video, a visible FPS indicator and the window closing with Q or ESC; the FPS value was not reported. On 2026-11-23 the user re-ran the refactored camera test and confirmed that it works (instructed checks: live video, the FPS indicator, closing with Q or ESC); again no FPS value was reported. |
| Central reticle | 2 | Done; ran inside the target-selection app in the user's live runs (2026-11-23); the user confirmed that the app works but did not separately report the reticle or its amber highlight | IMPLEMENTED (hardware-free automated tests, level 2; user's live runs, 2026-11-23); engineering component, no research claim on its own | `src/selection/reticle.py` (`Reticle`, `ROI_FRACTION = 0.2`, no CLI option), drawn by `src/ui/overlay.py` (`reticle_rects`, `draw_reticle`; filled rectangles only): crosshair with a central gap plus L-shaped corner marks on a square ROI centred on `(w // 2, h // 2)`, side 20 % of the shorter frame side, half-open box `[x0, y0, x1, y1)` in the delivered, unmirrored frame (origin top-left). Shown by `src/target_selection.py` (window `FOCUSBCI - TARGET SELECTION`). Tested in `tests/test_selection.py`, `tests/test_ui.py` and `tests/test_target_selection_app.py` (synthetic frames, fake window). |
| Object detector | 3 | In progress: code written and hardware-free automated tests passing (level 2); model file downloaded and verified; level-3a checks on synthetic input in the agent's shell, a load check and the probe of the implemented code (see [Status at a glance](#status-at-a-glance)); not yet run with the camera (levels 3b and 4 pending) | Code: IMPLEMENTED at level 2 (fakes, synthetic arrays, synthetic model bytes). Research claims: HYPOTHESIS (H-T1, H-T3) for this pipeline and hardware (general object detection is DEMONSTRATED in computer vision, for example Redmon et al., 2016) | `src/detection/` with shared constants in `src/session/detection_schema.py`; switched on with `--model models/object_detection_yolox_2022nov.onnx` in `src/target_selection.py`. YOLOX-S (OpenCV Zoo, Apache-2.0, 80 COCO classes, 640x640 input) run on the CPU by OpenCV's DNN module in a background thread that takes a new frame only when idle. At every start the file must lie directly in `models/` (no symbolic links), be git-ignored (fail-closed) and match the registered size and SHA-256; it is parsed from those same verified bytes. Rule: among detections with score at least 0.5 whose box contains the reticle centre pixel, the one with the smallest box area; `person` is dropped after the per-anchor class choice and is never shown, logged or counted. Thresholds are provisional engineering defaults until the protocol freezes them. The weights are never committed (`/models/` is git-ignored). Tested in `tests/test_detection_*.py`, `tests/test_model_file.py`, `tests/test_detector_probe.py`, `tests/test_target_selection_app.py`, `tests/test_session_summary.py` and `tests/test_ui.py`. |
| F-key intention proxy | 2 | Done; real F presses logged and filtered in the user's live run (levels 3 and 4, 2026-11-23) | Key handling and filter: IMPLEMENTED (hardware-free automated tests with a fake window and fake clock, level 2; user's live run, 2026-11-23: 35 raw F events, 6 accepted, 29 rejected; the user reported a final counter of 6). Research claims: HYPOTHESIS (H-T2, H-T4), untested | Keyboard event as a stand-in for a voluntary intention, not thought detection. `src/selection/focus_key.py` (`FocusKeyFilter`, `REFRACTORY_RULE`): F or f; an F event less than the refractory period after the previous F event of any kind (accepted or rejected) is rejected (default 500 ms, `--refractory-ms` 0 to 5000). `src/target_selection.py`: after each frame's `cv2.waitKeyEx(1)`, up to 8 queued keys are handled, each timestamped when dequeued; an accepted F turns the reticle amber with thicker corner marks for 0.4 s (one steady change, no flashing) and increments the on-screen selection counter. Tested in `tests/test_selection.py` and `tests/test_target_selection_app.py`. |
| Event log | 2 | Done; two session files from the user's live runs (level 3, 2026-11-23), both complete with no issues per the summary tool; the agent's cross-check found that the 6 logged selections match the final counter of 6 that the user reported (the user did not observe the log itself, so the event log stays at level 3) | IMPLEMENTED (hardware-free automated tests with fakes and a faulty writer, temporary folders only, level 2; two live session files, 2026-11-23) | `src/session/` (`schema.py`, `event_log.py`: `SessionLog`, `prepare_sessions_dir`; `metadata.py`; `summary.py`): format `focusbci.session.v1` (see [Data management and privacy](#data-management-and-privacy)); local session files under `data/sessions/` (git-ignored except `.gitkeep`). On by default; `--no-log` writes nothing. Tested in `tests/test_event_log.py`, `tests/test_session_metadata.py`, `tests/test_session_summary.py` and `tests/test_target_selection_app.py`. |
| Focus assistance + metrics | 4 | Not implemented | HYPOTHESIS (H-P1 to H-P4) | Candidate visual modifications of the selected target; which helps, if any, is open. |

Design notes for the current code (Phases 1 to 3):

- Nothing is recorded, saved or transmitted by the Phase 1 camera test (by design, verified by code
  inspection; a test checks that it writes no file). The Phase 2 app stores nothing but its event
  log, one local session file per session (none with `--no-log`); no image, pixel value or video is
  written (a test checks that no source file references image or video writing APIs). There is no
  network or cloud access; git is called locally and read-only.
- Separation of responsibilities: capture (`src/vision/camera.py`), measurement
  (`src/vision/fps.py`) and the user-facing applications (`src/camera_test.py`,
  `src/target_selection.py`) are separate modules. `Camera.read()` returns a BGR frame; the
  applications consume frames through minimal protocols (`FrameSource`, `SelectionFrameSource`).
  No interface beyond what the current phases need has been built, to avoid over-engineering.
- Phase 2 modules and layering: `src/selection/` (reticle geometry, F-key filter) and
  `src/session/` (schema, writer, metadata, summary tool) use the standard library only;
  `src/ui/` (overlay, window, CLI helpers shared by both apps) depends on OpenCV, NumPy,
  `src/selection` and `src/vision` (camera errors), never on `src/session` or an app; the apps
  depend on `src/ui`, `src/selection`, `src/session` and `src/vision`; `src/vision` has no window
  code. No module is named `logging` or `select`, which would shadow the standard library.
- Phase 3 modules and layering: `src/detection/` uses the standard library, NumPy (decoding and
  runtime only) and OpenCV (in `src/detection/opencv_dnn.py` only), and from `src/session` only
  the shared constants of `src/session/detection_schema.py`; `src/session` imports nothing from
  `src/detection`, and `src/ui`, `src/selection` and `src/vision` never import it. Only the
  application layer (`src/target_selection.py`, `src/detector_probe.py`) connects the detector to
  the reticle and injects the git check. With the detector on, frames still exist only in memory;
  a test fails if any module under `src/` imports a network or deserialiser module.
- The detector was added in Phase 3 as the separate package `src/detection/`, with its own tests
  and without rebuilding the camera layer. Future modules (assistance) will be added the same way
  when their phase starts.

### Long-term conceptual architecture (owner's vision): SPECULATIVE

The following chain is the long-term concept of the project owner. **As an integrated system it is
SPECULATIVE.** It is shown separately so that it is never confused with the current pipeline.

```text
  Smart Lens / Eye Tracking
          |
          v
  Visual Target Identification
          |
          v
  Brain-Computer Interface
          |
          v
  Voluntary Intention Classification
          |
          v
  AI Processing
          |
          v
  Target-Specific Focus Assistance
```

| Conceptual block | Current stand-in | Evidence status of the component |
| --- | --- | --- |
| Smart Lens / Eye Tracking | Central reticle (indicates where the camera points, not where the user looks) | External eye trackers: DEMONSTRATED as a research and interaction technology (for example Jacob, 1991). Eye tracking in a smart lens: SPECULATIVE for this project. |
| Visual Target Identification | Optional object detector (Phase 3, in progress; code at level 2) | General object detection: DEMONSTRATED. In this pipeline: HYPOTHESIS. |
| Brain-Computer Interface | F key | Non-invasive EEG BCIs for discrete selection in laboratory settings: DEMONSTRATED, with substantial limitations (Farwell & Donchin, 1988; Wolpaw et al., 2002). In this project: not started. |
| Voluntary Intention Classification | F key (the user decides when to press) | Classifying trained, task-bound EEG patterns (for example motor imagery): DEMONSTRATED in the laboratory (Pfurtscheller & Neuper, 2001). Offline classification of a voluntary selection intention from non-invasive EEG in this project's task: HYPOTHESIS, untested here (a later exploratory track). Decoding a spontaneous, untrained, general "I want to focus on this" intention: SPECULATIVE; this project knows of no established method. |
| AI Processing | Detector plus rule-based assistance (detector: Phase 3, code at level 2; assistance: Phase 4, not implemented) | HYPOTHESIS for this project. |
| Target-Specific Focus Assistance | Candidate visual modifications (Phase 4, not implemented) | HYPOTHESIS (H-P1 to H-P4). |

---

## Independent Variables

Levels marked "candidate" are proposals. Final levels are fixed from the pilot and written into the
pre-registration. To keep the design tractable, a single study manipulates few factors; the others
are held constant and recorded.

| Variable | Candidate levels | Role | Earliest phase |
| --- | --- | --- | --- |
| Assistance condition | (a) no assistance; (b) target-specific assistance; (c) non-specific assistance (same manipulation and strength, applied either to the whole frame or to a non-selected region of matched size; which of the two is fixed in the pre-registration) | Primary manipulated factor (within-subject) | Phase 4 / 5 |
| Assistance type | Highlighting, magnification, contrast enhancement, de-emphasis of distractors around the target | One type per study, chosen in the pilot; comparing types is a separate study | Phase 4 |
| Selection method | Reticle + F key (primary). Optional comparison, outside the current roadmap and only if the project owner approves its scope: reticle + dwell time without a key, to quantify the Midas touch problem. Other methods (eye tracking, EEG) only after they pass the idea lifecycle as separate tracks | Manipulated in technical studies (RQ-T); fixed to reticle + F key in Phase 5 | Phase 2 |
| Target size | Candidate: small / medium / large apparent size in the image (pixel area at a fixed distance) | Manipulated or stratified | Phase 3 / 5 |
| Target contrast | Candidate: low / high contrast against the background | Manipulated or stratified | Phase 3 / 5 |
| Clutter | Candidate: number or density of distractor objects in view | Manipulated or stratified | Phase 3 / 5 |
| Lighting | Candidate: dim / typical indoor / bright, described in the protocol (measured with a light meter if one is available, otherwise described categorically) | Controlled; manipulated only in robustness tests. Recorded in Phase 2 session files via `--lighting {dim,typical,bright,unspecified}` (default `unspecified`; enumerated only, no free text) | Phase 2 |

Held constant and recorded for every session: hardware (Apple M4, built-in camera), OS version,
software version (Git commit), camera index (`--camera-index`), requested camera resolution
(`--width` / `--height`) and the delivered resolution reported at start-up (the device may ignore
the request), viewing distance and screen brightness, background and scene layout. The Phase 2
app writes the OS name and version, the machine architecture, the git commit hash (with flags for
tracked changes and untracked files), the camera index, the requested and delivered resolution
and the lighting level into each session file; the hardware model (Apple M4), the camera model or
name, viewing distance, screen brightness, background and scene layout are not recorded by the app
(device names are never written).

Participant characteristics (recorded only as needed, under data minimization): corrected-vision
status (self-report), handedness, prior experience with the system. No names or other identifying
data are stored with session data.

---

## Dependent Variables

| Variable | Definition | How measured | Earliest phase |
| --- | --- | --- | --- |
| Target-identification accuracy (presented-object selection accuracy, H-T1) | Proportion of cued trials in which the logged target at the F press matches the cued category; system level (detector, rule, the participant's alignment and lighting together), not the detector's accuracy in isolation | Cued target per trial (from the pre-generated trial list) compared with the logged `target_status` and `target` of the `selection_commit` record; no frames stored | Phase 3 or Phase 5 (owner's ruling at S3) |
| Selection latency, user component | Time from cue onset to the F key event | Monotonic timestamps in the event log. The F key time (`t_key_s`) is logged since Phase 2; cue onset is not, because the Phase 2 app has no cues (cues need a protocol, Phase 5) | Phase 2 (F key time); cues: Phase 5 |
| Selection latency, system component | Time from the F key event registered by the application to the committed selection in the log | Logged per accepted F event: `system_latency_s = t_commit_s - t_key_s` in the `selection_commit` record (definition and exclusions under [H-T2](#technical-feasibility-hypotheses-rq-t)) | Phase 2 |
| False activation rate | Selections not preceded by a cue, or selections of a non-cued object, per minute and per trial (the Midas touch problem of unintended selection) | Event log during no-intent periods and cued trials. Since Phase 2 every raw F event is logged (`focus_key`, with `accepted` and `reject_reason`) together with the first and last poll times (exposure); no-intent periods need a protocol | Phase 2 |
| Missed selections | Cued trials in which no selection was registered within the trial window | Event log; needs cued trials (Phase 5), which the Phase 2 app does not have | Phase 2 (logging); cues: Phase 5 |
| Task reaction time | Time from the logged selection (F key event) to the task response, measured from the same reference event in every condition; assistance onset is logged separately so that onset delays can be checked and reported per condition | Event log; correct trials only for the primary analysis | Phase 5 |
| Task accuracy | Proportion of correct task responses | Event log | Phase 5 |
| Subjective workload | Workload ratings per condition | Candidate instrument: NASA-TLX (Hart & Staveland, 1988), raw or weighted form fixed in the pre-registration | Phase 5 |
| System frame rate | Display-loop and capture rates | Per-frame monotonic timestamps logged and analysed offline (the on-screen value from `FpsMeter` is smoothed and is for display only); capture rate without a window via `--probe-frames N`. Since Phase 2 one `frame` record per loop iteration (`t_read_start_s`, `t_read_end_s`, `t_gui_start_s`, `t_poll_s`); the summary tool reports a mean display-loop rate and n / min / median / max of loop intervals, descriptively | Phase 1 (display), Phase 2 (logged) |
| Frame interval jitter | Variability of intervals between consecutive frames | Per-frame timestamps in the `frame` records | Phase 2 |
| Detector inference time | Time per inference spent in the detector | Monotonic timestamps around the detector call on the worker thread: `t_infer_start_s` and `t_infer_end_s` in each `detection` record (IMPLEMENTED at level 2; the model load and warm-up time is logged separately in `session_start.detector`) | Phase 3 |
| Result age | Age of the detection result shown on a frame: the frame's `t_read_end_s` minus the `t_frame_read_end_s` of the inferred frame whose result is shown | Per displayed frame, reconstructed from the `frame` and `detection` records (`shown_from_frame_index`); at each accepted F also logged directly as `result_age_at_frame_s` and `result_age_at_key_s` (IMPLEMENTED at level 2) | Phase 3 |

Note: the Phase 1 camera test logs nothing. The Phase 2 app logs per-frame timestamps, every raw
F event, accepted selections and failed read attempts (IMPLEMENTED; level 2 with fakes, levels 3
and 4 in the user's live runs of 2026-11-23). With `--model`, the Phase 3 app also logs one
`detection` record per completed inference picked up by the display loop (counts and times only;
an inference still running, or completed but not yet picked up, when the session ends is not
logged) and the target fields at each accepted F (IMPLEMENTED at level 2; no Phase 3 session file
exists yet). No variable above has been measured under a protocol; the only measured session values
are the descriptive values of two exploratory self-test sessions, below (the Phase 3 level-3a
checks on synthetic input, a load check and the probe of the implemented code, are described under
[Status at a glance](#status-at-a-glance)). `failed_read_attempts_total` counts unsuccessful camera read calls (`Camera.read()`
retries them every 10 ms for up to `read_timeout_s`, default 2 s; exposed as `Camera.failed_reads`);
it is neither a count of dropped frames nor a stall duration. `t_poll_s` is not a display time, and
the `frame_index` of a key is the last frame passed to `imshow` before the `waitKeyEx` call that
returned it: the frame the user actually perceived is unknown and no offset is assumed. Loop
intervals include logging overhead and are not comparable with the Phase 1 viewer.

**Phase 2 live check, 2026-11-23 (descriptive values).** Each session below is a single-session
exploratory developer self-test, run and observed by the user on 2026-11-23: not under a protocol,
not participant data, and not a test of H-T2, H-T3, H-T4 or any other hypothesis (no threshold
exists). Values are the summary tool's aggregate output only; no raw session file was read. The
routine of each run is described under Phase 2 level 4 in [Status at a glance](#status-at-a-glance).
Timing rows give n / min / median / max in ms.

| Value | Session 1 (about 10 s, no F presses) | Session 2 (about 34 s, full routine) |
| --- | --- | --- |
| File status; issues; end reason; exit code | complete; none; `quit_key`; 0 | complete; none; `quit_key`; 0 |
| Schema; session kind; analysis role; plan version; protocol | `focusbci.session.v1`; `developer_self_test`; `exploratory`; 0.1.2; none | same as session 1 |
| Software | Python 3.12.15, OpenCV 5.1.0, NumPy 2.5.5 | same as session 1 |
| Configuration | refractory 0.5 s, feedback 0.4 s, lighting `typical`, delivered resolution 1920x1080 | same as session 1 |
| Exposure (last poll minus first poll) | 9.96687 s | 33.9529 s |
| Frames | 299 | 1018 |
| F events raw / accepted / rejected; other keys | 0 / 0 / 0; 0 | 35 / 6 / 29 (29 = 35 - 6); 0. Records: `focus_key` 35, `frame` 1018, `selection_commit` 6, `session_start` 1, `session_end` 1 |
| Failed read attempts | 0 | 0 |
| First F event after the first poll | no F event | 18.3869 s (the routine asked for about 10 s) |
| Mean display-loop rate from frame timestamps | 29.82 frames/s | 29.93 frames/s |
| Loop interval (consecutive `t_read_end_s`) | 298 / 25.6 / 33.5 / 79.1 | 1017 / 23.1 / 33.4 / 65.0 |
| Time blocked in `camera.read` | 299 / 5.9 / 13.6 / 38.2 | 1018 / 1.8 / 12.7 / 30.4 |
| `imshow` + first `waitKeyEx` | 299 / 14.4 / 19.5 / 38.8 | 1018 / 6.8 / 19.9 / 39.2 |
| System latency (`t_commit_s - t_key_s`, software only) | n = 0 (not available) | 6 / 0.071 / 0.112 / 0.139 |
| Poll window of rank-0 F events (`t_key_s - t_prev_poll_s`) | n = 0 (not available) | 35 / 16.3 / 21.9 / 30.2 (all 35 F events were the first key of their poll) |
| Gap of rejected F events to the previous F event | n = 0 (not available) | 29 / 63.5 / 96.0 / 482.2 |

Notes on these values:

- The 29.82 and 29.93 frames/s are mean display-loop rates computed by the summary tool from frame
  timestamps; they are not the FPS shown on screen, whose value was not reported.
- The poll window bounds when, within the preceding interval, the key reached the window queue; it
  is not a display time and not the physical press time. The system latency is software latency
  only (definition and exclusions under [H-T2](#technical-feasibility-hypotheses-rq-t)).
- Consistent with, but **not verified**: that the 6 accepted events are the 5 taps plus 1 for the
  hold, and that the 29 rejected events are macOS key auto-repeat during the hold. The summary
  gives only aggregates; which event came from which action is not known.
- Code identity: commit `746ed13` identifies the code exactly as it ran in both sessions (no file
  in `src/`, `tests/` or the four project documents changed after session 2 was recorded; checked
  by file modification times, not by a hash). The session files' own metadata records commit
  `7611b90` with tracked changes and untracked files present, because the Phase 2 code was not yet
  committed when it ran, so the commit stored in the files does not fully identify the code.
- Plan version: both sessions recorded plan version 0.1.2, which was current when they ran; the
  0.1.3 update changed no hypothesis, threshold or design. Since the 0.2.0 revision, new sessions
  record 0.2.0.
- The two session files are local under `data/sessions/` (git-ignored, mode 0600); on 2026-11-23
  the owner decided to keep them locally (no retention period is set).

---

## Experimental Design

### Stages

1. **Phase 1 validation (not an experiment).** The user runs the camera test from Terminal and
   confirms live video, visible FPS and a clean Q/ESC exit (verification levels 3 and 4; done on
   2026-11-22, and repeated on 2026-11-23 for the code refactored in Phase 2).
2. **Technical checks (Phases 2 and 3), self-testing.** The developer tests the reticle, F key
   logging and detector on the reference hardware (RQ-T). Exploratory runs are used to choose the
   thresholds `L_max`, `F_min` (with its percentile level), `RA_max` (with its percentile `q`) and
   `R_max`; separate, later runs test H-T1 to H-T4 against them.
   These are engineering measurements and are reported as such. The first two exploratory Phase 2
   self-test sessions were run on 2026-11-23 (descriptive values under
   [Dependent Variables](#dependent-variables)); no threshold has been set. In Phase 3 the
   exploratory runs are free selections (no cues, no trial list) reported descriptively, with no
   accuracy or agreement figure; under the pilot rule (O5) they may inform numeric thresholds only,
   and the confirmatory runs follow the frozen Phase 3 protocol.
3. **Pilot (Phase 5).** A small pilot following this plan, still using the keyboard proxy.
   No pilot data are collected, from the developer or anyone else, before appropriate ethics review
   and informed-consent procedures are in place (see [Ethics and consent](#ethics-and-consent)).
   Its purposes: check feasibility and the procedure, choose the assistance type and parameters,
   estimate variance for a power analysis,
   and fix the significance level and the smallest effect size of interest. **Pilot data are not
   used for confirmatory tests.**
4. **Confirmatory study (only if the pilot justifies it).** Run after a pre-registration that
   fixes the hypotheses, primary and secondary outcomes, sample size, exclusion rules and analysis
   plan.

### Design

- **Within-subject:** every participant completes all assistance conditions (no assistance,
  target-specific, non-specific).
- **Counterbalancing:** condition order is counterbalanced across participants (full
  counterbalancing or a balanced Latin square; the scheme is fixed in the pre-registration).
  Trial order within a block is randomized; target positions and properties are balanced across
  conditions.
- **Blocked or interleaved conditions:** to be decided in the pilot (blocked presentation reduces
  switching costs; interleaved presentation reduces expectancy effects) and fixed in the
  pre-registration.
- **Practice:** each session starts with a practice block that is excluded from analysis.
- **Blinding:** participants cannot be blind to visible assistance. The developer cannot be blind
  to the conditions either. This is reported as a limitation; instructions are standardized to
  reduce demand effects.

### Candidate task (to be fixed in the pilot)

A cued target-verification task: several objects or printed cards are placed in view of the
camera; a cue indicates the target for the trial; the participant brings the target under the
reticle and presses F; the assistance condition is applied; the participant then reports a
pre-defined detail of the target (for example a small printed symbol) using response keys other
than F. Ground truth (which target was cued and what the correct answer is) comes from the trial
plan, so no video needs to be stored to score the task.

Practical constraint, not resolved in Phase 2: the built-in camera faces the user, so bringing a
target under the reticle requires moving the object or the computer. Whether this is workable, or
whether a different camera arrangement is needed, is an open question; the Phase 2 code does not
answer it, and the Phase 2 live routine of 2026-11-23 did not include aligning a target with the
reticle, so it remains open until tried on the device.

### Sample size and analysis plan (candidate)

- Sample size is set by a power analysis based on pilot variance and the pre-specified smallest
  effect size of interest. No number is fixed now.
- Candidate analyses: mixed-effects models with random effects for participants (and targets
  where appropriate); a suitable model for reaction times (for example on log-transformed values
  or a generalized model) and a logistic mixed model for accuracy; correction for multiple
  comparisons across the primary hypotheses; effect sizes with confidence intervals; equivalence
  tests for claims of no meaningful effect.
- Exclusion rules (for example trials with logged system errors, or reaction-time outlier rules)
  are defined before data collection and applied without looking at condition results.
- Analyses not in the pre-registration are labelled exploratory.

### Pre-registration

Before confirmatory data collection, the hypotheses, thresholds, outcomes, sample size, exclusion
rules and analysis plan are frozen in a versioned protocol document under `experiments/`. Whether
it is also registered on a public registry (for example OSF Registries) is the project owner's
decision. Pre-registration follows the rationale described by Nosek et al. (2018).

### Ethics and consent

- **Self-testing** by the developer is limited to the technical checks of Phases 2 and 3
  (engineering measurements, documented under the same protocol). The Phase 5 pilot, including any
  participation by the developer, starts only after the review and consent procedures below are in
  place.
- **Any participant beyond self-testing** requires informed consent (purpose, procedure, data
  handled, right to withdraw at any time without consequence), prior review by an appropriate
  research ethics committee or institutional review board, and data handling that complies with
  applicable data-protection law. No other participant takes part before this approval exists.
- No clinical claims are made and no vulnerable populations (for example minors) are recruited
  under this plan.
- Visual stimuli that flash or flicker are avoided unless participants are screened for
  photosensitivity and the ethics review covers it.

### Data management and privacy

- All data stay local. Session files are written under `data/sessions/`, which is git-ignored
  except `.gitkeep`; raw session files are never committed, uploaded or sent to any cloud service.
  The only exception is the summary tool's aggregate output, which an AI agent may read under the
  owner's decision of 2026-11-23 (see the agent-access bullet below) and which is thereby sent to
  the model provider's servers.
- Participants are identified only by pseudonymous codes; names and contact details, if consent
  forms require them, are kept separately from session data and never in the repository.
- By default no video or images are stored. Storing frames is a separate protocol decision that
  requires explicit consent and a documented retention and deletion procedure. Recordings and
  captures are excluded by `.gitignore`.
- Storage on an encrypted disk is recommended. The retention period is defined in the protocol.
  The repository folder is not synced to iCloud or another cloud service (owner's statement; not
  checked by the agent).
- Implemented session format (Phase 2, IMPLEMENTED; two files from the user's live runs of
  2026-11-23 exist locally, both validated as complete with no issues by the summary tool):
  `focusbci.session.v1`, ASCII JSON Lines, one object per line, one file per session named
  `data/sessions/session_<YYYYMMDDTHHMMSSZ>_<6 hex>.jsonl` (UTC start time to the second). Every
  record has `seq` (0-based write order), `type` and `t_s` (write time). Record types:
  `session_start` (allowlisted metadata only: schema, random session id, phase,
  `session_kind = developer_self_test`, `analysis_role = exploratory`, this plan's version with
  protocol id and version null, clock information, definitions, configuration, git commit hash
  and two booleans for tracked changes and untracked files, Python, OpenCV and NumPy versions,
  platform, camera backend and delivered resolution, reticle geometry, focus key codes, privacy
  flags); `frame` (one per completed loop iteration); `focus_key` (one per raw F event);
  `selection_commit` (one per accepted F event); `reticle` (only if the frame size changes);
  `session_end` (reason, error class, exit code, counts, failed read attempts, first and last poll
  times, UTC end time). All `*_s` times are seconds since t0, the monotonic clock reading at file
  creation (t0 is not stored); the UTC wall clock is stored only at start and end, to the second.
  The definitions of the time base, the committed selection, the system latency, `frame_index`,
  `failed_read_attempts`, `t_poll_s` and `exit_code` are stored in each file under `definitions`.
- Never written to a session file: images, pixel values, video, device names, hostname, username,
  absolute paths, environment variables, exception text (stderr only; `error_class` is a class
  name), key codes other than F/f, participant data, free text. The app has no participant, notes
  or log-folder options.
- Phase 3 additions (IMPLEMENTED at level 2; only with `--model`, and files written without it are
  unchanged; still `focusbci.session.v1`, because every change is additive): `phase` 3;
  `session_start.detector` (model name, file base name, SHA-256, size, source URL, licence,
  runtime settings, thresholds, a hash of the class list, the excluded classes, the rule, the
  maximum result age, the scheduling, the warm-up duration, definitions and a privacy block); one
  `detection` record per completed inference picked up by the display loop (indices, times and the
  number of detections only; an inference still running, or completed but not yet picked up, when
  the session ends is not logged);
  in `selection_commit`, the target status, the target (class id, label, score, box) or null, the
  indices and ages of the result used, and the candidates (detections overlapping the ROI at that
  selection, for offline re-scoring); `session_end.detection_results`; end reason
  `detector_error`. Never written: frames, crops, ROI pixels, tensors or raw model outputs, paths of
  the model file other than its base name, and any detection of `person`, not even a count. The
  model file itself (`models/object_detection_yolox_2022nov.onnx`) stays local, is git-ignored and
  is never committed; it is downloaded again only with the owner's approval.
- File modes and preflight: each file is created exclusively (never overwritten) with mode 0600;
  `data/sessions/` is created with mode 0700 only if missing (an existing folder keeps its
  permissions). Before the camera opens, the app refuses with exit code 5 if `data/` or
  `data/sessions/` is a symbolic link or not a folder, resolves outside the repository, is not
  writable, or, inside a git work tree, git cannot confirm that session files are git-ignored
  (fail-closed). `--no-log` writes nothing (no folder, no git call, no file).
- Summary tool: `.venv/bin/python -m src.session.summary data/sessions/<file>.jsonl` validates a
  file (status complete, incomplete or invalid, with issues) and prints descriptive statistics
  only: counts, exposure, n / min / median / max of timing variables; no percentiles, thresholds or
  hypothesis tests. For files written with the detector on it adds detector lines (model, rule,
  result count, n / min / median / max of inference time and result ages, target-status counts and
  target-label counts); a label is printed only if it is a COCO class name that is not excluded, so
  `person` is never printed, and candidate labels are never printed.
- Retention: self-test session files stay local until the project owner decides after the Phase 2
  report; a file is deleted with `rm data/sessions/<file>` (the command is printed at exit).
  `git clean -x` or `git clean -X` would also delete session files. For the two session files of
  2026-11-23 the owner decided on the same day to keep them locally (no retention period is set).
- Agent access (owner decision, 2026-11-23): AI agents may run the summary tool on real session
  files and read only its aggregate output; they never read, print or search raw files under
  `data/sessions/`, and files of future participants are never read by agents, because whatever an
  agent reads is sent to the model provider's servers.

---

## Evaluation Metrics

| Metric | Summary statistic | Related hypothesis |
| --- | --- | --- |
| Selection accuracy | Proportion with 95% confidence interval (for example a Wilson interval), compared with chance `p0` and with the minimum useful accuracy | H-T1 |
| System selection latency | Median and pre-specified upper percentile (for example 95th); full distribution reported | H-T2 |
| User selection latency | Median and distribution, reported separately from the system component | Descriptive |
| Frame rate | Distribution of display-loop rate from per-frame timestamps (mean, median, lower percentile), with and without the detector | H-T3 |
| Frame interval jitter | Standard deviation and upper percentile of frame intervals | Descriptive |
| False activation rate | Unintended selections per minute and per trial; hit rate and false-alarm rate (signal-detection measures where the design allows) | H-T4 |
| Missed selections | Proportion of cued trials without a selection | Descriptive |
| Information transfer rate | Bits per selection and per minute, as commonly used in BCI research (see Wolpaw et al., 2002), so that the keyboard baseline can later be compared with other selection methods | Descriptive baseline |
| Task reaction time | Condition means and medians on correct trials; model-based contrasts between conditions | H-P1, H-P3 |
| Task accuracy | Proportion correct per condition; model-based contrasts | H-P2, H-P3 |
| Speed-accuracy | Joint reporting of reaction time and accuracy per condition | H-P1 to H-P3 |
| Subjective workload | Scores per condition | H-P4 |
| Presented-object selection accuracy (live cued presentation trials) | System level: detector × rule × the owner's alignment; phase per the owner's cue-scope ruling at S3 (Phase 3 or Phase 5) | H-T1 |
| Detector accuracy in isolation | Not measured in Phase 3, because it needs labelled stored frames, which the owner's rule forbids | Not applicable |
| Detector inference time | Inference time per frame on the reference hardware | H-T3 |
| Result age | Distribution and pre-specified `q`-th percentile of the per-frame result age over the displayed frames, with the detector on | H-T3 |

Success criteria:

| Threshold | Value |
| --- | --- |
| Chance level `p0` and minimum useful accuracy | To be fixed by the trial design before the confirmatory technical runs |
| `L_max` (system latency bound) | To be fixed before the confirmatory technical runs (Phases 2 and 3) |
| `F_min` (minimum frame rate), with the rate percentile level and its computation method | To be fixed before the confirmatory technical runs (Phase 3) |
| `RA_max` (result-age bound) and its percentile `q` | To be fixed before the confirmatory technical runs (Phase 3) |
| `R_max` (maximum false activation rate) | To be fixed before the confirmatory technical runs (Phases 2 and 3) |
| Significance level and smallest effect size of interest | To be fixed from the pilot and frozen in the pre-registration |

All metrics are reported per condition and per participant, including failed sessions and
excluded trials with the reason for exclusion.

---

## Current Limitations

- **The keyboard is not a neural signal.** The F key measures a deliberate motor action. Results
  obtained with it say nothing about decoding intention from the brain.
- **The webcam is not an eye tracker.** The reticle shows where the camera points, not where the
  user looks. The system cannot know what the user is attending to.
- **The detector is not verified on the device.** The Phase 3 detector exists as code at level 2
  (fakes and synthetic arrays). The model file parsed and ran on synthetic input in the agent's
  shell (level 3a), also inside the probe of the implemented code, but nothing has run on camera
  frames: its speed in the app, its result ages,
  its labels on held-up objects and its effect on the display-loop rate are unknown until the
  owner's runs in Terminal.app (levels 3b and 4). Published accuracy figures come from COCO images,
  not from held-up objects in front of this camera, and are not evidence for this setup.
- **Detector accuracy in isolation is not measured.** It would need labelled stored frames, which
  the owner's rule forbids. H-T1 measures presented-object selection accuracy at system level,
  which rests on the participant's compliance with the cue and cannot separate detector errors
  from alignment errors.
- **No cues and no protocol yet.** H-T4 cannot be tested until a protocol defines no-intent
  periods; user latency and missed selections need cues (Phase 5). H-T1 needs live cued trials
  (Phase 3 or Phase 5, by the owner's ruling at S3). The Phase 3 protocol is a draft with no
  thresholds.
- **Single camera.** One built-in MacBook Air camera: monocular (no depth), fixed field of view,
  facing the user. Aligning targets with the reticle may be impractical with this arrangement
  (open question, still open); for H-T1 the object is held up to the fixed reticle. Whether macOS
  Center Stage moves the field of view in OpenCV capture is not verified.
- **Self-exposure to the detector's labels.** The owner, as developer and only participant, sees
  the object label during the exploratory Phase 3 runs and learns which distances, grips and
  orientations work; this cannot be removed and is disclosed with any result.
- **Phase 2 rests on two exploratory self-test sessions.** On 2026-11-23 the user ran the
  target-selection app live twice (levels 3 and 4) and re-confirmed the refactored camera test.
  The evidence is two single-person exploratory developer self-test sessions, not under a
  protocol; the values are descriptive only. Not reported by the user: the amber highlight on
  each tap, the counter increments produced by the hold, the visibility of every label and the
  FPS value on screen. Which raw F events came from the taps and which from the hold is not known.
- **Phase 1 was validated by eye only.** On 2026-11-22 the user confirmed live video, a visible
  FPS indicator and the window closing with Q or ESC (levels 3 and 4), and on 2026-11-23 confirmed
  that the refactored camera test still works. No FPS value was reported either time, so no
  reference frame rate exists for the camera test (the Phase 2 display-loop rates include logging
  overhead and are not comparable with it), and the window loop is otherwise tested only with a
  fake window. Camera access fails when Python is launched from Claude Code's shell, so live
  tests must be run from Terminal.app (or another terminal app granted camera access). On the
  first run macOS shows a camera-permission dialog: click Allow, then run the command again. If
  access is enabled manually in System Settings > Privacy & Security > Camera, quit the terminal
  app (Cmd+Q) and reopen it before retrying. macOS privacy controls are never bypassed.
- **Timing precision is limited.** The on-screen FPS is a smoothed display value. In the current
  code, key presses are polled once per displayed frame via `cv2.waitKeyEx(1)` (plus a drain of
  queued keys), so the time a key waits before it is dequeued is bounded only by the poll window,
  roughly one frame interval; this wait is not part of `system_latency_s`, which is software
  latency only. OpenCV gives no
  event timestamp, no key-up event and no repeat flag, so the physical press time is unknown. The
  perceived frame and display and capture-to-display latency are not measured. `time.monotonic`
  is believed, unverified, not to advance during system sleep; the summary tool flags a
  wall-clock mismatch above 2 s. OpenCV's GUI is not a validated timing system for psychophysics;
  precise timing claims would need external validation.
- **Key input depends on window focus and keyboard layout.** Keys reach the app only while the
  OpenCV window has keyboard focus; HighGUI has no focus property, so lost presses are not
  detectable by the app. F is recognised by the character produced, which depends on the layout
  and modifiers; non-Latin input sources may never produce f. A held key cannot be told apart from
  rapid taps and yields more than one selection if the OS initial key-repeat delay is at least the
  refractory period; the app does not read the key-repeat settings.
- **Refractory margin (open question, not a finding about any hypothesis).** In session 2 the
  largest gap of a rejected F event to the previous F event was 482.2 ms, 17.8 ms below the
  500 ms refractory period; a rejected-to-previous gap just above 500 ms would have counted as an
  extra selection. If that gap is macOS's delay before key repeat starts (likely, not verified), a
  longer "Delay until repeat" setting would make a held F count as more than one selection. A
  read-only check of the macOS global preferences (nothing changed) found no custom
  `InitialKeyRepeat` or `KeyRepeat` value, so macOS default values are in use; the default values
  themselves were not verified. The 500 ms default is not changed on the basis of one session; it
  is recorded as an open question for the protocol phase (Phase 5) or for a later change the
  project owner approves.
- **Session log durability and meaning.** A committed selection survives an app crash, not a
  power loss. SIGTERM, SIGHUP, SIGKILL or power loss leave a file without `session_end` (reported
  as incomplete). Failed read attempts are not dropped frames. Phase 2 loop intervals include
  logging overhead and are not comparable with the Phase 1 viewer. `WINDOW_AUTOSIZE` may make the
  window larger than the screen at high resolutions (remedy: `--width` / `--height`).
- **Single developer and self-testing.** The developer writes the code and is the first test
  subject; the Phase 2 live check consisted of two single-person exploratory self-test sessions
  on a single machine (2026-11-23), so expectation effects and bias are possible. Participants cannot be blind to visible
  assistance.
- **Single hardware and OS configuration.** Only an Apple M4 with macOS 27.0.1 is in use; results
  may not generalize to other machines or cameras.
- **No ethics approval yet.** The pilot cannot start, and no participant beyond the developer's
  technical self-tests can take part, until review and consent procedures are in place.
- **Assistance is undefined.** The candidate assistance types are not implemented, and there is no
  evidence from this project that any of them helps.

---

## Future BCI Integration

**Status for this project: not started.** Integration of any physiological signal is not part of
Phases 1 to 5. Each candidate enters through `IDEAS_BACKLOG.md` as a new idea and follows the
8-step idea lifecycle (prototype under `experiments/`, offline analysis first, integration only if
justified). The integrated BCI version of this system is SPECULATIVE; the individual non-invasive
paradigms below are DEMONSTRATED in BCI research under laboratory conditions, with the limitations
listed.

### Principle

The keyboard proxy defines a measurable baseline. Any candidate signal that could replace the F
key must be evaluated on the same metrics (selection accuracy, latency, false activation rate,
information transfer rate) and compared against that baseline. No interface for this is built
until a candidate reaches that step of the lifecycle.

### Candidate non-invasive EEG paradigms

| Paradigm | Principle (DEMONSTRATED in BCI research) | Possible role in FocusBCI (HYPOTHESIS, untested here) | Known limitations |
| --- | --- | --- | --- |
| P300 / event-related potentials | A rare, attended stimulus elicits a characteristic event-related potential; used in BCI spellers (Farwell & Donchin, 1988) | Candidate objects highlighted in sequence; the object whose highlighting elicits the response is selected | Needs repeated stimulus presentations, so each selection is slow; requires calibration; detects attention to a presented stimulus, not a spontaneous intention; sensitive to artifacts |
| SSVEP (steady-state visual evoked potentials) | Looking at a stimulus flickering at a given frequency produces EEG activity at that frequency over visual areas; used in SSVEP-based BCIs (review: Vialatte et al., 2010) | Candidate objects tagged with different flicker frequencies | Flicker causes visual fatigue and carries a photosensitive-seizure risk (screening required); frequencies limited by the display refresh rate; flicker interferes with the visual task and with any visual assistance; usually requires looking at the target |
| Motor imagery (sensorimotor rhythms) | Imagined movements change sensorimotor EEG rhythms (Pfurtscheller & Neuper, 2001) | Imagined movement as a binary "select" command replacing the F key | Requires training; large differences between individuals, with some users unable to reach reliable control; low information transfer rate; unintended activations in self-paced use (the Midas touch problem again) |
| Passive BCI (mental-state estimation) | EEG features used to estimate states such as workload, without a deliberate command (Zander & Kothe, 2011) | Possible secondary measure of workload, not a selection command | Estimates are noisy and individual-specific; not a command channel |
| Hybrid gaze + confirmation signal | Laboratory prototypes combine eye tracking, to select the object of interest, with a BCI-based command that confirms the selection (for example Zander et al., 2011) | Eye tracking replaces the reticle; a separate signal confirms the selection | Requires an eye tracker (not available); inherits the limitations of both components |

General limitations of non-invasive EEG: low signal-to-noise ratio; artifacts from eye movements,
blinks and muscles; the need for per-user calibration; signals that change over time; variable
quality of consumer devices. None of these paradigms reads "thoughts" in a general sense: each
classifies specific, trained, task-bound signal patterns.

Prerequisites before any EEG work: a reviewed hardware choice, a separate protocol, ethics review
for any participant beyond self-testing, and privacy rules for neural data (treated as especially
sensitive, stored only locally under `data/`, never committed). Offline classification of
recorded data comes before any online use.

### Invasive approaches

Invasive neural interfaces are only a subject of specialized clinical research carried out by
qualified institutions under ethical and regulatory oversight. They are **never** a matter of
personal experimentation and are **never** implemented in this repository. This project does not
perform brain stimulation or any clinical procedure.

---

## Scientific Integrity

1. **No invented results.** Every number reported about FocusBCI comes from a logged measurement
   that can be traced to a session file, a protocol version and a software commit. No result,
   measurement, frame rate, accuracy figure or participant datum is written before it exists.
2. **Report negative and null results.** Failed runs, null effects, results contrary to the
   hypotheses and excluded data (with reasons) are reported with the same prominence as positive
   results.
3. **Use the evidence labels consistently.** Every claim carries IMPLEMENTED, DEMONSTRATED,
   HYPOTHESIS or SPECULATIVE as defined in `CLAUDE.md`. IMPLEMENTED always states how it was
   tested. A label is never upgraded without new evidence.
4. **Respect the verification levels.** Code written, automated tests passed, device verified and
   user-confirmed observation are reported separately and never merged. Automated tests with fake
   devices verify code behaviour, not hardware and not human performance.
5. **Pre-register confirmatory work.** Hypotheses, thresholds and the analysis plan are frozen
   before confirmatory data collection. Pilot data and confirmatory data are kept separate.
   Exploratory analyses are labelled as such. Undisclosed flexibility in data collection and
   analysis is avoided (Simmons et al., 2011).
6. **Version the protocol.** This plan and every protocol under `experiments/` are version
   controlled with Git and carry a version number and change history. Each session log records the
   protocol version and the software commit used (developer self-test files of Phases 2 and 3
   record this plan's version, with `protocol_id` and `protocol_version` null because no protocol
   has been frozen yet;
   when tracked changes are present, the stored commit does not fully identify the code, as in the
   two Phase 2 sessions of 2026-11-23, see [Dependent Variables](#dependent-variables)).
7. **Record deviations.** Any deviation from the protocol (date, description, reason, expected
   impact) is recorded in a deviation log next to the protocol and reported with the results (for
   the Phase 3 protocol: `experiments/IDEA-000/deviations.md`, no entry yet).
8. **No simulations presented as experiments.** Synthetic or fake data are used only to test code
   and are always labelled as such.
9. **Disclose bias.** Developer self-testing, lack of blinding and single-hardware testing are
   stated in every report.
10. **Protect privacy.** Data minimization, pseudonymous codes, local storage only, nothing under
    `data/` committed.
11. **Avoid overclaiming.** Reports use precise terms ("target-specific visual assistance",
    "keyboard proxy") and make no claims about improved vision, attention, memory or intelligence,
    or about detecting intention from the brain. In particular, no increase in IQ, perfect memory,
    direct knowledge transfer, "100 % focus" or correction of myopia, astigmatism or blindness is
    claimed or implied.

---

## References

Citations must be verified against the original sources before being relied on. On 2026-11-22 the
existence and bibliographic details (authors, year, title, venue) of each entry were checked with a
literature search, not by reading the full texts; the claims this plan attributes to them are short
summaries and must be checked against the originals. Entries list authors, year, title and venue
only; no identifiers or page numbers are given here.

- Farwell, L. A., & Donchin, E. (1988). Talking off the top of your head: Toward a mental
  prosthesis utilizing event-related brain potentials. *Electroencephalography and Clinical
  Neurophysiology*.
- Hart, S. G., & Staveland, L. E. (1988). Development of NASA-TLX (Task Load Index): Results of
  empirical and theoretical research. In P. A. Hancock & N. Meshkati (Eds.), *Human Mental
  Workload*. North-Holland.
- Jacob, R. J. K. (1991). The use of eye movements in human-computer interaction techniques: What
  you look at is what you get. *ACM Transactions on Information Systems*.
- Lakens, D. (2017). Equivalence tests: A practical primer for t tests, correlations, and
  meta-analyses. *Social Psychological and Personality Science*.
- Nosek, B. A., Ebersole, C. R., DeHaven, A. C., & Mellor, D. T. (2018). The preregistration
  revolution. *Proceedings of the National Academy of Sciences*.
- Pfurtscheller, G., & Neuper, C. (2001). Motor imagery and direct brain-computer communication.
  *Proceedings of the IEEE*.
- Posner, M. I. (1980). Orienting of attention. *Quarterly Journal of Experimental Psychology*.
- Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You Only Look Once: Unified,
  real-time object detection. *Proceedings of the IEEE Conference on Computer Vision and Pattern
  Recognition (CVPR)*. Cited as an example of the object detection field, not as a model choice.
- Simmons, J. P., Nelson, L. D., & Simonsohn, U. (2011). False-positive psychology: Undisclosed
  flexibility in data collection and analysis allows presenting anything as significant.
  *Psychological Science*.
- Treisman, A. M., & Gelade, G. (1980). A feature-integration theory of attention. *Cognitive
  Psychology*.
- Vialatte, F.-B., Maurice, M., Dauwels, J., & Cichocki, A. (2010). Steady-state visually evoked
  potentials: Focus on essential paradigms and future perspectives. *Progress in Neurobiology*.
- Wolpaw, J. R., Birbaumer, N., McFarland, D. J., Pfurtscheller, G., & Vaughan, T. M. (2002).
  Brain-computer interfaces for communication and control. *Clinical Neurophysiology*.
- Zander, T. O., Gaertner, M., Kothe, C., & Vilimek, R. (2011). Combining eye gaze input with a
  brain-computer interface for touchless human-computer interaction. *International Journal of
  Human-Computer Interaction*.
- Zander, T. O., & Kothe, C. (2011). Towards passive brain-computer interfaces: Applying
  brain-computer interface technology to human-machine systems in general. *Journal of Neural
  Engineering*.

---

## Document History

| Version | Date | Change |
| --- | --- | --- |
| 0.1 | 2026-11-22 | First draft, revised the same day after an internal scientific-integrity review (threshold timing, reaction-time reference event, test-coverage wording, two verified references added), then after a cross-document consistency review (pilot ethics wording aligned with `CLAUDE.md`), then aligned with the Phase 1 code revision that followed the code review (read timeout, device enumeration, window-loop tests). No data collected. Phase 1 at verification level 2. |
| 0.1.1 | 2026-11-22 | Status update only, no change to the research design: Phase 1 reached verification levels 3 and 4 after the user's live run (live video, visible FPS indicator, Q/ESC exit). No FPS value recorded; no data collected. |
| 0.1.2 | 2026-11-23 | Phase 2 implementation status: reticle, F-key proxy with refractory filter and local event log IMPLEMENTED at verification level 2 (hardware-free automated tests); levels 3 and 4 not reached; the camera test refactored with the owner's approval is back at level 2 until re-run. Added the operational definitions of the committed selection and of `system_latency_s`, the session file format `focusbci.session.v1`, the agent-access and retention rules, and the Phase 2 limitations. No change to hypotheses, thresholds or the experimental design. No data collected. |
| 0.1.3 | 2026-11-23 | Status and results update only, no change to hypotheses, thresholds or the experimental design: Phase 2 reached verification levels 3 and 4 and is DONE (confirmed by the user on 2026-11-23), with the items the user did not report listed; the refactored camera test was re-confirmed live by the user. Added the Phase 2 cross-check recorded in `CLAUDE.md` section 13 (Phase 2 completion record, item 3; first F at 18.4 s, not about 10 s), the descriptive values of two exploratory developer self-test sessions (not under a protocol, not participant data, no hypothesis tested) with the commit and plan-version notes, and the open question on the refractory margin. |
| 0.2.0 | 2026-11-23 | **Plan revision** (not a deviation, by the project owner's ruling O6 (a) of 2026-11-23: approved at the Phase 3 design stop point S1, before any Phase 3 data existed; the two Phase 2 self-test sessions test no Phase 3 hypothesis). Changes: in Evaluation Metrics, the row "Detector quality (Phase 3)" (accuracy on a labelled local evaluation set, which needs stored frames) is replaced by four rows: presented-object selection accuracy with live cued presentation trials (system level; H-T1; Phase 3 or Phase 5 by the owner's ruling at S3), detector accuracy in isolation (not measured in Phase 3, decision O3 (a)), detector inference time (H-T3) and result age (H-T3, decision O4 (a)); the earliest phase of H-T1 becomes "Phase 3 or Phase 5" (decision O3 (a), ruling at S3); H-T1 gains notes (the cued object is held at the fixed reticle; with one object held, `k` is the number of cue categories, not of visible objects; the scoring and exclusion rules are fixed in the Phase 3 protocol at S3); H-T3 gains a result-age criterion with its statistic form (decision O4 (a): a low percentile of the per-frame display-loop rate at or above `F_min` and the `q`-th percentile of the per-frame result age over displayed frames at or below `RA_max`; both must pass); in Dependent Variables the target-identification accuracy row is redefined as presented-object selection accuracy and a result-age row is added; the success criteria add `RA_max` with its percentile `q`, and the rate percentile level and its computation method for `F_min`; the technical thresholds chosen from exploratory runs (Hypothesis section and Stage 2) add `RA_max` with `q` and the percentile level of `F_min`; the pilot rule for Phase 3 exploratory data (decision O5 (a): numeric thresholds only, disclosed); the data-management bullet on stored frames no longer gives detector evaluation as an example. Status: Phase 3 IN PROGRESS (S1 approved; code at verification level 2; model file downloaded and verified; level-3a checks on synthetic input in the agent's shell, a load check before the code was written and the probe of the implemented code; levels 3b and 4 pending), with the Phase 3 session-format additions, a draft Phase 3 protocol (no thresholds) and a deviation log under `experiments/IDEA-000/`. No numeric threshold is set and no Phase 3 data have been collected; sessions from now on record 0.2.0. |
