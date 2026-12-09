# IDEA-000 Phase 3 detector protocol (H-T1, H-T3): DRAFT

| Field | Value |
| --- | --- |
| Protocol | IDEA-000 Phase 3 detector protocol |
| Version | 0.1 (**DRAFT, not frozen**) |
| Date | 2026-11-23 |
| Research plan | `RESEARCH_PLAN.md`, plan version 0.2.0 |
| Hypotheses | H-T1 (presented-object selection accuracy) and H-T3 (display-loop rate and result age with the detector on), as worded in `RESEARCH_PLAN.md` 0.2.0 |
| Deviation log | `experiments/IDEA-000/deviations.md` |
| Status | DRAFT. Every threshold and every trial-design item below is **TO BE FIXED BY OWNER**. No confirmatory data may be collected under this draft. |

> This draft contains no results, no thresholds and no data. It records the decisions already
> made, the open items with their options, and arithmetic (no data) that helps the owner fix them.
> Nothing in it has been run. The F key is an experimental proxy for a voluntary focus intention,
> a deliberate key press, never thought detection.

---

## 1. Rules

- **Freeze.** At stop point S3, after the descriptive report of the exploratory runs, the owner
  fixes every item marked TO BE FIXED BY OWNER, rules on the cue scope (section 3) and commits this
  file as version 1.0. AI agents never commit or push; the freezing commit is the owner's.
- **Before any confirmatory data**, the owner's commits also contain the pre-generated trial lists
  (saved as text files in this folder) and a confirmatory analysis script frozen before any
  confirmatory data exist. The script is tested only on synthetic files, and `src/` never imports
  it. None of these files exists yet.
- **Agent role.** For the items fixed at S3 the agent supplies arithmetic only, never values.
- **Changes after the freeze** are recorded in `experiments/IDEA-000/deviations.md` (date,
  description, reason, expected impact), or made as a new protocol version committed before any
  further data.
- **Exploratory runs before the freeze (step 3.3).** Free selections: the owner presses F on
  objects of the owner's choice, in any order and number, with no cues and no trial list. They are reported
  descriptively only, each value as "single-session exploratory developer self-test, run and
  observed by the user on <date>": inference time per call (with load and warm-up separately), the
  display-loop rate with the detector off and on (A-B-A-B blocks in one sitting, same light and
  resolution; power and thermal state noted, not measured), the result ages and frame lag at
  selection, the target-status counts and the target-label counts. No pass or fail, no p-values,
  no claim about H-T1 or H-T3, and no label-agreement or accuracy figure.
- **Pilot rule** (decision O5 (a)): data from the exploratory runs may inform numeric thresholds
  only; they do not shape the trial design. Section 9 lists which values they informed.
- **Privacy.** No frame, crop, ROI pixel or video is stored at any point; frames exist only in
  process memory. `person` is never shown, logged or counted. Agents read session files only
  through `.venv/bin/python -m src.session.summary`, never the raw files. Stop a run if anyone else
  enters the camera's view.

## 2. Decisions already fixed (stop point S1, 2026-11-23)

Qualitative decisions of the owner, all option (a):

| Decision | Content |
| --- | --- |
| O1 | Design scope: an optional, local, CPU-only detector inside `src/target_selection.py` (`--model`), no new packages, no images stored, `person` never shown or logged, AGPL-licensed models excluded, and the engineering defaults of the approved design. |
| O2 | Download approved (and done): YOLOX-S from the OpenCV Zoo, `object_detection_yolox_2022nov.onnx`, 35,858,002 bytes, SHA-256 `c5c2d13e59ae883e6af3b45daea64af4833a4951c92d116ec270d9ddbe998063`, Apache-2.0 (downloaded and verified on 2026-11-23). |
| O3 | The detector's accuracy in isolation is not measured in Phase 3 (it would need labelled stored frames). H-T1 is measured at system level as presented-object selection accuracy, with live cued presentation trials that store no frames. |
| O4 | Form of H-T3: a low percentile of the per-frame display-loop rate with the detector on is at least `F_min`, **and** the `q`-th percentile of the per-frame result age over the displayed frames is at most `RA_max`. Both must pass. |
| O5 | Pilot rule (section 1). |
| O6 | The change of `RESEARCH_PLAN.md` to 0.2.0 is recorded as a plan revision, not as a deviation. |

## 3. Open scope question: cue delivery and phase (D19)

Cued trials deliver cues, and the phase plan assigns cues to Phase 5. The owner rules at S3:

| Item | Options | Ruling |
| --- | --- | --- |
| Cue delivery | A: a printed trial list, joined to the session file offline by trial order; B: a static cue label inside the app (not implemented) | TO BE FIXED BY OWNER |
| Phase of the cued H-T1 trials | Stay in Phase 3; or move to Phase 5, in which case the Phase 3 confirmatory runs cover H-T3 only | TO BE FIXED BY OWNER |

