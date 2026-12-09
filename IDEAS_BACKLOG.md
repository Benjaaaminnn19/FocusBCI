# FocusBCI Ideas Backlog

The permanent research catalogue of FocusBCI. Every idea the project considers, from the original core track to topics not yet imagined, is registered here with a unique identifier and moves through the same lifecycle. The catalogue has no preset size: it grows one entry at a time.

Last updated: 2026-11-23

Registering an idea here is **not** permission to implement it, and investigating an idea does **not** make it scientifically possible. Each entry separates what is implemented, what is demonstrated by external evidence, what is a testable hypothesis and what is speculative.

Related documents:

- `CLAUDE.md`: permanent working rules, canonical evidence labels, verification levels and roadmap.
- `RESEARCH_PLAN.md`: research question and pilot design for the core track (IDEA-000).
- `README.md`: project overview, installation and how to run the current code.

## Contents

1. [How to use this catalogue](#1-how-to-use-this-catalogue)
2. [Index](#2-index)
3. [Entry template](#3-entry-template)
4. [Entries](#4-entries)
   - [IDEA-000: Voluntary Targeted Attention Interface](#idea-000-voluntary-targeted-attention-interface)
   - [IDEA-001: Visual Perception & Neuroplasticity](#idea-001-visual-perception--neuroplasticity)
   - [IDEA-002: AI-Assisted Cognitive Augmentation](#idea-002-ai-assisted-cognitive-augmentation)
   - [IDEA-003: Interactive Session Explorer & Smart-Lens Interface Simulation](#idea-003-interactive-session-explorer--smart-lens-interface-simulation)
5. [References and further reading](#5-references-and-further-reading)

---

## 1. How to use this catalogue

### 1.1 Evidence labels

Every claim about capabilities, evidence or results in an entry carries one of these labels. The canonical definitions live in `CLAUDE.md`; they are repeated here and must stay identical.

| Label | Meaning |
|---|---|
| IMPLEMENTED | Exists in this repository's code and has been tested here. Always state how it was tested and the verification level reached. |
| DEMONSTRATED | Established by peer-reviewed external evidence, not by this project. |
| HYPOTHESIS | A testable, falsifiable claim not yet tested by this project. |
| SPECULATIVE | A long-term concept without a current evidence base or a clear technological path. |

A DEMONSTRATED label needs a peer-reviewed source that has been checked (listed in section 5); without one, use HYPOTHESIS or SPECULATIVE. Evidence that something works elsewhere does not show that it works in FocusBCI. Research areas that are only named, not yet reviewed, are marked "to be reviewed at step 2" and are not evidence.

Verification levels (for a phase, and for anything IMPLEMENTED): (1) code written, (2) automated tests passed, (3) device/hardware verified, (4) observed and confirmed by the user. Levels are never skipped or merged; an entry always reports the highest level actually reached.

DEMONSTRATED and VALIDATED are different things. DEMONSTRATED refers to external, peer-reviewed evidence. VALIDATED (a status, below) means this project's own measured results supported an idea's stated hypotheses under the tested conditions, which is a much weaker and more local result and not proof of general scientific validity.

### 1.2 Idea lifecycle (the owner's 8 steps)

Every idea, including ideas proposed by an AI session, follows these steps in order. A step may be closed as "not applicable" only with a written reason (for example, step 5 for a purely engineering idea). The "typical status" column follows the status guidance in `CLAUDE.md`.

| Step | Name | What is recorded in the entry | Typical status |
|---|---|---|---|
| 1 | Register the idea | Entry created from the template; row added to the index | PROPOSED |
| 2 | Analyse scientific background | Evidence summary with labels; checked references | RESEARCHING |
| 3 | Analyse technological feasibility | Known feasibility, technological dependencies, risks | RESEARCHING |
| 4 | Define testable hypotheses | Hypotheses naming the measurable variables, the conditions compared, the prediction and the falsification criterion | RESEARCHING |
| 5 | Design an experiment, when applicable | Protocol, measures, analysis and success criteria fixed before data collection; informed consent and appropriate ethics review in place if people are involved | RESEARCHING |
| 6 | Independent prototype | Code under `experiments/` (for example one folder per idea ID), not imported by `src/` | EXPERIMENTAL |
| 7 | Tests and measurement of results | Real results only, with method, conditions and limitations | EXPERIMENTAL, then VALIDATED or REJECTED |
| 8 | Integration into the system, only if justified | Written justification; integration under `src/` with automated tests and updated documentation | INTEGRATED |

### 1.3 Statuses

| Status | Meaning | Entry criteria | Exit criteria |
|---|---|---|---|
| PROPOSED | Registered (step 1) only; not yet analysed. | Step 1 done: entry created from the template with ID, name, description, motivation, the proposer's cautions and a status-history line. | To RESEARCHING when work on step 2 or 3 starts and is recorded in the entry. To REJECTED if a first review finds it unsafe or out of scope. |
| RESEARCHING | Background, feasibility, hypotheses or experiment design in progress (steps 2 to 5). | Step 2 or 3 started; findings recorded with evidence labels. | To EXPERIMENTAL when steps 2 to 4 are complete (at least one falsifiable hypothesis), step 5 is complete or closed as not applicable with a reason, and the user approves building the prototype or running the experiment. To REJECTED if the analysis shows it is infeasible, unsafe or out of scope. An idea may stay RESEARCHING as long as needed. |
| EXPERIMENTAL | An independent prototype or experiment is being built, run or measured (steps 6 and 7). | Steps 2 to 5 recorded; user approval recorded; step 6 started under `experiments/`. | To VALIDATED when step 7 is complete and the success criteria fixed in advance were met with real measurements. To REJECTED when hypotheses are falsified, criteria are not met or risks prove unacceptable. Back to RESEARCHING if the design needs to be reworked. |
| VALIDATED | This project's measured results support the stated hypotheses under the tested conditions. Not proof of general scientific validity. | Step 7 complete; results, conditions, sample and limitations documented. | To INTEGRATED when step 8 is justified and approved. Back to RESEARCHING or to REJECTED if a repetition fails or new evidence contradicts the result. |
| REJECTED | Not pursued. The entry and its ID are kept as a record. | A reason is recorded: falsified, infeasible, unsafe, out of scope, or superseded by another IDEA-NNN. Possible at any step. | Back to RESEARCHING only with new evidence or a changed scope, recorded in the status history. |
| INTEGRATED | Part of the main system under `src/`. | Step 8 done: written justification, automated tests, updated documentation, verification levels recorded (level 4 where the feature has user-visible behaviour). | If later removed or disabled: to VALIDATED or REJECTED, with the reason recorded. |

Every status change, including registration as PROPOSED, requires the user's agreement, as `CLAUDE.md` requires. Each change adds a dated line with its reason to the entry's status history and updates the index.

### 1.4 Identifier rules

- Format: `IDEA-NNN`, a zero-padded sequential number (`IDEA-003`, `IDEA-004`, ...). After `IDEA-999` the number simply grows (`IDEA-1000`); there is no upper limit.
- A new idea takes the next free number, shown under the index.
- IDs are never reused, renumbered or reassigned, including for REJECTED ideas. Entries are never deleted.
- Splitting an idea creates new IDs for the parts; merging ideas keeps the original entries and points them to the surviving ID. Both are recorded in the status histories.
- Hypotheses and experiments inside an entry are numbered with the idea ID as prefix, for example `IDEA-001-H1` and `IDEA-001-E1`, so they stay unique across the catalogue.

### 1.5 How to add an idea

AI sessions may suggest ideas, but an idea is registered only when the user asks for it or agrees.

1. Take the next free ID from the line under the index.
2. Copy the template from section 3 to the end of section 4.
3. Fill in at least: ID, name, status `PROPOSED`, registration and last-updated dates, description, motivation, the proposer's cautions, and the first status-history line. Write "Not yet analysed" for any field that has not been studied; never fill a field with guesses.
4. Add a row to the index and increase the next free ID.
5. Do not write code, add dependencies or create folders at registration. Code appears only at step 6, under `experiments/`, after the user approves.

### 1.6 Rules that apply to every idea

- Non-invasive only. No brain stimulation of any kind (for example electrical, magnetic, ultrasound or light-based methods) and no implants in this repository. Ordinary on-screen stimuli in behavioural tasks are not brain stimulation in this sense. Invasive neural interfaces are only a subject of specialized clinical research by qualified institutions; never personal experimentation and never implemented here.
- No diagnosis, treatment or medical claims. Anything clinical requires qualified clinical supervision and belongs outside this repository.
- Experiments with human participants, including pilots, require informed consent and appropriate ethics review before any data is collected, and collect only the minimum necessary data.
- Local and private by default: session data goes under `data/sessions/`, which is git-ignored; session files use pseudonymous participant IDs, never names or other direct identifiers; no network or cloud services without the user's explicit approval; no committed participant data, recordings or model weights.
- No invented results. Simulated or synthetic data must be labelled as such everywhere it appears and is never presented as a real experiment.
- Avoid flashing or flickering stimuli unless a reviewed protocol justifies them and includes photosensitivity screening.
- The keyboard key F (implemented in Phase 2, which the user confirmed on the device on 2026-11-23) is an experimental proxy for a voluntary intention. It is a manual keypress; it is never thought detection.

### 1.7 Candidate topics not yet registered

The roadmap names later exploratory tracks that will enter this catalogue through step 1 when they are proposed: eye tracking; non-invasive EEG acquisition and offline classification of voluntary intention; BCI integration; and topics not yet imagined. They have no ID yet and receive one only when registered.

---

## 2. Index

| ID | Name | Status | Last updated |
|---|---|---|---|
| IDEA-000 | Voluntary Targeted Attention Interface | RESEARCHING | 2026-11-23 |
| IDEA-001 | Visual Perception & Neuroplasticity | PROPOSED | 2026-11-22 |
| IDEA-002 | AI-Assisted Cognitive Augmentation | PROPOSED | 2026-11-22 |
| IDEA-003 | Interactive Session Explorer & Smart-Lens Interface Simulation | PROPOSED | 2026-11-23 |

Next free ID: **IDEA-004**

---

## 3. Entry template

Copy everything inside the block below, replace the placeholders and remove the guidance in angle brackets.

```markdown
### IDEA-NNN: <Name>

| Field | Value |
|---|---|
| ID | IDEA-NNN |
| Name | <Short name> |
| Status | PROPOSED |
| Registered | YYYY-MM-DD |
| Last updated | YYYY-MM-DD |
| Related documents | <Repository-relative paths, or "None yet"> |

**Description.** <What the idea is, in a few sentences.>

**Motivation.** <Why it is worth investigating; which problem or question it addresses.>

**Proposer's cautions and non-goals.** <Limits stated by the proposer; what the idea must not assume or do.>

**Evidence summary.** <Each claim with a label: IMPLEMENTED (how tested, level reached), DEMONSTRATED (external, peer-reviewed, with a checked source listed in section 5), HYPOTHESIS or SPECULATIVE. "Not yet analysed" until step 2.>

**Hypotheses.** <Until step 4: "Not yet defined". Then, for each one, fixed before any data is collected:>
- IDEA-NNN-H1: <Testable claim.> Measures: <measurable variables>. Conditions: <what is compared>. Prediction: <expected direction of the outcome; no assumed effect size>. Falsified if: <outcome that would count against it>.

**Known feasibility.** <What is possible now, with which tools, in this repository; what is not.>

**Scientific uncertainties.** <Open questions, debated findings, confounds.>

**Technological dependencies.** <Hardware, software, models, data; mark which already exist in the repository.>

**Risks.** <Safety, privacy, ethical, scientific-integrity and technical risks, each with a mitigation.>

**Possible experiments (future work, not designed or approved).** <Non-invasive, ethical experiments, for example behavioural pilot tasks. Each as IDEA-NNN-E1, ...>

**Lifecycle progress.**
- [x] 1. Register the idea
- [ ] 2. Analyse scientific background
- [ ] 3. Analyse technological feasibility
- [ ] 4. Define testable hypotheses
- [ ] 5. Design an experiment, when applicable
- [ ] 6. Independent prototype (under `experiments/`)
- [ ] 7. Tests and measurement of results
- [ ] 8. Integration into the system, only if justified

**Implementation and verification.** <"Nothing implemented." or, per component: files, label, how tested, highest verification level reached.>

**Status history.**
- YYYY-MM-DD: PROPOSED. Registered. <One line.>
```

---

## 4. Entries

### IDEA-000: Voluntary Targeted Attention Interface

| Field | Value |
|---|---|
| ID | IDEA-000 |
| Name | Voluntary Targeted Attention Interface |
| Status | RESEARCHING |
| Registered | 2026-11-22 |
| Last updated | 2026-11-23 |
| Related documents | `RESEARCH_PLAN.md`, `CLAUDE.md`, `README.md`, `experiments/IDEA-000/phase3_detector_protocol.md` (draft), `experiments/IDEA-000/deviations.md` |

**Description.** The original core track of FocusBCI: a proposed system in which a person looks at an object and voluntarily expresses the intention "I want to focus on this", and the system identifies the visual target and activates assistance specific to that target. The long-term conceptual architecture from the owner (SPECULATIVE as an integrated system; none of it is implemented) is:

```
Smart Lens / Eye Tracking -> Visual Target Identification -> Brain-Computer Interface
-> Voluntary Intention Classification -> AI Processing -> Target-Specific Focus Assistance
```

Only a fully non-invasive version is in scope now. The first prototype is planned to use: the Mac camera, Python and OpenCV; a fixed central reticle for target selection; the keyboard key F as an experimental substitute for the neural signal; visual object detection in later phases; local event and metric logging. The reticle, the F key and local event logging now exist as Phase 2 code; Phase 2 was completed on 2026-11-23 with the user's confirmation and is infrastructure only (see "Implementation and verification"). Phase 3 (an optional local object detector) is in progress: its code is written and passes hardware-free automated tests, but it has not yet run on camera frames. The F key represents a voluntary intention for experimental purposes only and must never be interpreted as detection of thoughts.

**Motivation.** To find out, step by step and with measurements, whether an explicit "focus on this" signal combined with target identification can support a person's attention on a chosen object, before any neural signal is involved. Replacing the neural signal with a keypress separates the questions "does target-specific assistance help at all?" and "can the intention be detected from the brain?", which can then be studied independently.

**Proposer's cautions and non-goals.** Start completely non-invasive. The F key is a proxy, not thought detection. Future invasive neural technologies are specialized clinical research only. Do not implement future modules (eye tracking, EEG, BCI) on our own initiative.

**Nothing of the attention assistance is implemented.** There is no focus mode and no assistance metric yet. The code in the repository is the Phase 1 camera system, the Phase 2 target-selection code (fixed central reticle, the F key as an experimental proxy with a refractory filter, a local session event log and a descriptive summary tool) and the Phase 3 optional object detector (in progress). The Phase 2 code has passed hardware-free automated tests (level 2) and reached levels 3 and 4 on 2026-11-23 in two exploratory developer self-test sessions confirmed by the user; it is infrastructure for later phases. The Phase 3 detector code is at level 2, and at level 3a only on synthetic input in the agent's shell (the model file was downloaded, verified and parsed, and the probe of the implemented code then ran with the real model), but nothing has run on camera frames. No IDEA-000 hypothesis has been tested.

**Roadmap of this track.** Everything after Phase 2 is TENTATIVE, and each phase is gated by validation of the previous one. Details are in `RESEARCH_PLAN.md`.

| Phase | Scope | Status (2026-11-23) |
|---|---|---|
| Phase 0 — Environment inspection & initialization | Environment checked, repository initialized | DONE |
| Phase 1 — Camera system | Live video + measured FPS + Q/ESC exit | DONE: levels 1 to 4 reached (live video, visible FPS and Q/ESC exit confirmed by the user on 2026-11-22). After the owner-approved refactor of 2026-11-23 (shared helpers moved to `src/ui/`), the refactored `src/camera_test.py` was re-confirmed live by the user on 2026-11-23 (level 4; no FPS value reported) |
| Phase 2 — Target selection | Fixed central reticle (crosshair) + the F key as an experimental proxy for a voluntary focus intention + local event logging (session files under `data/sessions/`, never committed) | DONE (confirmed by the user on 2026-11-23): levels 1 to 4 reached, levels 3 and 4 in two exploratory developer self-test sessions, session 1 (about 10 s, no F presses) and session 2 (about 34 s, full routine), where the Selections counter ended at 6, matching the 6 logged selections. Not separately reported by the user, so not recorded as observed: the amber highlight, how many increments the hold produced, that every label was visible, the FPS value on screen. Infrastructure only; no hypothesis tested |
| Phase 3 — Visual object detection | A local, Apple-Silicon-compatible detector to identify the object under the reticle: YOLOX-S from the OpenCV Zoo on the CPU via OpenCV DNN, optional (`--model`); weights git-ignored under `models/`, never committed | IN PROGRESS (authorized and design approved at stop point S1 on 2026-11-23): levels 1 and 2 reached (code written, hardware-free automated tests passing); model file downloaded with the owner's approval and verified (size and SHA-256); level 3a: a load check of the model and the probe of the implemented code, both on synthetic input in the agent's shell, no camera; levels 3b and 4 (the owner's runs in Terminal.app) pending. No hypothesis tested |
| Phase 4 — Focus mode | Candidate target-specific assistance (for example highlighting, magnification, contrast enhancement or de-emphasis of distractors around the selected target) plus metrics; which assistance helps, if any, is an open question | Not started |
| Phase 5 — Pilot experiment | Pilot following `RESEARCH_PLAN.md`, still using the keyboard proxy | Not started |

**Evidence summary.**

| Element | Label | Note |
|---|---|---|
| Camera capture, FPS measurement, overlay drawing, argument parsing, headless probe, live window loop and program exit paths | IMPLEMENTED | Level 2 by hardware-free unit tests (fake camera, fake clock and fake window); level 4 for the user-visible behaviour, confirmed by the user's live run on 2026-11-22 (live video, visible FPS indicator, Q/ESC exit). No FPS value of the camera test is recorded (the mean display-loop rates of the 2026-11-23 target-selection sessions are a separate measure, computed from frame timestamps). After the approved refactor of 2026-11-23, the refactored `src/camera_test.py` was re-confirmed live by the user on 2026-11-23 (level 4; no FPS value reported). See "Implementation and verification". |
| Fixed central reticle, F-key proxy with refractory filter, local session event log and descriptive summary tool (Phase 2) | IMPLEMENTED | Level 2 by hardware-free automated tests (fake camera, fake clock, fake window, fake git, synthetic session files in temporary folders); level 3 from the session log and level 4 from the user's confirmation, in two exploratory developer self-test sessions on 2026-11-23 (Phase 2 done). Measured in those sessions: mean display-loop rates computed from frame timestamps (not the FPS shown on screen) and software-only system latency; infrastructure checks, not a test of any hypothesis. The F key records a deliberate motor action, not a neural signal. See "Implementation and verification". |
| Every F keypress is logged with a timestamp, without lost events (IDEA-000-H1) | HYPOTHESIS | Untested, including by the exploratory live sessions of 2026-11-23; no reference method or tolerances are defined yet. The app cannot detect presses lost while its window lacks keyboard focus, and OpenCV gives no key timestamp, so the physical press time is unknown. |
| People can voluntarily direct attention to a cued location, and attention can also spread within a cued object, which changes how quickly attended items are processed | DEMONSTRATED | Spatial cueing (Posner, 1980) and object-based attention (Egly, Driver & Rafal, 1994). This says nothing about whether external assistance helps. |
| Real-time object detection with a neural network | DEMONSTRATED | For example Redmon et al. (2016), on GPU hardware. Whether a local model is accurate and fast enough for Phase 3 on this Mac is a HYPOTHESIS (IDEA-000-H2). |
| Optional local object detector inside the target-selection app (Phase 3) | IMPLEMENTED | Level 2 by hardware-free automated tests (fake detector and runner, synthetic output arrays, synthetic model bytes in temporary folders; no test needs the model file, a camera, a window or the network). Level 3a only on synthetic input in the agent's shell on 2026-11-23, not on camera frames and not inside the app: the model file was parsed and run before the code was written, and the probe of the implemented code then ran with the real model (exit 0). Its speed and labels in live use are unknown. See "Implementation and verification". |
| Eye tracking as a research and interaction tool | DEMONSTRATED | Survey: Duchowski (2002). Whether camera-based gaze estimation would select objects reliably in this setup is a HYPOTHESIS for a future exploratory track, not registered yet. |
| Non-invasive EEG BCIs for communication and control based on established signals (for example sensorimotor rhythms, P300, visual evoked potentials) | DEMONSTRATED | Review: Wolpaw et al. (2002). Mostly in laboratory settings, with limited information transfer rates and performance that varies between people. |
| Offline classification of a voluntary intention from non-invasive EEG in this project | HYPOTHESIS | Untested here, as `CLAUDE.md` states; belongs to a future, separately registered EEG track. |
| Classifying a specific "I want to focus on this" intention from non-invasive brain signals during natural viewing | SPECULATIVE | No established method; not addressed in this repository. |
| Smart lens as an interface component for this purpose | SPECULATIVE | No clear technological path for this project. |
| Target-specific assistance improves performance on the selected target | HYPOTHESIS | The core open question of Phases 4 and 5. |

**Hypotheses.** Provisional; the authoritative formulations are H-T1 to H-T4 (technical) and H-P1 to H-P4 (human performance) in `RESEARCH_PLAN.md`, whose thresholds are frozen in a versioned protocol under `experiments/` before any data is collected. No thresholds are set here. IDEA-000-H1 is an engineering check of the logging with no direct counterpart there; IDEA-000-H2 corresponds to H-T1 and H-T3; IDEA-000-H3 corresponds to H-P1 to H-P3, which `RESEARCH_PLAN.md` tests two-sided.

- IDEA-000-H1 (engineering, Phase 2): every F keypress is logged locally with a timestamp, without lost events. Measures: timing error against a controlled reference sequence of keypresses (method to be defined); proportion of lost or duplicated events. Prediction: both stay within tolerances fixed before testing. Falsified if: either exceeds its tolerance.
- IDEA-000-H2 (engineering, Phase 3): a local detector running on this Mac identifies the object under the reticle for a predefined set of everyday object categories at an interactive frame rate. Measures: presented-object selection accuracy on predefined live cued trials; measured FPS on this Mac. Prediction: both meet thresholds fixed before evaluation. Falsified if: no evaluated model meets them on this hardware.
- IDEA-000-H3 (behavioural, Phases 4 and 5): at least one candidate assistance (highlighting, magnification, contrast enhancement or distractor de-emphasis) improves a predefined performance measure on the selected target compared with no assistance. Measures: for example response time and accuracy in an identification task. Conditions: each candidate assistance versus no assistance, in a counterbalanced order. Prediction: better performance with assistance. Falsified if: no candidate shows the predicted improvement under the analysis fixed in advance, with correction for testing several candidates. A small pilot can inform the design of a later study but cannot establish the effect.

**Known feasibility.** The building blocks for Phases 1 to 3 (camera capture, overlays, keyboard events, local logging, local object detection) are established technologies; Phase 1 code exists and passes its automated tests; run by the user from their own terminal on 2026-11-22 (before the Phase 2 refactor), it delivered live video on this Mac, and the user re-confirmed the refactored camera test live on 2026-11-23. It cannot be run from the AI agent's shell (Claude Code): there, macOS attributed the camera request to the Claude Code command-line bundle, OpenCV reported "not authorized to capture video (status 0)" and the device was not opened. Live camera tests must therefore be run by the user from Terminal.app or another terminal app the user grants camera access to (permission steps in `README.md`, section "Camera Permissions"). Phase 2 code exists, passes its automated tests (level 2) and reached levels 3 and 4 in the user's live runs of 2026-11-23 (see "Implementation and verification"). Run from the agent's shell on 2026-11-23, `src.target_selection` passed its logging preflight with the real git (session files confirmed git-ignored), then stopped with exit code 4 because macOS refused camera capture, and created no session file; this is not device verification. Known Phase 2 limits: keys reach the app only while the OpenCV window has keyboard focus; keys are polled once per frame and OpenCV reports no event time, key-up or repeat flag, so the physical press time is unknown and a held key cannot be told apart from rapid taps; the perceived frame and display or capture latency are not measured; and because the built-in camera faces the user, bringing an object under the reticle may be impractical (an open question from `RESEARCH_PLAN.md`). Phase 4 is technically straightforward to prototype, but whether any assistance helps is unknown. Phase 3 (in progress): an optional detector, YOLOX-S from the OpenCV Zoo run with the already installed OpenCV DNN module, is written and passes hardware-free automated tests (level 2); the model file was downloaded with the owner's approval, verified, and parsed and run on synthetic input in the agent's shell (level 3a; median forward time 55.8 ms over 20 runs on synthetic random inputs, `net.forward` only, not camera frames and not inside the app), which suggests by arithmetic that running it synchronously on every frame would slow the display loop well below the Phase 2 rate of about 30 frames/s, hence the background worker; after the code was written, the probe of the implemented code ran with the real model on synthetic input in the agent's shell (exit 0; `detect()` including pre- and post-processing median 66.4 ms and 69.3 ms for the two synthetic inputs, n = 20 each; not camera frames, not the display loop, not H-T3); its live speed, result ages and labels are unknown until the owner's runs in Terminal.app. Because frames may not be stored, the detector's accuracy in isolation is not measured in Phase 3 (owner decision O3 (a)). Neural components (EEG, BCI) are outside the current scope.

**Scientific uncertainties.**
- Whether visual overlays help or instead capture attention, hide context or add load.
- Large individual differences in attention and in response to assistance.
- Whether results obtained with a keypress proxy transfer to any future neural signal, which would differ in latency, reliability and the effort it requires.
- Which outcome measures (speed, accuracy, subjective effort) best reflect "focus", and how to separate practice effects from assistance effects.

**Technological dependencies.**
- Existing: the Mac's built-in camera (detected by `system_profiler`; opened by FocusBCI in the user's live runs on 2026-11-22 and 2026-11-23); the `.venv/` virtual environment (CPython 3.12.15, arm64); `opencv-python==5.1.0.95` and `numpy==2.5.5` pinned in `requirements.txt`; `src/vision/camera.py`, `src/vision/fps.py`, `src/camera_test.py`; Phase 2 (done, confirmed by the user on 2026-11-23): `src/ui/`, `src/selection/` and `src/session/` (the last two standard library only) and `src/target_selection.py`, with the session file format `focusbci.session.v1` (JSON Lines under `data/sessions/`).
- Phase 3 (in progress): the YOLOX-S model file `models/object_detection_yolox_2022nov.onnx` from the OpenCV Zoo (Apache-2.0; downloaded on 2026-11-23 with the owner's approval, size and SHA-256 verified; git-ignored and never committed; downloaded again only with the owner's approval), run by OpenCV's DNN module from the existing `opencv-python` package; no new dependency. Code: `src/detection/`, `src/session/detection_schema.py`, `src/detector_probe.py`.
- Later exploratory tracks, not registered: eye-tracking hardware or software; non-invasive EEG equipment.

**Risks.**
- Over-claiming: presenting the F key as thought detection, or the project as a working BCI. Mitigation: evidence labels everywhere; explicit wording in every document and report.
- Privacy of camera images and session data. Mitigation: Phase 1 records nothing; Phase 2 session files hold only event timing and an allowlist of settings and software versions (never images, video, device names, hostname, username, absolute paths, free text or participant data), are created owner-only under the git-ignored `data/sessions/`, and, inside a git work tree, the app exits with code 5 before opening the camera unless git confirms they are ignored; `--no-log` writes nothing; AI agents may read only the summary tool's aggregate output, never raw session files and never files of future participants; the apps process locally and use no network or cloud; only summary output read by an agent leaves the machine. Phase 3 adds: frames are processed in memory only and never stored; `person` is never shown, logged or counted; other object labels are logged only for boxes overlapping the reticle box at an accepted selection; the model file is verified at every start and parsed from the verified bytes; a test fails if any module under `src/` imports a network or deserialiser module.
- Visual discomfort or fatigue from overlays. Mitigation: no flashing stimuli; short sessions in pilots.
- Scope creep towards neural components before the non-invasive questions are answered. Mitigation: phase gating and the lifecycle.
- Weak conclusions from small pilots. Mitigation: success criteria fixed in advance; results reported with their limits.

**Possible experiments (future work, not designed or approved).**
- IDEA-000-E1: Phase 2 timing check of F-key event logging against a controlled reference.
- IDEA-000-E2: Phase 3 evaluation of the local detector on this Mac: presented-object selection accuracy on predefined live cued trials (no frames stored; whether the cued trials run in Phase 3 or Phase 5 is the owner's ruling at stop point S3) and measured FPS with the detector on. A draft protocol with every threshold marked TO BE FIXED BY OWNER is in `experiments/IDEA-000/phase3_detector_protocol.md`.
- IDEA-000-E3: Phase 5 behavioural pilot following `RESEARCH_PLAN.md`, comparing assistance conditions with no assistance, using the keyboard proxy, with informed consent and appropriate ethics review.

**Lifecycle progress.** As the core track, IDEA-000 is developed through the phased roadmap above, each phase started only with the user's confirmation, rather than through a single prototype; each candidate assistance in Phase 4 is treated as a hypothesis. The Phase 1 camera code, the Phase 2 target-selection code and the Phase 3 detector code under `src/` are not a prototype under `experiments/` and have tested no IDEA-000 hypothesis, so they do not count as step 6; the draft Phase 3 protocol under `experiments/IDEA-000/` is a protocol document, not a prototype.
- [x] 1. Register the idea
- [ ] 2. Analyse scientific background (in progress in `RESEARCH_PLAN.md`)
- [ ] 3. Analyse technological feasibility (in progress; Phases 1 and 2 done; Phase 3 in progress)
- [ ] 4. Define testable hypotheses (drafted in `RESEARCH_PLAN.md` v0.1; provisional formulations above)
- [ ] 5. Design an experiment, when applicable (drafted in `RESEARCH_PLAN.md` v0.1, revised for H-T1 and H-T3 in v0.2.0; draft Phase 3 protocol in `experiments/IDEA-000/`, not frozen; pilot not run)
- [ ] 6. Independent prototype (under `experiments/`)
- [ ] 7. Tests and measurement of results
- [ ] 8. Integration into the system, only if justified

**Implementation and verification.**

| Component | Files | Label | How tested | Highest level reached |
|---|---|---|---|---|
| Camera capture (AVFoundation backend on macOS, warm-up wait for the first valid frame with a timeout, failed reads retried for up to 2 s before the camera is reported lost, "no camera at this index" separated from permission or busy errors via device enumeration, idempotent open/release, context manager, injectable capture factory, device lister, clock and sleep; since 2026-11-23, with the owner's approval, an additive read-only `failed_reads` counter of unsuccessful read calls) | `src/vision/camera.py` | IMPLEMENTED | `tests/test_camera.py`, using a fake capture device, a fake device list and a fake clock; then the user's live runs (2026-11-22; 2026-11-23 after the refactor) | 4 (device opened and live video confirmed by the user on 2026-11-22, before `failed_reads` was added, and again with the current code in the refactored camera test on 2026-11-23; the device was also opened by target selection in both logged sessions of 2026-11-23); `failed_reads`: both logged sessions of 2026-11-23 recorded 0 failed read attempts, so a non-zero count is covered only by the tests (level 2) |
| FPS measurement (frames / elapsed seconds over 0.5 s windows on `time.monotonic`, exponential smoothing across windows, `None` until a full window has been measured) | `src/vision/fps.py` | IMPLEMENTED | `tests/test_fps.py`, using a fake clock; then the user's live run | 4 (FPS indicator seen by the user on live video, 2026-11-22; value not reported, not checked against a reference) |
| Camera test app: overlay title "FOCUSBCI — CAMERA TEST" top-left, "FPS: --" then measured FPS top-right, "Q / ESC: quit" bottom-left (labels on darkened boxes), exit on Q, q, ESC or window close, Ctrl+C handling, camera released in a `finally` block, headless `--probe-frames N` mode, options `--camera-index`, `--width` + `--height` (together); exit codes 0 ok, 1 unexpected error, 2 invalid arguments, 3 window/GUI error, 4 camera error, 130 Ctrl+C (never 5). Refactored on 2026-11-23 with the owner's approval: shared helpers now imported from `src/ui/` and re-exported; behaviour, options and exit codes unchanged; the only visible text change is argparse's type name in the error for a non-integer value (`positive_int` / `non_negative_int` instead of `_positive_int` / `_non_negative_int`) | `src/camera_test.py` | IMPLEMENTED | `tests/test_camera_test_app.py`: FPS label, overlay drawing and legibility, argument parsing, probe loop, host-app hint, quit keys, the live window loop with a fake window, and the exit paths of `main()` with a fake camera; no real window or camera used; Phase 1 tests unchanged and passing after the refactor; a test checks that it writes no file; `tests/test_ui.py` checks the overlay against SHA-256 pixel hashes recorded from the pre-refactor code; then the user's live runs of the pre-refactor code (2026-11-22) and of the refactored code (2026-11-23) | 4 for the refactored code (the user confirmed on 2026-11-23 that it still works; the instruction was to confirm live video, the FPS indicator and closing with Q or ESC; no FPS value reported); level 4 was also reached for the pre-refactor code (live window and Q/ESC exit confirmed by the user, 2026-11-22) |
| Shared UI helpers extracted from the camera test app (owner-approved): overlay labels, HUD (pixel-identical to the Phase 1 overlay when no status is given) and reticle drawing with filled rectangles only; window helpers (`GuiError`, quit keys, window visibility and close watcher); CLI helpers (shared exit codes 0/3/4/130, `positive_int`, `non_negative_int`, host-app hint, permission help, error printers) | `src/ui/overlay.py`, `src/ui/window.py`, `src/ui/cli.py` | IMPLEMENTED | `tests/test_ui.py`: extraction contract (`src/camera_test.py` re-exports the same objects), pixel hashes, reticle drawing; hardware-free; then the user's live runs of both apps on 2026-11-23 | 2 by its own tests; the helpers ran inside both apps that the user confirmed working on 2026-11-23; not separately reported: the amber highlight, that every target-selection label was visible, the FPS value on screen |
| Fixed central reticle: crosshair with a central gap plus L-shaped corner marks on a square region of interest (ROI) centred on `(w // 2, h // 2)`, side 20 % of the shorter frame side (`ROI_FRACTION = 0.2`, no CLI option), half-open box `[x0, y0, x1, y1)` in the delivered, unmirrored frame, origin top-left; it knows nothing about what lies in the ROI (object identity comes with Phase 3) | `src/selection/reticle.py`, drawn by `src/ui/overlay.py` | IMPLEMENTED | `tests/test_selection.py` (geometry), `tests/test_ui.py` (drawing); hardware-free | 2 by its own tests; in the live runs of 2026-11-23 the user confirmed that the target-selection app works but did not separately report the reticle |
| F-key proxy with refractory filter: F or f is a deliberate key press standing in for a voluntary focus intention, never thought detection; an F event less than the refractory period after the previous F event of any kind (accepted or rejected) is rejected (default 500 ms, `--refractory-ms` 0 to 5000, 0 accepts all); an accepted F turns the reticle amber with thicker corner marks for 0.4 s (one steady change, no flashing) and increments the counter; up to 8 queued keys handled per frame; every raw F event is logged, so data can be re-scored offline. 500 ms is an engineering default for exploratory runs and must be frozen in a protocol before any confirmatory H-T4 run | `src/selection/focus_key.py`, `src/target_selection.py` | IMPLEMENTED | `tests/test_selection.py` (refractory filter), `tests/test_target_selection_app.py` (key-pass cap, feedback, write order) with a fake clock, window and camera; no real key presses or macOS key repeat; then the user's live session 2 of 2026-11-23 | 4 for the counter (2026-11-23): level 3 from the log of session 2 (35 raw F events, 6 accepted and 29 rejected by the refractory filter, 6 commit records); level 4 because the user confirmed the Selections counter ended at 6. Consistent with, but not verified: the 6 accepted events being the 5 taps plus 1 for the hold, and the 29 rejected events being macOS key auto-repeat during the hold. The amber feedback is not recorded as observed (not separately reported) |
| Session event log: one JSON Lines file per session, `data/sessions/session_<UTC start>_<6 hex>.jsonl`, format `focusbci.session.v1`, created exclusively (never overwritten) with mode 0600; logging on by default, `--no-log` writes nothing; a preflight before the camera opens refuses (exit 5) if `data/` or `data/sessions/` is a symbolic link or not a folder, resolves outside the repository or is not writable, or, inside a git work tree, git cannot confirm the files are git-ignored; allowlisted metadata only; times in seconds since a monotonic t0; committed selection and `system_latency_s` (software latency only, excluding OS input, queue wait, display and capture latency) defined in each file | `src/session/schema.py`, `src/session/event_log.py`, `src/session/metadata.py`, used by `src/target_selection.py` | IMPLEMENTED | `tests/test_event_log.py` (exclusive creation, 0600 under any umask, short writes, disk full, idempotent close, sync failure, preflight), `tests/test_session_metadata.py` (allowlist, git failures), `tests/test_target_selection_app.py` (exact record fields, identifier scan of every test session file); synthetic files in temporary folders, with a guard that the real `data/sessions/` is untouched; plus the agent-shell run of 2026-11-23 (preflight passed with the real git, then exit 4, no file created); then the user's two logged live runs of 2026-11-23, read by the agent only through the summary tool | 3 (2026-11-23): both session files complete with no issues, git-ignored, created with mode 0600 |
| Session summary tool: validates a session file (schema, ordering, field types, time ranges, commit pairing, counts, truncation, missing end record) and prints a "DESCRIPTIVE ONLY" report with status (complete / incomplete / invalid), issues, counts and n / min / median / max of timing fields; no percentiles, thresholds or hypothesis tests; exit 0 parsed, 5 invalid or unreadable, 2 invalid arguments | `src/session/summary.py` | IMPLEMENTED | `tests/test_session_summary.py`: every validator rule and the summary text, on synthetic files; then run by the agent, with the owner's approval, on the two real session files of 2026-11-23 | 2; on the two real session files of 2026-11-23 it reported both as complete with no issues, and its accepted-selection count agreed with the user's counter (6 = 6) |
| Target selection app: window `FOCUSBCI - TARGET SELECTION`, overlay title top-left, FPS top-right, reticle, controls `F: select   Q / ESC: quit` bottom-left, status `Selections: N \| Log: on` (or `off`) bottom-right; options `--camera-index`, `--width` + `--height`, `--refractory-ms`, `--lighting {dim,typical,bright,unspecified}`, `--no-log`; exit codes 0 normal end, 1 unexpected error, 2 invalid arguments, 3 window/GUI error, 4 camera error, 5 session log error, 130 Ctrl+C | `src/target_selection.py` | IMPLEMENTED | `tests/test_target_selection_app.py`: app loop, frame-size change, every exit path, Ctrl+C during cleanup, `--no-log`, with fakes; no real window or camera used; then the user's two logged live runs of 2026-11-23 (`--lighting typical`) | 4 (2026-11-23): level 3 from the log (real camera opened, 1920x1080 delivered, mean display-loop rates of 29.82 and 29.93 frames/s computed from frame timestamps, end by the Q key with exit code 0 in both sessions); level 4 because the user confirmed the app works and the Selections counter ended at 6 in session 2. Not separately reported, so not recorded as observed: the amber highlight, how many increments the hold produced, that every label was visible (at least the bottom-right status label, which the user read), the FPS value on screen |
| Optional object detector (Phase 3, in progress): YOLOX-S from the OpenCV Zoo run on the CPU by OpenCV's DNN module in a background thread that takes a new frame only when idle; the label of the object under the reticle centre is drawn (`Object: <label>`, `Object: none`, `Object: --`, `Object: -- (stale)`) and logged at each accepted F; rule: among detections with score at least 0.5 whose box contains the reticle centre pixel, the smallest box; `person` dropped after the per-anchor class choice and never shown, logged or counted; thresholds provisional until the protocol freezes them | `src/detection/`, `src/session/detection_schema.py`, used by `src/target_selection.py` | IMPLEMENTED | `tests/test_detection_geometry.py`, `tests/test_detection_target.py`, `tests/test_detection_nms.py`, `tests/test_detection_decode.py`, `tests/test_detection_worker.py`, `tests/test_detection_registry.py`, `tests/test_detection_layering.py`; synthetic arrays, fake detector and runner, real threads with handshakes; no model file, camera, window or network | 2; the real model was not used by the tests |
| Verified model loading: the file must be a registered name directly inside `models/` (no symbolic link, no `..`), git-ignored (fail-closed git check), and match the registered size and SHA-256; it is parsed from the same verified bytes, with no path fallback and no option to skip the checks | `src/detection/model_file.py`, `src/detection/registry.py`, `src/detection/opencv_dnn.py` | IMPLEMENTED | `tests/test_model_file.py` (synthetic bytes in temporary folders: missing file, directory, symbolic links, `..`, subfolder, git answer False or unknown, unregistered name, size and hash mismatch), `tests/test_detection_layering.py` (exactly one model-parsing call, from bytes) | 2 for the code by the tests. Level 3a for the model file, before the code was written (2026-11-23, agent shell, no camera): downloaded with the owner's approval, size 35,858,002 bytes and SHA-256 matched; `cv2.dnn.readNetFromONNX` parsed the verified bytes and a 640x640 synthetic input gave the expected (1, 8400, 85) output; forward time on synthetic random inputs, `net.forward` only, 20 runs after one warm-up: min 54.8 ms, median 55.8 ms, max 72.4 ms (not camera frames, not inside the app, no display loop running; not H-T3). Level 3a for the implemented loading code: the lead agent's probe ran it with the real model on 2026-11-23 (agent shell, no camera, synthetic input; exit 0, model verified; values in `RESEARCH_PLAN.md`); the app with `--model` has not been run with the real model |
| Detector probe (level 3a): verifies and loads the registered model, warms it up on the main thread, times inferences on synthetic input on a worker thread and measures main-thread tick intervals with the worker off and on; no camera, no window, no file written; prints n / min / median / max of each timing series plus one load time, detection totals and peak memory | `src/detector_probe.py` | IMPLEMENTED | `tests/test_detector_probe.py` with a fake detector and fake git; then the lead agent's run with the real model in the agent's shell on 2026-11-23 | 2; 3a (2026-11-23, agent shell, no camera, synthetic input, on battery with other processes active): run with the real model, exit 0; `detect()` including pre- and post-processing median 66.4 ms (zeros) and 69.3 ms (pattern), n = 20 each; peak resident set size of the probe process 420,610,048 bytes (all values in `RESEARCH_PLAN.md`); not camera frames, not the display loop, not H-T3, no hypothesis tested |
| Target selection with the detector (`--model PATH`, off by default; `--hide-target-label`; exit code 6 for a model-file, load or inference error): the model is checked and loaded before the logging preflight and the camera, so a bad model creates nothing; additive session-format fields (`phase` 3, `session_start.detector`, `detection` records, target fields in `selection_commit`, `session_end.detection_results`); without `--model` the app behaves and logs exactly as in Phase 2; the summary tool adds detector lines and never prints `person` or unknown labels | `src/target_selection.py`, `src/session/schema.py`, `src/session/summary.py`, `src/ui/overlay.py` | IMPLEMENTED | `tests/test_target_selection_app.py` (logged target equals the drawn label on the same frame, every target status, exit 6 before anything is created, mid-session inference error, no worker thread started by a startup failure, worker joined after Q and Ctrl+C, `--no-log` with `--model`), `tests/test_session_summary.py` (synthetic Phase 3 files, label guard), `tests/test_ui.py` (pixel-identical overlay with the detector off, label placement); existing Phase 2 assertions unchanged except the exit-code count and the exact-field check, which keeps exact equality for detector-off runs | 2; levels 3b and 4 (the owner's runs in Terminal.app with the camera and `--model`) pending |

Levels 3 and 4 were reached on 2026-11-22: the user ran `src/camera_test.py` from their own terminal on this Mac and confirmed live video, a visible FPS indicator and the window closing with Q or ESC. The agent could not reach level 3 itself, because macOS does not authorize camera capture for Python launched from the agent's shell. Not reported by the user, and therefore not recorded: the FPS value, the probe output, closing the window with the mouse, minimizing it, and Ctrl+C on the real device. Because `src/camera_test.py` changed in the approved refactor of 2026-11-23, the user ran the refactored code live on 2026-11-23 and confirmed that it still works (the instruction was to confirm live video, the FPS indicator and closing with Q or ESC; no FPS value was reported), so the refactored code is at level 4 too; the 2026-11-22 confirmation stays recorded for the pre-refactor code.

Supporting the Phase 2 automated tests, a mutation check caught each of a set of deliberately inserted plausible bugs, and independent multi-agent design and code reviews were run with confirmed findings fixed; none of this is device verification. Not covered by tests: the real camera, the real window and its keyboard focus, real key presses, macOS key repeat and real disk errors.

Phase 2 was completed on 2026-11-23 with the user's confirmation, in two exploratory developer self-test sessions of `src.target_selection` with logging on: session 1 (about 10 s, no F presses) and session 2 (about 34 s, full routine: click the window, about 10 s without presses, 5 slow taps of F at least 1 s apart, F held about 2 s, about 2 s wait, Q). The agent read them only through the summary tool, with the owner's approval. Level 3, from the log: both sessions complete with no issues, end reason quit_key, exit code 0; 1920x1080 delivered; 0 failed read attempts; mean display-loop rates of 29.82 and 29.93 frames/s, computed from frame timestamps (measured values for those sessions, not the FPS shown on screen); in session 2, 35 raw F events, 6 accepted, 29 rejected and 6 commit records; software-only system latency n = 6, median 0.112 ms (range 0.071 to 0.139 ms; it excludes OS input, queue wait, display and capture latency). Level 4, from the user: the app works, and the Selections counter ended at 6 in session 2, matching the 6 logged selections; the user's confirmation also covers session 1, in which no F press was logged, so F feedback could not have been observed there. Not separately reported by the user, and therefore not recorded as observed: the amber highlight with thicker corners on each tap, how many counter increments the hold produced, that every label was visible (at least the bottom-right status label was, since the user read the counter on it), and the FPS value on screen; whether an unlogged (`--no-log`) practice run was also made is unknown. Consistent with, but not verified (the summary gives aggregates only): the 6 accepted events being the 5 taps plus 1 for the hold, and the 29 rejected events being macOS key auto-repeat during the hold. Deviation, not an error: the first F event came 18.4 s after the first poll instead of about 10 s. Open question, not a finding about any hypothesis: the largest gap of a rejected F event to the previous F event was 482.2 ms, 17.8 ms below the 500 ms refractory period, and a gap just above 500 ms would have counted as an extra selection; if that gap is macOS's delay before key repeat starts (likely, not verified), a longer "Delay until repeat" setting would make a held F count as more than one selection. A read-only check found no custom macOS key-repeat values set, so the macOS defaults are in use; the default values themselves were not verified. The 500 ms default is not changed on the basis of one session; the question is recorded for the protocol phase (Phase 5) or a later change the owner approves. The code that ran is that of commit `746ed13` (checked by file modification times, not by a hash); the session files themselves record commit `7611b90` with tracked changes and untracked files present, so the commit stored in them does not fully identify the code. These are single-person infrastructure checks, not participant data and not under a protocol; no thresholds exist, and they test no IDEA-000 hypothesis and none of H-T2, H-T3 or H-T4. `src/camera_test.py` records, saves and transmits nothing; `src/target_selection.py` writes only its local session file (nothing with `--no-log`), and there is no network code under `src/`.

**Status history.**
- 2026-11-22: RESEARCHING. Registered as the core track with status RESEARCHING because a research plan exists (`RESEARCH_PLAN.md`) and Phase 1 groundwork has started; Phase 0 done; Phase 1 code written with automated tests passing (levels 1 and 2); nothing of the attention assistance exists.
- 2026-11-22: still RESEARCHING (no status change). Phase 1 completed: levels 3 and 4 reached when the user confirmed live video, a visible FPS indicator and a Q/ESC exit on the real camera. Phase 2 not started; it starts only with the user's authorization.
- 2026-11-23: still RESEARCHING (no status change). Phase 2 code (reticle, F-key proxy with refractory filter, session event log, summary tool, shared UI helpers) written with hardware-free automated tests passing (levels 1 and 2); levels 3 and 4 not reached, Phase 2 not complete; no hypothesis tested. Owner decisions: AI agents may run the summary tool on real session files and read only its aggregate output, never raw files under `data/sessions/` and never files of future participants; the extraction of shared helpers into `src/ui/` and the additive `Camera.failed_reads` counter are approved, which puts the refactored `src/camera_test.py` back at level 2 until it is run live again.
- 2026-11-23: still RESEARCHING (no status change). Phase 2 completed, confirmed by the user, in two exploratory developer self-test sessions (session 1, about 10 s, no F presses; session 2, about 34 s, full routine): level 3 from the session log, read by the agent only through the summary tool, and level 4 from the user's confirmation that the app works and that the Selections counter ended at 6, matching the 6 logged selections; the user also re-confirmed the refactored `src/camera_test.py` live. Not separately reported: the amber highlight, how many increments the hold produced, that every label was visible, the FPS value on screen. Infrastructure only, not participant data and not under a protocol; no hypothesis tested. Phase 3 remains TENTATIVE and not started.
- 2026-11-23: still RESEARCHING (no status change). Phase 3 started with the owner's authorization; at stop point S1 the owner approved the design and the model download (decisions O1 to O6, all option (a); engineering defaults adopted). The YOLOX-S model file was downloaded with the owner's approval and verified (size and SHA-256), and parsed and run on synthetic input in the agent's shell (level 3a, no camera); after the code was written, the probe of the implemented code also ran with the real model on synthetic input (level 3a, exit 0, no camera; not H-T3). Phase 3 code written with hardware-free automated tests passing (levels 1 and 2); levels 3b and 4 pending (the owner's runs in Terminal.app). `RESEARCH_PLAN.md` revised to 0.2.0, recorded as a revision by the owner's ruling (O6 (a)); IDEA-000-H2 and IDEA-000-E2 reworded to presented-object selection accuracy on predefined live cued trials (O3 (a)); a draft Phase 3 protocol with no thresholds and an empty deviation log added under `experiments/IDEA-000/`. No hypothesis tested.

---

### IDEA-001: Visual Perception & Neuroplasticity

| Field | Value |
|---|---|
| ID | IDEA-001 |
| Name | Visual Perception & Neuroplasticity |
| Status | PROPOSED |
| Registered | 2026-11-22 |
| Last updated | 2026-11-22 |
| Related documents | None yet |

**Description.** Investigate whether certain perceptual training, sensory stimuli or assistive technologies can improve specific visual capabilities. Candidate areas: visual perceptual learning; neuroplasticity; adaptive visual training; contrast processing; pattern recognition; visual rehabilitation; the interaction between retina, optic nerve and visual cortex.

**Motivation.** Scientific objective stated by the owner: investigate whether certain procedures produce measurable improvements in visual tasks and, only where evidence and appropriate clinical supervision exist, study their possible relevance for rehabilitation. Behavioural visual tasks can be run on an ordinary computer, although a consumer display limits measurement quality (see "Known feasibility").

**Proposer's cautions and non-goals.**
- Do not assume that myopia, astigmatism or other refractive errors can be corrected by brain training. Refractive errors are optical properties of the eye (its length and the optics of the cornea and lens); there is no established evidence that perceptual training changes them, and they are managed by eye-care professionals.
- Do not assume that any type of blindness can be recovered through brain training.
- Visual rehabilitation is clinical work and must be under clinical supervision; it is not carried out in this repository.
- No brain stimulation of any kind.
- No diagnosis, no treatment, no claims of improved eyesight. Anyone noticing changes in their vision should see an eye-care professional instead of relying on any training task.
- Not to be implemented yet.

**Evidence summary (preliminary; step 2 not started).**
- DEMONSTRATED: visual perceptual learning. In adults, practice on specific visual tasks (for example contrast detection or orientation discrimination) can improve performance on the trained task, and improvements are often specific to the trained stimulus features, location or eye (reviews: Sagi, 2011; Watanabe & Sasaki, 2015).
- Debated, therefore not labelled DEMONSTRATED: how far such improvements transfer to untrained tasks and to everyday vision, and where in the visual pathway the changes occur (early visual processing versus later read-out and decision stages). See "Scientific uncertainties".
- Clinical research area, outside this repository, to be reviewed at step 2: training approaches have been studied for conditions such as amblyopia and visual field loss after brain injury. Their clinical relevance is a question for supervised clinical studies.
- Not supported: correcting refractive errors (myopia, astigmatism) or restoring vision lost to retinal or optic-nerve damage through brain training. Nothing in this entry should be read as such a claim.

**Hypotheses.** Not yet defined (step 4). Illustrative candidates only, to be reviewed at step 4, all limited to healthy adult volunteers with normal or corrected-to-normal vision:
- IDEA-001-H1: repeated practice on a specific computer-based contrast detection task lowers the contrast threshold measured on that same task. Measures: contrast threshold estimated with an adaptive procedure, before and after training. Conditions: a trained group versus a control group that takes the same pre- and post-tests without training. Prediction: a larger threshold reduction in the trained group. Falsified if: the trained group's change does not exceed the control group's under the analysis fixed in advance.
- IDEA-001-H2 (only if H1 is supported): the improvement is specific to the trained stimulus. Measures: threshold change for the trained orientation and for an untrained orientation. Prediction: a smaller gain for the untrained orientation. Falsified if: the gain for the untrained orientation is not smaller under the analysis fixed in advance.

Rehabilitation hypotheses are not formulated in this repository; they require clinical partners.

**Known feasibility.** Not yet analysed (step 3). Initial notes: simple behavioural visual tasks can be built locally, but an uncalibrated consumer display limits measurement quality (luminance resolution, gamma, ambient light, viewing distance). The current OpenCV window is not a psychophysics tool; stimulus timing and contrast control would need evaluation before any experiment.

**Scientific uncertainties.**
- Specificity versus transfer of perceptual learning, and which protocols favour transfer.
- Separating genuine perceptual change from familiarity with the task, response strategy or attention.
- Stability of improvements over time.
- Validity of thresholds measured on an uncalibrated screen.
- Relevance of laboratory improvements to everyday vision.

**Technological dependencies.** None in the repository yet. Would need: a stimulus presentation method with controlled contrast and timing (to be evaluated; no dependency added now); display calibration or at least documented display settings; an adaptive threshold procedure (for example a staircase); local response logging, possibly shared with the Phase 2 logging of IDEA-000.

**Risks.**
- Misleading claims about improving eyesight. Mitigation: the cautions above in every document about this idea; results reported only as task-specific performance.
- People delaying proper eye care. Mitigation: explicit advice to see an eye-care professional; no diagnostic or treatment features.
- Photosensitivity with flickering stimuli. Mitigation: avoid flicker; screening if a reviewed protocol ever requires it.
- Eye strain and fatigue. Mitigation: short sessions and breaks.
- Privacy of performance data. Mitigation: local storage under `data/sessions/`, pseudonymous identifiers, never committed.
- False positives from small samples. Mitigation: success criteria fixed in advance; limitations reported.

**Possible experiments (future work, not designed or approved).**
- IDEA-001-E1: literature review as part of step 2, covering perceptual learning, its specificity and transfer, and the state of clinical evidence, with citations verified against the original sources.
- IDEA-001-E2: behavioural pilot with consenting healthy adult volunteers: pre-test, several short practice sessions on one contrast detection or orientation discrimination task, post-test on trained and untrained stimuli. Non-invasive, no stimulation, no clinical populations, no claims about refractive error, with informed consent and appropriate ethics review.

**Lifecycle progress.**
- [x] 1. Register the idea
- [ ] 2. Analyse scientific background
- [ ] 3. Analyse technological feasibility
- [ ] 4. Define testable hypotheses
- [ ] 5. Design an experiment, when applicable
- [ ] 6. Independent prototype (under `experiments/`)
- [ ] 7. Tests and measurement of results
- [ ] 8. Integration into the system, only if justified

**Implementation and verification.** Nothing implemented.

**Status history.**
- 2026-11-22: PROPOSED. Registered from the project owner's proposal with the cautions above; not to be implemented yet.

---

### IDEA-002: AI-Assisted Cognitive Augmentation

| Field | Value |
|---|---|
| ID | IDEA-002 |
| Name | AI-Assisted Cognitive Augmentation |
| Status | PROPOSED |
| Registered | 2026-11-22 |
| Last updated | 2026-11-22 |
| Related documents | None yet |

**Description.** Investigate the future possibility of an AI-assisted neural interface able to collaborate with certain human cognitive processes. Conceptual example: a student wants to learn some material and remember it during an exam the next day. The future vision would investigate technologies that could support voluntary attention, encoding of information, memory consolidation, retrieval of information, adaptive learning, the interaction between AI systems and neural circuits, and, eventually, bidirectional communication between brain and technology. The long-term ambition includes exploring implantable neural interfaces, which belong exclusively to future specialized research.

**Motivation.** Learning and remembering are central everyday tasks. Some behavioural techniques already have strong evidence, and AI could adapt them to each learner; the open question is how far technology, including neural technology in the long term, can support these processes in a measurable and safe way.

**Proposer's cautions and non-goals.**
- No promises or assumptions of automatic IQ gains, perfect memory, direct knowledge transfer or 100 % concentration.
- Implantable neural interfaces belong only to future specialized clinical research by qualified institutions; never personal experimentation and never implemented in this repository.
- No brain stimulation of any kind and no implants in this repository.
- Not to be implemented yet.

**Evidence summary (preliminary; step 2 not started).**
- DEMONSTRATED: retrieval practice (testing oneself) and spaced (distributed) practice improve long-term retention compared with restudying or massed study, across many studies and materials (Roediger & Karpicke, 2006; Cepeda et al., 2006; review: Dunlosky et al., 2013). The benefit depends on the material, the delay and the learner; in Roediger & Karpicke (2006) restudying was better at an immediate test and retrieval practice better at delayed tests.
- DEMONSTRATED (a negative finding): a large review found extensive evidence that brain-training interventions improve performance on the trained tasks, less evidence for closely related tasks and little evidence for broader or everyday cognitive benefits (Simons et al., 2016).
- DEMONSTRATED at group level in laboratory studies: brain activity measured during study (for example with EEG or fMRI) differs on average between items later remembered and items later forgotten (review: Paller & Wagner, 2002). How reliably such signals predict memory for a single item in a single person is a scientific uncertainty, not a demonstrated capability.
- Research area outside this repository, to be reviewed at step 2: memory-related neurotechnology, such as targeted memory reactivation with cues presented during sleep (an early study: Rasch et al., 2007) and stimulation or implanted systems studied in clinical settings. These approaches are out of scope here; they are literature-review topics only.
- SPECULATIVE: an AI system interacting directly with neural circuits for everyday learning; bidirectional brain-technology communication for cognition; implantable interfaces for healthy learners.
- HYPOTHESIS: that any adaptive learning system built in this project improves learning. Adaptive scheduling software exists, but its benefit here would have to be tested.

**Hypotheses.** Not yet defined (step 4). Illustrative candidates only, to be reviewed at step 4, all behavioural and non-invasive:
- IDEA-002-H1: for a defined set of neutral study material (for example word pairs), studying with retrieval practice yields higher recall at a delayed test (for example the next day) than restudying for the same time. Measures: proportion of items correctly recalled at the delayed test. Conditions: retrieval practice versus restudy, same items and total study time. Prediction: higher delayed recall with retrieval practice. Falsified if: delayed recall is not higher under the analysis fixed in advance. This replicates a DEMONSTRATED effect; its purpose would be to check the project's measurement pipeline, not to discover a new effect.
- IDEA-002-H2: an adaptive schedule that chooses the next item from the learner's own recall history yields higher delayed recall than a fixed schedule with the same total study time. Measures: as in H1. Conditions: adaptive versus fixed schedule, same items and total study time. Prediction: higher delayed recall with the adaptive schedule. Falsified if: delayed recall is not higher under the analysis fixed in advance.
- IDEA-002-H3 (link to IDEA-000): items a learner marks with a keypress as "studied with full attention" are recalled better at the delayed test than unmarked items. Measures: delayed recall for marked versus unmarked items. Prediction: higher recall for marked items. Falsified if: no difference under the analysis fixed in advance. The keypress is a self-report proxy, not attention detection, and the comparison is correlational: a positive result could reflect item difficulty or the learner's own judgement of learning, and would not show that attention caused better recall.

**Known feasibility.** Not yet analysed (step 3). Initial notes: behavioural study and test tasks with local logging are feasible with standard tools and no special hardware. Anything involving neural recording belongs to the later exploratory tracks (non-invasive EEG), which are not registered yet. Stimulation and implants are excluded here by rule.

**Scientific uncertainties.**
- How well laboratory memory effects generalize to real exams and real study material.
- Individual differences in learning strategies, sleep and motivation.
- Whether any non-invasive signal can measure attention or encoding reliably enough to adapt learning in real time.
- Mechanisms and replicability of memory-related neurotechnology findings.
- Ethical questions raised by any technology that aims to change memory.

**Technological dependencies.** None in the repository yet. Would need: local study and test task software; neutral study material free of copyright and personal content; a scheduling algorithm; local response logging (possibly shared with the Phase 2 logging of IDEA-000). Any AI model would run locally by default and no learner data would be sent to cloud services. Neural recording would depend on a future, separately registered EEG track.

**Risks.**
- Over-claiming (for example "remember everything for your exam"). Mitigation: the cautions above; results reported only as measured recall on defined tasks.
- Pressure on learners or reliance on a tool instead of established study methods. Mitigation: no claims; established techniques described as such.
- Privacy of learning and performance data. Mitigation: local storage under `data/sessions/`, pseudonymous identifiers, never committed; no personal exam material in experiments.
- Drift towards stimulation, sleep interventions or implants. Mitigation: explicitly out of scope; covered only by literature review.
- Weak conclusions from small samples. Mitigation: success criteria fixed in advance; limitations reported.

**Possible experiments (future work, not designed or approved).**
- IDEA-002-E1: literature review as part of step 2, covering learning techniques, brain-training transfer and memory-related neurotechnology, with citations verified against the original sources.
- IDEA-002-E2: within-participant behavioural pilot comparing retrieval practice with restudy on neutral material, with a delayed recall test. Consenting adult volunteers, informed consent and appropriate ethics review; no stimulation, no sleep interventions.
- IDEA-002-E3: behavioural pilot comparing an adaptive schedule with a fixed schedule of equal total study time, under the same conditions as E2.

**Lifecycle progress.**
- [x] 1. Register the idea
- [ ] 2. Analyse scientific background
- [ ] 3. Analyse technological feasibility
- [ ] 4. Define testable hypotheses
- [ ] 5. Design an experiment, when applicable
- [ ] 6. Independent prototype (under `experiments/`)
- [ ] 7. Tests and measurement of results
- [ ] 8. Integration into the system, only if justified

**Implementation and verification.** Nothing implemented.

**Status history.**
- 2026-11-22: PROPOSED. Registered from the project owner's proposal with the cautions above; not to be implemented yet.

---

### IDEA-003: Interactive Session Explorer & Smart-Lens Interface Simulation

| Field | Value |
|---|---|
| ID | IDEA-003 |
| Name | Interactive Session Explorer & Smart-Lens Interface Simulation |
| Status | PROPOSED |
| Registered | 2026-11-23 |
| Last updated | 2026-11-23 |
| Related documents | None yet |

**Description.** Interface ideas from the owner for FocusBCI, inspired by reference images the owner shared in the conversation (third-party concept interfaces: a dark dashboard with a dense particle visualization and a control panel, an augmented-reality running heads-up display, a photo of a smart contact lens prototype and a concept video still of a contact-lens interface). The images are inspiration only, not evidence, and the products, companies and brands they show are not named in this catalogue. The idea has four parts:

1. A dark, dashboard-style visual interface for FocusBCI.
2. A central visualization that moves fluidly and rotates through 360 degrees.
3. Instead of a narration, tapping or clicking a node opens a panel that describes what was happening at that moment.
4. A smart-contact-lens-style heads-up display (HUD) interface: lens edge, translucent side panels, concentric rings at the centre as the reticle, a label with a leader line pointing at the selected object, and a bottom bar of modes.

The owner sees the current camera and the fixed central reticle of IDEA-000 as a stand-in for a smart lens. This matches the long-term conceptual chain of IDEA-000, which starts with "Smart Lens / Eye Tracking": in the stand-in the reticle takes the place of gaze, but it shows where the camera points, not where the user looks.

Six interactive mockups were shown only inside the chat conversation on 2026-11-23; they are not saved in the repository and not published anywhere:

- (a) a dark dashboard with the session drawn as a horizontal particle "river";
- (b) a vertical "bloom" (stem and crown of particles) with a control panel (layers, density, motion, colour);
- (c) a 3D rotating bloom with a narrated playback of a session;
- (d) a 3D event network with clickable event nodes and a floating detail card stating what the system did, the real value behind it and its verification level;
- (e) a first-person smart-lens HUD simulation (green panels) in a drawn scene, where the F key selects using the same refractory rule as the real app, with its default of 500 ms;
- (f) a glass-style lens HUD (lens edge, translucent panels, concentric rings, a leader-line tag reading "object: unidentified, Phase 3", an activity list and a mode bar).

In mockups (a) to (d) the totals were real aggregate values of session 2 of the 2026-11-23 developer self-test (IDEA-000 Phase 2), while the position and timing of individual points were illustrative, and each mockup said so. Mockups (e) and (f) showed only what the viewer did inside the mockup; nothing was saved.

**Motivation.** To make the project's logged sessions easier to inspect and the system's state easier to understand, and to explore, without any lens hardware, how the smart-lens step of the IDEA-000 conceptual chain could look, using the existing camera and central reticle as a stand-in. Whether such interfaces actually help is untested (IDEA-003-H1 and IDEA-003-H2).

**Proposer's cautions and non-goals.** Design principles agreed with the owner for the mockups, carried into this entry as constraints:
- Show only real data; label anything illustrative or simulated as such.
- Show verification levels (code written, automated tests, device, observed by the user) in the interface.
- Points are events (frames, key presses), not neurons: no brain imagery and no wording that implies brain data the project does not have. A brain-shaped view is only justified once real neural data exists, which belongs to a future, separately registered EEG track (not registered yet).
- Never "intention detected": the interface says "you pressed F". The F key is a manual keypress used as an experimental proxy; it is never thought detection.
- Capabilities that do not exist are shown as such, with their phase (object identity: IDEA-000 Phase 3; focus mode: IDEA-000 Phase 4); an object label is never faked.
- No faces or other personal data in the interface.
- Local only: no server, no network, no content delivery network (CDN) and no cloud publishing; session files never leave the Mac.
- The reticle shows where the camera points, not where the user looks.
- Not to be implemented until the owner approves it through the lifecycle.

**Evidence summary (preliminary; step 2 not started).**

| Element | Label | Note |
|---|---|---|
| Heads-up displays and augmented-reality head-mounted displays as a technology | To be reviewed at step 2 | Expected to be DEMONSTRATED as a technology in general, but no reference has been verified for this entry; until one is checked and listed in section 5, it is not labelled DEMONSTRATED (section 1.1). |
| Smart contact lenses with a display | To be reviewed at step 2 | The state of the art has not been verified; no products or results are claimed here. |
| Smart lens as an interface component for this project | SPECULATIVE | Consistent with the IDEA-000 row "Smart lens as an interface component for this purpose". No lens hardware is involved; the camera and central reticle are only a stand-in. |
| That such interfaces help users understand the system or help researchers inspect sessions | HYPOTHESIS | Untested (IDEA-003-H1, IDEA-003-H2). The mockups shown in the conversation are not evidence. |
| A world-facing camera for a first-person view can be selected on this Mac with the existing `--camera-index` option | HYPOTHESIS | The built-in camera faces the user. One option named in the conversation is a phone used as the Mac's camera; possible but not verified (IDEA-003-E4). |

**Hypotheses.** Not yet defined (step 4). Provisional candidates only, to be reviewed at step 4; no thresholds are set:
- IDEA-003-H1 (usability of the session explorer): with the explorer, a person answers predefined factual questions about a session (for example how many selections were accepted, when the first one happened, how many F events were rejected) faster and/or more accurately than with the text output of the summary tool. Measures: time to answer and proportion of correct answers to the predefined questions. Conditions: the explorer versus the text output of the summary tool (`src/session/summary.py`), for the same session and questions. Prediction: faster and/or more accurate answers with the explorer. Falsified if: there is no improvement under the analysis fixed in advance.
- IDEA-003-H2 (clarity of the lens-style HUD): compared with the current OpenCV window, a person identifies the system state (what is selected, whether a press was accepted or ignored, which capabilities are not implemented) more accurately with the HUD simulation. Measures: proportion of correct identifications of the system state. Conditions: the HUD simulation versus the current OpenCV window of the target selection app (`src/target_selection.py`). Prediction: more accurate identification with the HUD simulation. Falsified if: identification is not more accurate under the analysis fixed in advance.

Both are behavioural and would need consenting volunteers, informed consent and appropriate ethics review if run with anyone other than the owner; a single-person self-test cannot establish them.

**Known feasibility.** Not yet analysed (step 3). Initial notes: no code, file or prototype for this idea exists in the repository. Visualizing logged session events (frames, key presses) in an explorer is an engineering task using standard techniques and makes no research claim. The technology is an open choice, for example a static local HTML page generated by Python (no server, no network, no new dependency) versus a native window; no dependency is added without the owner's approval. A per-event explorer would read session files locally inside the app, which is allowed; AI agents still never read raw session files. The built-in camera faces the user, so a first-person view would need a world-facing camera (not verified; see "Evidence summary"). Object identity under the reticle depends on IDEA-000 Phase 3 (in progress since 2026-11-23: code at level 2, not yet run on camera frames) and focus mode on IDEA-000 Phase 4 (not started); until they are verified on the device an interface can only show them as not available.

**Scientific uncertainties.**
- Whether a visual explorer or a HUD helps people understand sessions and the system state, or instead adds load or distracts, compared with plain text output or the current window.
- Whether brain-like or polished visuals lead viewers to read neural sensing or a finished product into the system, even when labelled.
- Which predefined questions and system states are fair, representative measures for H1 and H2.
- How a trade-off between time to answer and accuracy (one better, the other worse) counts for H1; to be fixed at step 4 before any data is collected.

**Technological dependencies.**
- Existing (IDEA-000 Phase 2): the session file format `focusbci.session.v1` (JSON Lines under `data/sessions/`), the summary tool `src/session/summary.py`, the fixed central reticle and the `--camera-index` option of `src/target_selection.py`.
- In progress: IDEA-000 Phase 3 (object identity under the reticle; code at level 2, not yet verified on the device). Future, not started: Phase 4 (focus mode).
- Not chosen: the interface technology (for example a static local HTML page generated by Python, or a native window); a world-facing camera for a first-person view (not verified). No dependency is added without the owner's approval.

**Risks.**
- Over-claiming: brain-like visuals or a polished demo read as neural sensing or as a finished product. Mitigation: points shown as events, not neurons; no brain imagery; "you pressed F", never "intention detected"; illustrative or simulated content labelled as such; verification levels shown; capabilities that do not exist shown with their phase; the reticle described as where the camera points, not where the user looks.
- Privacy: session data shown in an interface must not be exported, shared or published. Mitigation: local only (no server, no network, no CDN, no cloud publishing); session files never leave the Mac; no faces or other personal data in the interface; AI agents read only the summary tool's output, never raw session files.
- Ethics: testing H1 or H2 with other people. Mitigation: consenting volunteers, informed consent and appropriate ethics review before any data is collected; only the minimum necessary data.
- Scope: competing with IDEA-000 Phases 3 and 4 for time. Mitigation: the placement in the roadmap is the owner's decision; registering IDEA-003 does not change the IDEA-000 phase order; nothing is built before the owner approves it through the lifecycle.
- Resemblance to third-party products. Mitigation: take principles from the reference images, not names, branding or exact layouts.
- Visual discomfort from moving or animated displays. Mitigation: no flashing or flickering elements (section 1.6).

**Possible experiments (future work, not designed or approved).**
- IDEA-003-E1: literature review as part of step 2, covering heads-up displays, augmented-reality head-mounted displays and the state of smart contact lenses with a display, with references verified against the original sources.
- IDEA-003-E2: usability comparison for IDEA-003-H1: predefined factual questions about a session answered with the explorer versus the summary tool's text output. An owner self-test cannot establish H1; with anyone else, only consenting volunteers, with informed consent and appropriate ethics review.
- IDEA-003-E3: clarity comparison for IDEA-003-H2: identification of the system state with the HUD simulation versus the current OpenCV window, under the same conditions as E2.
- IDEA-003-E4: technical check, run by the owner from their own terminal, of whether a world-facing camera (for example a phone used as the Mac's camera) can be selected with the existing `--camera-index` option.

**Lifecycle progress.**
- [x] 1. Register the idea
- [ ] 2. Analyse scientific background
- [ ] 3. Analyse technological feasibility
- [ ] 4. Define testable hypotheses
- [ ] 5. Design an experiment, when applicable
- [ ] 6. Independent prototype (under `experiments/`)
- [ ] 7. Tests and measurement of results
- [ ] 8. Integration into the system, only if justified

**Implementation and verification.** Nothing implemented. No code, file or prototype for this idea exists in the repository and no dependency was added; the six mockups described above were shown only inside the chat conversation on 2026-11-23, are not saved in the repository or published, and are not a step 6 prototype.

**Status history.**
- 2026-11-23: PROPOSED. Registered from the project owner's proposal with the cautions above; not to be implemented yet.

---

## 5. References and further reading

**These citations must be verified against the original sources before being relied on.** On 2026-11-22 a web search confirmed that each publication exists with the authors, year, title and venue given here and that its topic matches the note; the full texts have not been reviewed, so check details and current evidence before use. Where no citation is given, the entries name research areas instead.

IDEA-000:

- Posner, M. I. (1980). Orienting of attention. *Quarterly Journal of Experimental Psychology*. (Spatial cueing; voluntary orienting of attention.)
- Egly, R., Driver, J., & Rafal, R. D. (1994). Shifting visual attention between objects and locations: Evidence from normal and parietal lesion subjects. *Journal of Experimental Psychology: General*. (Object-based attention.)
- Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You Only Look Once: Unified, real-time object detection. *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*. (Real-time object detection.)
- Duchowski, A. T. (2002). A breadth-first survey of eye-tracking applications. *Behavior Research Methods, Instruments, & Computers*. (Eye tracking in research and interaction.)
- Wolpaw, J. R., Birbaumer, N., McFarland, D. J., Pfurtscheller, G., & Vaughan, T. M. (2002). Brain-computer interfaces for communication and control. *Clinical Neurophysiology*. (Review of BCI signals and applications.)

IDEA-001:

- Sagi, D. (2011). Perceptual learning in Vision Research. *Vision Research*. (Review of visual perceptual learning and its specificity.)
- Watanabe, T., & Sasaki, Y. (2015). Perceptual learning: Toward a comprehensive theory. *Annual Review of Psychology*. (Review of mechanisms of visual perceptual learning.)

IDEA-002:

- Roediger, H. L., & Karpicke, J. D. (2006). Test-enhanced learning: Taking memory tests improves long-term retention. *Psychological Science*. (Retrieval practice.)
- Cepeda, N. J., Pashler, H., Vul, E., Wixted, J. T., & Rohrer, D. (2006). Distributed practice in verbal recall tasks: A review and quantitative synthesis. *Psychological Bulletin*. (Spaced practice.)
- Dunlosky, J., Rawson, K. A., Marsh, E. J., Nathan, M. J., & Willingham, D. T. (2013). Improving students' learning with effective learning techniques: Promising directions from cognitive and educational psychology. *Psychological Science in the Public Interest*. (Review of learning techniques.)
- Simons, D. J., Boot, W. R., Charness, N., Gathercole, S. E., Chabris, C. F., Hambrick, D. Z., & Stine-Morrow, E. A. L. (2016). Do "brain-training" programs work? *Psychological Science in the Public Interest*. (Transfer from brain training.)
- Paller, K. A., & Wagner, A. D. (2002). Observing the transformation of experience into memory. *Trends in Cognitive Sciences*. (Brain activity during study related to later memory.)
- Rasch, B., Büchel, C., Gais, S., & Born, J. (2007). Odor cues during slow-wave sleep prompt declarative memory consolidation. *Science*. (Early targeted memory reactivation study; literature review only.)

IDEA-003:

- No reference has been verified yet. References on heads-up displays, augmented-reality head-mounted displays and smart contact lenses with a display are to be found and verified at step 2.
