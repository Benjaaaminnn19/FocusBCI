# FocusBCI Research Plan

**Track:** IDEA-000, Voluntary Targeted Attention Interface (idea status: RESEARCHING)
**Plan version:** 0.1.1 (draft; internal integrity review only, no external scientific review; not pre-registered)
**Date:** 2026-11-22
**Data collected under this plan:** none

> This plan describes research that has **not been carried out yet**. It contains no results.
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
| Phase 1 | Camera system (live video + measured FPS + Q/ESC exit) | DONE (live video, visible FPS and Q/ESC exit confirmed by the user on 2026-11-22) |
| Phase 2 | Target selection (central reticle + F key proxy + local event logging) | Tentative; not started |
| Phase 3 | Visual object detection (local, Apple-Silicon-compatible detector) | Tentative; not started |
| Phase 4 | Focus mode (candidate target-specific assistance + metrics) | Tentative; not started |
| Phase 5 | Pilot experiment following this plan, still using the keyboard proxy | Tentative; not started |

Everything after Phase 1 is tentative, and each phase is gated by validation of the previous one.

Phase 1 verification levels:

| Level | Status |
| --- | --- |
| 1. Code written | Reached: `src/vision/camera.py`, `src/vision/fps.py`, `src/camera_test.py`. |
| 2. Automated tests passed | Reached: hardware-free `unittest` suite in `tests/` (fake capture device, fake clock and fake OpenCV window calls), all passing at the time of writing. It covers the camera layer, the FPS meter, the overlay, argument parsing, the headless probe, the live window loop and the exit paths of the program entry point (`main()`); it does not exercise the real camera, the real window or real key presses. Run with `.venv/bin/python -m unittest discover -s tests -v`. |
| 3. Device/hardware verified | **Reached on 2026-11-22** through the user's own live run (see level 4). The agent could not reach it: when Python was launched from Claude Code's shell, macOS attributed the camera request to the Claude Code command-line bundle, which declares no camera usage description; OpenCV reported "not authorized to capture video (status 0)" and the device was not opened. |
| 4. Observed and confirmed by the user | **Reached on 2026-11-22:** the user ran `src/camera_test.py` from their own terminal on this Mac and confirmed live video, a visible FPS indicator and the window closing with Q or ESC (command: `.venv/bin/python -m src.camera_test` from the repository root, run outside the agent's shell). Not reported, and therefore not recorded: the FPS value, the probe output, closing the window with the mouse, minimizing it, and Ctrl+C on the real device. |

### Position in the idea lifecycle

| Lifecycle step | IDEA-000 status |
| --- | --- |
| 1. Register the idea | Done (registered as IDEA-000). |
| 2. Analyse scientific background | In progress (summarized in this plan; not a systematic review). |
| 3. Analyse technological feasibility | In progress (the Phase 1 camera code is shared groundwork, not a test of any hypothesis in this plan; detector feasibility open). |
| 4. Define testable hypotheses | Drafted in this document (v0.1). |
| 5. Design an experiment | Drafted in this document (v0.1); pilot not run. |
| 6. Independent prototype | Not started for the attention assistance. |
| 7. Tests and measurement of results | Not started. |
| 8. Integration into the system | Not applicable until justified by step 7. |

### Out of scope

IDEA-001 (Visual Perception & Neuroplasticity) and IDEA-002 (AI-Assisted Cognitive Augmentation)
are PROPOSED ideas and are **not** tested by this plan. This plan makes no claim about improving
vision, memory, learning, intelligence or attention as a brain function. No brain stimulation, no
clinical procedure and no invasive technology is part of this plan.

---

## Research Question

The initial research question of FocusBCI is:

> **"Can a non-invasive system combine visual target information with a voluntary focus command to activate target-specific attentional assistance?"**

### Working definitions

| Term | Meaning in this plan |
| --- | --- |
| Non-invasive system | A laptop camera, software and a keyboard. Nothing touches or enters the body. |
| Visual target information | The part of the camera image under a fixed central reticle (Phase 2) and, from Phase 3, the object a local detector reports under the reticle. |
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

- Technical thresholds (`p0`, minimum useful accuracy, `L_max`, `F_min`, `R_max`): from the trial
  design, the requirements of the candidate task and exploratory engineering runs in Phases 2 and 3.
- Human-performance thresholds (significance level, smallest effect size of interest): from the
  Phase 5 pilot, frozen in the pre-registration.

Data used to choose a threshold are never reused to test the hypothesis that depends on it.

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
| H-T1 | When the participant aligns the reticle with a cued target and presses F, the system's selected target matches the cued target at a rate above chance level `p0`. | Selection accuracy is less than or equal to `p0`. | Phase 3 (needs object identity from the detector) | `p0` defined by the trial design (for example `1/k` with `k` candidate objects visible); a minimum useful accuracy is also pre-specified, because "above chance" alone is a low bar. |
| H-T2 | A pre-specified statistic (for example the 95th percentile) of the system latency, from the F key event registered by the application to the logged, committed selection, is below `L_max`. | That statistic is greater than or equal to `L_max`. | Phase 2 | `L_max` fixed before the confirmatory technical runs. |
| H-T3 | With the detector enabled, a pre-specified statistic (for example the 5th percentile) of the measured display-loop rate on the reference hardware (Apple M4, macOS 27.0.1) is at or above `F_min`. | That statistic is below `F_min`. | Phase 3 | `F_min` fixed before the confirmatory technical runs. |
| H-T4 | During defined no-intent periods (free viewing, no cue), the rate of unintended selections is below `R_max` per minute. | The false activation rate is greater than or equal to `R_max`. | Phase 2 | `R_max` fixed before the confirmatory technical runs. |

Notes:

- H-T4 is expected to be easy to satisfy with a keyboard. Its purpose is to establish a baseline
  for the Midas touch problem, against which any later selection method (dwell time, eye tracking,
  EEG) must be compared on the same metric.
- H-T2 measures software latency only. The time from the physical key press to the application
  receiving it (OS input handling, and the fact that `cv2.waitKeyEx` is polled once per displayed
  frame) and the display latency are not captured by software timestamps. Assistance-onset latency
  on screen (Phase 4) would need an external measurement (for example a photodiode or a high-speed
  camera) and is a separate, later hypothesis.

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

Blocks in square brackets do not exist yet. Only the first two blocks have code.

```text
  +---------------------------+
  | Camera device             |  Phase 1 | IMPLEMENTED (unit-tested with a fake capture
  | built-in camera, OpenCV,  |          | device and fake clock); real device opened
  | AVFoundation backend      |          | on this Mac in the user's run (2026-11-22)
  +-------------+-------------+
                |
                v
  +---------------------------+
  | Frame (BGR) + live window |  Phase 1 | FPS meter, overlay, probe and window loop:
  | + measured FPS overlay    |          | IMPLEMENTED (unit-tested; window loop with a
  |                           |          | fake window); live video, FPS and Q/ESC exit
  |                           |          | confirmed by the user (2026-11-22)
  +-------------+-------------+
                |
                v
  +---------------------------+
  | [Central reticle]         |  Phase 2 | not implemented
  +-------------+-------------+
                |
                v
  +---------------------------+
  | [Object detector]         |  Phase 3 | not implemented; HYPOTHESIS (H-T1, H-T3)
  +-------------+-------------+
                |
                v
  +---------------------------+
  | [F-key intention proxy]   |  Phase 2 | not implemented; a key press, NOT a neural
  |                           |          | signal; HYPOTHESIS (H-T2, H-T4)
  +-------------+-------------+
                |
                v
  +---------------------------+
  | [Event log]               |  Phase 2 | not implemented; local files under
  |                           |          | data/sessions/, never committed
  +-------------+-------------+
                |
                v
  +---------------------------+
  | [Focus assistance         |  Phase 4 | not implemented; HYPOTHESIS (H-P1 to H-P4)
  |  + metrics]               |          |
  +---------------------------+
```

The F key is an input event, not a processing stage: at the moment of the key press, the system
will combine it with the current frame and what lies under the reticle, and log the result.

| Block | Phase | Implementation status | Evidence label | Location / how tested |
| --- | --- | --- | --- | --- |
| Camera device | 1 | Done; real device opened in the user's live run (level 3) | IMPLEMENTED (automated tests; user's live run) | `src/vision/camera.py`: `Camera`, `CameraConfig`, `list_cameras`, `CameraError` / `CameraOpenError` / `CameraNotFoundError` / `CameraReadError`; AVFoundation backend on macOS; waits for the first valid frame within a timeout; retries failed reads for up to 2 s before reporting the camera as lost; separates "no camera at this index" (device enumeration, no capture) from permission or busy errors; idempotent open/release; context manager. Tested in `tests/test_camera.py` with an injected fake capture factory, device lister, clock and sleep. Real device opened in the user's live run on 2026-11-22. |
| Frame + live window + FPS | 1 | Done; live video confirmed by the user (level 4) | IMPLEMENTED (automated tests, the window loop with a fake window; user's live run) | `src/vision/fps.py`: `FpsMeter` (frames / elapsed seconds over 0.5 s windows on `time.monotonic`, exponential smoothing across windows, `None` until a full window is measured). `src/camera_test.py`: overlay title "FOCUSBCI — CAMERA TEST" top-left, FPS top-right ("FPS: --" until measured), "Q / ESC: quit" bottom-left; exits on Q, q, ESC or window close; headless `--probe-frames N` mode. Tested in `tests/test_fps.py` and `tests/test_camera_test_app.py` (fake window, fake camera; no real window or camera). On 2026-11-22 the user confirmed live video, a visible FPS indicator and the window closing with Q or ESC; the FPS value was not reported. |
| Central reticle | 2 | Not implemented | Engineering component; no research claim on its own | Planned overlay at the image centre. |
| Object detector | 3 | Not implemented | HYPOTHESIS for this pipeline and hardware (general object detection is DEMONSTRATED in computer vision, for example Redmon et al., 2016) | Local, Apple-Silicon-compatible detector; model choice to be evaluated; weights never committed (excluded by `.gitignore`). |
| F-key intention proxy | 2 | Not implemented | HYPOTHESIS (H-T2, H-T4) | Keyboard event as a stand-in for a voluntary intention. |
| Event log | 2 | Not implemented | Engineering component; becomes IMPLEMENTED only when coded and tested | Local session files under `data/sessions/` (git-ignored except `.gitkeep`). |
| Focus assistance + metrics | 4 | Not implemented | HYPOTHESIS (H-P1 to H-P4) | Candidate visual modifications of the selected target; which helps, if any, is open. |

Design notes for the current code (Phase 1):

- Nothing is recorded, saved or transmitted by the Phase 1 code (by design, verified by code
  inspection). There is no network or cloud access.
- Separation of responsibilities: capture (`src/vision/camera.py`), measurement
  (`src/vision/fps.py`) and the user-facing test application (`src/camera_test.py`) are separate
  modules. `Camera.read()` returns a BGR frame; the application consumes frames through a minimal
  `FrameSource` protocol. Later stages are meant to consume frames the same way, but no interface
  beyond what Phase 1 needs has been built, to avoid over-engineering.
- Future modules (reticle, detector, event logging, assistance) will be added as separate modules
  when their phase starts, each with its own tests, without rebuilding the camera layer.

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
| Visual Target Identification | Future object detector (Phase 3) | General object detection: DEMONSTRATED. In this pipeline: HYPOTHESIS. |
| Brain-Computer Interface | F key | Non-invasive EEG BCIs for discrete selection in laboratory settings: DEMONSTRATED, with substantial limitations (Farwell & Donchin, 1988; Wolpaw et al., 2002). In this project: not started. |
| Voluntary Intention Classification | F key (the user decides when to press) | Classifying trained, task-bound EEG patterns (for example motor imagery): DEMONSTRATED in the laboratory (Pfurtscheller & Neuper, 2001). Offline classification of a voluntary selection intention from non-invasive EEG in this project's task: HYPOTHESIS, untested here (a later exploratory track). Decoding a spontaneous, untrained, general "I want to focus on this" intention: SPECULATIVE; this project knows of no established method. |
| AI Processing | Detector plus rule-based assistance (Phases 3 and 4, not implemented) | HYPOTHESIS for this project. |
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
| Lighting | Candidate: dim / typical indoor / bright, described in the protocol (measured with a light meter if one is available, otherwise described categorically) | Controlled; manipulated only in robustness tests | Phase 2 |

Held constant and recorded for every session: hardware (Apple M4, built-in camera), OS version,
software version (Git commit), camera index (`--camera-index`), requested camera resolution
(`--width` / `--height`) and the delivered resolution reported at start-up (the device may ignore
the request), viewing distance and screen brightness, background and scene layout.

Participant characteristics (recorded only as needed, under data minimization): corrected-vision
status (self-report), handedness, prior experience with the system. No names or other identifying
data are stored with session data.

---

## Dependent Variables

| Variable | Definition | How measured | Earliest phase |
| --- | --- | --- | --- |
| Target-identification accuracy | Proportion of selections in which the system's selected target matches the cued target | Cued target per trial (from the trial plan) compared with the logged selection | Phase 3 |
| Selection latency, user component | Time from cue onset to the F key event | Monotonic timestamps in the event log | Phase 2 |
| Selection latency, system component | Time from the F key event registered by the application to the committed selection in the log | Monotonic timestamps in the event log | Phase 2 |
| False activation rate | Selections not preceded by a cue, or selections of a non-cued object, per minute and per trial (the Midas touch problem of unintended selection) | Event log during no-intent periods and cued trials | Phase 2 |
| Missed selections | Cued trials in which no selection was registered within the trial window | Event log | Phase 2 |
| Task reaction time | Time from the logged selection (F key event) to the task response, measured from the same reference event in every condition; assistance onset is logged separately so that onset delays can be checked and reported per condition | Event log; correct trials only for the primary analysis | Phase 5 |
| Task accuracy | Proportion of correct task responses | Event log | Phase 5 |
| Subjective workload | Workload ratings per condition | Candidate instrument: NASA-TLX (Hart & Staveland, 1988), raw or weighted form fixed in the pre-registration | Phase 5 |
| System frame rate | Display-loop and capture rates | Per-frame monotonic timestamps logged and analysed offline (the on-screen value from `FpsMeter` is smoothed and is for display only); capture rate without a window via `--probe-frames N` | Phase 1 (display), Phase 2 (logged) |
| Frame interval jitter | Variability of intervals between consecutive frames | Per-frame timestamps | Phase 2 |
| Detector inference time | Time per frame spent in the detector | Monotonic timestamps around the detector call | Phase 3 |

Note: the Phase 1 code does not log anything. Per-frame timestamps, failed-read counts and events
will be logged only once Phase 2 logging exists. `Camera.read()` currently retries failed reads
internally (for up to `read_timeout_s`, default 2 s) and does not expose a failure count.

---

## Experimental Design

### Stages

1. **Phase 1 validation (not an experiment).** The user runs the camera test from Terminal and
   confirms live video, visible FPS and a clean Q/ESC exit (verification levels 3 and 4).
2. **Technical checks (Phases 2 and 3), self-testing.** The developer tests the reticle, F key
   logging and detector on the reference hardware (RQ-T). Exploratory runs are used to choose the
   thresholds `L_max`, `F_min` and `R_max`; separate, later runs test H-T1 to H-T4 against them.
   These are engineering measurements and are reported as such.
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

Practical constraint to resolve in Phase 2: the built-in camera faces the user, so bringing a
target under the reticle requires moving the object or the computer. Whether this is workable, or
whether a different camera arrangement is needed, is an open question.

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
  except `.gitkeep`; session data are never committed, uploaded or sent to any cloud service.
- Participants are identified only by pseudonymous codes; names and contact details, if consent
  forms require them, are kept separately from session data and never in the repository.
- By default no video or images are stored. Storing frames (for example for detector evaluation)
  is a separate protocol decision that requires explicit consent and a documented retention and
  deletion procedure. Recordings and captures are excluded by `.gitignore`.
- Storage on an encrypted disk is recommended. The retention period is defined in the protocol.
- Proposed session-log content for Phase 2 (not implemented): monotonic and wall-clock
  timestamps, event type (cue, key press, selection, assistance on/off, response), reticle
  position, frame index, condition, protocol version and software commit. The file format is
  decided in Phase 2.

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
| Detector quality (Phase 3) | Accuracy of "object under the reticle" on a labelled local evaluation set (requires stored frames; see [Data management and privacy](#data-management-and-privacy)); inference time per frame on the reference hardware | H-T1, H-T3 |

Success criteria:

| Threshold | Value |
| --- | --- |
| Chance level `p0` and minimum useful accuracy | To be fixed by the trial design before the confirmatory technical runs |
| `L_max` (system latency bound) | To be fixed before the confirmatory technical runs (Phases 2 and 3) |
| `F_min` (minimum frame rate) | To be fixed before the confirmatory technical runs (Phase 3) |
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
- **No detector yet.** Until Phase 3, the system has no information about object identity; target
  identification accuracy (H-T1) cannot be measured.
- **Single camera.** One built-in MacBook Air camera: monocular (no depth), fixed field of view,
  facing the user. Aligning targets with the reticle may be impractical with this arrangement.
- **Phase 1 was validated by eye only.** On 2026-11-22 the user confirmed live video, a visible
  FPS indicator and the window closing with Q or ESC (levels 3 and 4). The FPS value was not
  reported, so no reference frame rate exists, and the window loop is otherwise tested only with a
  fake window. Camera access fails when Python is launched from Claude Code's shell, so live
  tests must be run from Terminal.app (or another terminal app granted camera access). On the
  first run macOS shows a camera-permission dialog: click Allow, then run the command again. If
  access is enabled manually in System Settings > Privacy & Security > Camera, quit the terminal
  app (Cmd+Q) and reopen it before retrying. macOS privacy controls are never bypassed.
- **Timing precision is limited.** The on-screen FPS is a smoothed display value. In the current
  code, key presses are polled once per displayed frame via `cv2.waitKeyEx(1)`, so software latency
  resolution is bounded by the frame interval. Camera-to-display latency is not measured. OpenCV's GUI is not a validated
  timing system for psychophysics; precise timing claims would need external validation.
- **Nothing is logged yet.** Phase 1 records nothing; all logging-based metrics depend on Phase 2.
- **Single developer and self-testing.** The developer writes the code and is the first test
  subject; expectation effects and bias are possible. Participants cannot be blind to visible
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
   protocol version and the software commit used.
7. **Record deviations.** Any deviation from the protocol (date, description, reason, expected
   impact) is recorded in a deviation log next to the protocol and reported with the results.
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