## 4. H-T1: presented-object selection accuracy

**Construct.** With the built-in camera facing the user, the participant holds the cued object at
the fixed reticle and presses F; the object moves to the reticle, not a reticle pointed at the
world. The system's output for the frame shown at that F press is logged (`target_status` and
`target` in the `selection_commit` record); the frame stays in memory only. The measure is system
level: detector, object-under-reticle rule, the participant's alignment and the lighting together.

**What it can measure:** presented-object selection accuracy at F; a confusion table and
per-category counts; the score distribution, result age, inference time and display-loop rate;
offline re-scoring of other rules or thresholds from the logged candidates (exploratory only).

**What it cannot measure:** ground truth independent of the participant's compliance; the
detector's accuracy in isolation; IoU or mAP; other models or rules on identical inputs; why a miss
happened; comparability with COCO; anything beyond one person, one room, one camera and the named
object instances; accuracy for a naive presenter (the owner's presentation habits are shaped by
the exploratory runs with a visible label).

| Item | Options and rules | Value |
| --- | --- | --- |
| Trial type and `p0` | `p0` is the highest match rate that any system output independent of the cue can reach under the frozen cue allocation. Proposed: every output other than the cued label (`none_at_center`, `no_result_yet`, `stale_result`, any other class) scores as incorrect. **T1-A:** one object held; cue uniform and balanced over `k` distinct categories; `p0 = 1/k`, with `k` the number of cue categories, not of visible objects; tests the identification of one presented object, not a choice among visible candidates. **T1-B:** two objects of different categories held; the cued member drawn at random, balanced within each pair, and placed under the reticle; `p0 = 1/2`; the distractor's distance from the reticle decides whether the rule's choice among candidates is exercised at all, so it is fixed here. | TO BE FIXED BY OWNER |
| Categories, `k`, instances | Chosen on the criteria below and on availability, not on exploratory outcomes. | TO BE FIXED BY OWNER |
| Minimum useful accuracy `A_min` and decision rule | V1: exact one-sided binomial test against `p0`, plus a point estimate of at least `A_min`. V2: one-sided exact test against `A_min`, that is, an exact one-sided Clopper-Pearson 95 % lower bound of at least `A_min` (named here because the plan's metrics table gives a Wilson interval only as an example). | TO BE FIXED BY OWNER |
| α, sidedness, `n`, analysis unit | One-sided α = 0.05 matches H0 "accuracy ≤ `p0`". `n` fixed and balanced; randomized blocks with a fixed seed; practice trials excluded; no optional stopping. The binomial p-value and bound assume independent trials, which is not expected to hold: either (a) a block-level analysis with the block as unit, or (b) the binomial result reported as conditional on independence. Either way the claim covers only the named instances, this person, room and camera. | TO BE FIXED BY OWNER |
| Interim viewing | None: confirmatory files are not summarised and no outcome is viewed until `n` is complete. Until then only completeness and the accepted-F count are checked, without label or status counts (needs the summary option of section 8). The frozen script runs once, on the complete set. | TO BE FIXED BY OWNER (rule proposed by the approved design) |
| Display condition | Blind (`--hide-target-label`: the detector runs and logs, no label is drawn) or visible (a visible label lets the presenter adjust the object until it is right, which inflates accuracy). The session file does not record which condition a run used (a hidden-label run and a visible-label run write the same fields); unless the owner approves an additive session field for it before any exploratory (3.3) run, the condition of every run is written down at the time of the run, outside the session file (for example in the owner's run notes). | TO BE FIXED BY OWNER |
| Presentation procedure | Distance, orientation, hand position and hold time before F, written down before the confirmatory runs | TO BE FIXED BY OWNER |
| Scoring, exclusions and voiding | Proposed rules: every accepted F on a planned trial is scored; any status other than `target`, and any label other than the cue, is incorrect; no trial is excluded for its status. A trial is flagged only during the run, before the next trial, by writing its number in the deviation log; no flag after any outcome has been seen. Join check: before each F the owner checks that the on-screen selection counter equals the trial number minus 1; a mismatch voids the run from that trial on. A camera error voids the affected trial. | TO BE FIXED BY OWNER |
| Trial lists | Seeded, balanced lists (category per trial), saved as text in this folder before the run | TO BE FIXED BY OWNER (seed and lists) |
| `refractory_ms` | Current engineering default 500 ms (`--refractory-ms`). Open question from Phase 2: the largest gap of a rejected F event to the previous F event was 482.2 ms in one exploratory session; key auto-repeat is a likely, not verified, cause (`RESEARCH_PLAN.md`, Current Limitations). | TO BE FIXED BY OWNER |

**Category criteria:** in the COCO-80 class list, hand-holdable, rigid, safe near the face, not
worn, not a person or animal, no personal content.

**Candidates meeting the criteria** (unordered): cup, bottle, book, remote, banana, apple, orange,
toothbrush, spoon, bowl, mouse, clock, vase. **Excluded:** teddy bear (not rigid), person, knife,
scissors, fork, wine glass, fixed or large items, worn items, and `cell phone` if an iPhone is used
as the camera.

Published YOLOX-S per-class AP on COCO val2017 (0 to 100), as read from the OpenCV Zoo README for
this model during the Phase 3 design (2026-11-23) and not re-read for this draft. Informational
only: COCO shows objects in context, not held up close to this camera, so these values are not
evidence for this setup and must not guide the category choice towards an expected result.

| cup | bottle | book | remote | banana | apple | orange | toothbrush | spoon | bowl | mouse | clock | vase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 39.8 | 37.3 | 15.0 | 24.3 | 27.9 | 17.6 | 29.4 | 19.4 | 14.9 | 43.3 | 57.8 | 48.6 | 37.0 |

**Exact binomial arithmetic** (no data; one-sided α = 0.05; independence assumed; recomputed for
this draft with the Python standard library in exact rational arithmetic). Minimum number correct
out of `n` for the exact one-sided binomial test against `p0` (V1 also requires a point estimate of
at least `A_min`, that is, at least `ceil(A_min × n)` correct):

| Test | n = 20 | 30 | 40 | 60 | 80 | 100 |
| --- | --- | --- | --- | --- | --- | --- |
| vs `p0` = 1/2 | 15 | 20 | 26 | 37 | 48 | 59 |
| vs `p0` = 1/4 | 9 | 13 | 16 | 22 | 27 | 33 |
| vs `p0` = 1/6 | 7 | 10 | 12 | 16 | 20 | 24 |
| vs `p0` = 1/8 | 6 | 8 | 10 | 13 | 16 | 19 |

V2 examples (minimum number correct; the last column is the chance of passing if the true
accuracy were the stated value: hypothetical, not an estimate):

| `A_min` | Needed correct | Chance of passing at a hypothetical true accuracy |
| --- | --- | --- |
| 0.8 | 37/40, 54/60, 87/100 | 0.42, 0.61, 0.88 at 0.90 |
| 0.9 | 40/40, 59/60, 96/100 | at most 0.024 at 0.90; at most 0.44 at 0.95 |
| 0.7 | 34/40, 49/60 | not computed |

## 5. H-T3: display-loop rate and result age with the detector on

The form is fixed by decision O4 (a); the numbers are not.

| Item | Definition and options | Value |
| --- | --- | --- |
| Rate statistic | A low percentile of the per-frame display-loop rate `1 / Δt`, with `Δt` between the `t_read_end_s` values of consecutive `frame` records, detector on. Other statistics (a low percentile of frame counts in 1 s windows, or the mean) only if the owner names that change. | Percentile level: TO BE FIXED BY OWNER |
| Percentile computation method | Must be named, because defaults differ: `numpy.percentile` defaults to `method='linear'`, `statistics.quantiles` to `method='exclusive'` (checked in this project's environment on 2026-11-23). | TO BE FIXED BY OWNER |
| `F_min` | Reference only, not a threshold: the two exploratory Phase 2 sessions of 2026-11-23 had mean display-loop rates of 29.82 and 29.93 frames/s, with logging and without a detector; the camera's own delivery rate was not measured. | TO BE FIXED BY OWNER |
| Result-age statistic | A displayed frame's result age is its `t_read_end_s` minus the `t_frame_read_end_s` of the detection result shown on it, reconstructed from the `frame` records and the `shown_from_frame_index` of the `detection` records; its `q`-th percentile over the displayed frames is compared with `RA_max`. | `q`: TO BE FIXED BY OWNER |
| `RA_max` | Result-age bound in seconds. | TO BE FIXED BY OWNER |
| Warm-up exclusion | Which frames are excluded at the start of a run, including the frames shown before the first result exists | TO BE FIXED BY OWNER |
| Runs and duration | Number of runs, duration of each, detector-off comparison blocks if any | TO BE FIXED BY OWNER |
| Conditions held constant | Power state (on mains or battery), resolution, lighting (`--lighting`), logging on, other applications closed | TO BE FIXED BY OWNER |
| Pass rule | H-T3 passes only if both the rate criterion and the result-age criterion pass (fixed by O4 (a)). | Fixed |

## 6. Detector configuration

The values in the middle column are the current engineering defaults in `src/detection/registry.py`
and the approved design, used for exploratory runs only. They are not frozen values.

| Item | Current engineering default (exploratory) | Frozen value |
| --- | --- | --- |
| Model, file, size, SHA-256, licence | YOLOX-S, `object_detection_yolox_2022nov.onnx`, the only model whose download the owner approved (O2, section 2) and the only one downloaded; the app verifies location, git-ignore rule, size and SHA-256 at every start and parses the verified bytes | TO BE FIXED BY OWNER (another model needs a new download approval) |
| Runtime | OpenCV DNN (opencv-python 5.1.0.95), CPU; thread count left at the OpenCV default (`cv2.getNumThreads()` returned 10 in the agent's shell) | TO BE FIXED BY OWNER |
| Detector input | Full frame, letterboxed to 640x640 (pre-processing `yolox_zoo_bgr2rgb_letterbox114_topleft_v1`); a centre crop would be exploratory only | TO BE FIXED BY OWNER |
| Post-processing | `yolox_zoo_single_label_then_exclude_v1`: one class per anchor as in the zoo, then excluded classes dropped | TO BE FIXED BY OWNER |
| `score_threshold` | 0.5 (the zoo demo's default) | TO BE FIXED BY OWNER |
| `nms_iou_threshold` | 0.5 (the zoo demo's default) | TO BE FIXED BY OWNER |
| `candidate_floor` | 0.25 (no source) | TO BE FIXED BY OWNER |
| `pre_nms_top_k` | 1000 (no source) | TO BE FIXED BY OWNER |
| `max_detections` | 100 (no source) | TO BE FIXED BY OWNER |
| `max_result_age_s` (a result older than this is shown and logged as `stale_result`) | 1.0 s (no source, provisional); to be set from the result-age series of the exploratory runs and the owner's first device run, as a registry change before any confirmatory run | TO BE FIXED BY OWNER |
| Target rule | `center_px_hit_then_smallest_area_then_confidence`: among detections with score at least `score_threshold` whose half-open box contains the reticle centre pixel, the one with the smallest box area (ties: higher score, then class id, then box) | TO BE FIXED BY OWNER |
| `person` handling | Dropped after the single-label choice; never eligible, shown, logged or counted; no other class excluded | TO BE FIXED BY OWNER |
| Scheduling | `background_submit_when_idle`: one worker thread; a new frame is submitted only when no inference is in flight and no result waits for pickup | TO BE FIXED BY OWNER |

## 7. Camera and setup

| Item | Options | Value |
| --- | --- | --- |
| Camera (D23) | Built-in camera with held-up objects (recommended by the approved design), Center Stage switched off (how to check this is not verified); a world-facing setup only as an exploratory feasibility check | TO BE FIXED BY OWNER |
| Mirroring (D24) | Keep the unmirrored display (recommended by the approved design), or mirror with boxes mapped accordingly (not implemented) | TO BE FIXED BY OWNER |
| Resolution and lighting | Delivered resolution as reported at start; `--lighting` value | TO BE FIXED BY OWNER |

## 8. Confirmatory plumbing (D25; not implemented)

| Item | Current state | Value |
| --- | --- | --- |
| `analysis_role` and protocol id/version in session files | Not settable: every file records `analysis_role` `exploratory` with `protocol_id` and `protocol_version` null | TO BE FIXED BY OWNER (needs a code change approved by the owner) |
| Summary completeness-only mode (no label or status counts until `n` is complete) | Not implemented | TO BE FIXED BY OWNER |
| Who runs the frozen analysis script | The owner in Terminal.app, or a new agent permission | TO BE FIXED BY OWNER |

## 9. Pilot disclosure (decision O5 (a))

Data from the exploratory runs may inform numeric thresholds only. Before the freeze, every numeric
value is listed here with whether exploratory data informed it.

| Value | Informed by exploratory data? | Which data (dates, sessions) | How |
| --- | --- | --- | --- |
| `F_min`, rate percentile level and method | TO BE FIXED BY OWNER | | |
| `q`, `RA_max` | TO BE FIXED BY OWNER | | |
| `max_result_age_s` | TO BE FIXED BY OWNER | | |
| Detector thresholds | TO BE FIXED BY OWNER | | |
| `A_min`, `n` | TO BE FIXED BY OWNER | | |
| `refractory_ms` | TO BE FIXED BY OWNER | | |

Disclosure, to be reported with any result: the owner, as developer and only participant, sees the
object label during the exploratory runs and the owner's device checks and learns which distances,
grips and orientations work; this cannot be removed. Categories and instances are chosen on the
criteria of section 4 and on availability, but after the owner has seen the exploratory label
counts.

## 10. Version history

| Version | Date | Change |
| --- | --- | --- |
| 0.1 | 2026-11-23 | First draft after the owner's approval of the Phase 3 design (stop point S1). Every threshold and trial-design item is TO BE FIXED BY OWNER. No data collected. |
