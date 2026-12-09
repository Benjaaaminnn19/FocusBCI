"""Tests for the session validator and the descriptive summary. All session files here are synthetic."""

import copy
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from src.session import schema, summary
from src.session.detection_schema import class_list_sha256


def _start():
    return {
        "seq": 0, "type": "session_start", "t_s": 0.0, "schema": "focusbci.session.v1",
        "session_id": "0" * 32, "wall_clock_utc": "2026-11-23T04:00:00Z", "app": "src.target_selection",
        "phase": 2, "session_kind": "developer_self_test", "analysis_role": "exploratory",
        "protocol": {"research_plan_version": "0.1.1", "protocol_id": None, "protocol_version": None},
        "clock": {}, "definitions": {}, "config": {"refractory_s": 0.5, "lighting": "typical"},
        "software": {"git_commit": "a" * 40, "git_dirty_tracked": False, "git_untracked_present": True},
        "platform": {}, "camera": {"delivered_resolution": [64, 48]}, "reticle": {}, "focus_keys": [70, 102],
        "privacy": {},
    }


def _frame(seq, index, t):
    return {"seq": seq, "type": "frame", "t_s": t, "frame_index": index, "t_read_start_s": t - 0.03,
            "t_read_end_s": t - 0.02, "t_gui_start_s": t - 0.01, "t_poll_s": t - 0.005, "highlighted": False,
            "failed_read_attempts_total": 0}


def _key(seq, t, accepted, selection_index=None):
    payload = {"selection_index": selection_index, "frame_size_px": [64, 48], "reticle_center_px": [32, 24],
               "reticle_center_norm": [0.5, 0.5], "roi_box_px": [27, 19, 37, 29]}
    if not accepted:
        payload = {name: None for name in payload}
    return {"seq": seq, "type": "focus_key", "t_s": t, "key_code": 102, "t_key_s": t - 0.001,
            "t_prev_poll_s": t - 0.03, "poll_rank": 0, "frame_index": 2,
            "gap_since_prev_focus_key_s": None if accepted else 0.1, "accepted": accepted,
            "reject_reason": None if accepted else "refractory", **payload}


def valid_records():
    return [
        _start(),
        _frame(1, 1, 0.05),
        _key(2, 0.08, True, 1),
        {"seq": 3, "type": "selection_commit", "t_s": 0.0801, "selection_index": 1, "t_commit_s": 0.08,
         "system_latency_s": 0.00002},
        _frame(4, 2, 0.09),
        _key(5, 0.12, False),
        _frame(6, 3, 0.13),
        {"seq": 7, "type": "session_end", "t_s": 0.2, "reason": "quit_key", "error_class": None, "exit_code": 0,
         "frames": 3, "focus_key_events": 2, "accepted_selections": 1, "rejected_focus_key_events": 1,
         "other_key_events": 0, "failed_read_attempts_total": 0, "t_first_poll_s": 0.045, "t_last_poll_s": 0.125,
         "wall_clock_utc_end": "2026-11-23T04:00:00Z"},
    ]


class SummaryTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)

    def write(self, records, tail=b""):
        path = self.dir / "session_synthetic.jsonl"
        lines = [json.dumps(r, separators=(",", ":")).encode() + b"\n" if isinstance(r, dict) else r for r in records]
        path.write_bytes(b"".join(lines) + tail)
        return path

    def report(self, records, tail=b""):
        return summary.read_session(self.write(records, tail))

    def assert_issue(self, report, prefix, text):
        self.assertTrue(any(i.startswith(prefix) and text in i for i in report.issues), report.issues)

    def test_valid_file_is_complete(self):
        report = self.report(valid_records())
        self.assertEqual(report.status, "complete")
        self.assertEqual(report.issues, [])

    def test_truncated_tail_is_a_warning_and_missing_end_is_incomplete(self):
        records = valid_records()[:-1]
        report = self.report(records, tail=b'{"seq":7,"type":"sess')
        self.assertEqual(report.status, "incomplete")
        self.assertTrue(report.truncated_tail)
        self.assert_issue(report, "warning:", "truncated_tail")
        self.assert_issue(report, "warning:", "no session_end")

    def test_garbage_and_non_finite_numbers_are_errors(self):
        for bad in (b"not json\n", b"[1, 2]\n", b'{"seq": NaN}\n'):
            with self.subTest(bad=bad):
                records = valid_records()
                records.insert(2, bad)
                self.assertEqual(self.report(records).status, "invalid")

    def test_first_record_and_schema_are_checked(self):
        records = valid_records()
        records[0]["schema"] = "focusbci.session.v2"
        self.assertEqual(self.report(records).status, "invalid")
        self.assertEqual(self.report(valid_records()[1:]).status, "invalid")
        self.assertEqual(self.report([]).status, "invalid")

    def test_seq_and_time_order(self):
        records = valid_records()
        records[4]["seq"] = 2
        self.assert_issue(self.report(records), "error:", "does not increase")
        records = valid_records()
        for r in records[4:]:
            r["seq"] += 1
        self.assert_issue(self.report(records), "warning:", "seq gap")
        records = valid_records()
        records[4]["t_s"] = 0.01
        self.assert_issue(self.report(records), "error:", "t_s decreases")

    def test_missing_fields_wrong_types_and_unknown_types(self):
        records = valid_records()
        del records[1]["t_poll_s"]
        self.assert_issue(self.report(records), "error:", "lacks field 't_poll_s'")
        records = valid_records()
        records[1]["highlighted"] = 1
        self.assert_issue(self.report(records), "error:", "highlighted has type int")
        records = valid_records()
        records.insert(2, {"seq": 2, "type": "future_record", "t_s": 0.05})
        for r in records[3:]:
            r["seq"] += 1
        report = self.report(records)
        self.assert_issue(report, "warning:", "unknown record type")
        self.assertEqual(report.status, "complete")

    def test_event_times_must_lie_between_zero_and_write_time(self):
        records = valid_records()
        records[1]["t_read_start_s"] = 1e6  # a forgotten t0 subtraction
        self.assert_issue(self.report(records), "error:", "outside [0, t_s]")

    def test_selection_payload_and_commit_pairing(self):
        records = valid_records()
        records[2]["roi_box_px"] = None
        self.assert_issue(self.report(records), "error:", "without full selection payload")
        records = valid_records()
        records[5]["reject_reason"] = "other"
        self.assert_issue(self.report(records), "error:", "unknown reason")
        records = valid_records()
        del records[3]
        for r in records[3:]:
            r["seq"] -= 1
        self.assert_issue(self.report(records), "warning:", "not followed by its selection_commit")

    def test_frame_index_jumps_and_count_mismatch(self):
        records = valid_records()
        records[6]["frame_index"] = 7
        self.assert_issue(self.report(records), "warning:", "frame_index jumps")
        records = valid_records()
        records[-1]["accepted_selections"] = 5
        self.assert_issue(self.report(records), "warning:", "session_end.accepted_selections=5")

    def test_wall_clock_mismatch_is_flagged(self):
        records = valid_records()
        records[-1]["wall_clock_utc_end"] = "2026-11-23T04:10:00Z"
        self.assert_issue(self.report(records), "warning:", "sleep or clock change")

    def test_describe_is_descriptive_only_and_shows_no_folders(self):
        path = self.write(valid_records())
        text = summary.describe(summary.read_session(path), str(path))
        self.assertTrue(text.startswith("DESCRIPTIVE ONLY"))
        self.assertIn("File: session_synthetic.jsonl", text)
        self.assertNotIn(str(self.dir), text)
        self.assertNotIn("p95", text)
        self.assertNotIn("2026-11-23T04", text)  # no wall-clock fields (only the file name may encode the start)
        self.assertIn("system latency (t_commit_s - t_key_s): n=1", text)
        self.assertIn("F events raw 2, accepted 1, rejected 1", text)
        self.assertIn("untracked files: yes", text)

    def test_seq_must_start_at_zero(self):
        records = valid_records()
        for r in records:
            r["seq"] += 1
        self.assert_issue(self.report(records), "error:", "seq starts at 1")

    def test_rejected_event_needs_a_reason(self):
        records = valid_records()
        records[5]["reject_reason"] = None
        self.assert_issue(self.report(records), "error:", "unknown reason")

    def test_unpaired_accepted_event_at_the_end_of_an_incomplete_file_is_silent(self):
        report = self.report(valid_records()[:3])  # session_start, frame, accepted focus_key
        self.assertEqual(report.status, "incomplete")
        self.assertFalse(any("selection_commit" in issue for issue in report.issues))

    def test_non_text_type_huge_numbers_and_bad_lists_are_errors(self):
        cases = {
            "list type": lambda r: r[1].__setitem__("type", ["frame"]),
            "dict type": lambda r: r[1].__setitem__("type", {"a": 1}),
            "short box": lambda r: r[2].__setitem__("roi_box_px", [1, 2, 3]),
            "text in box": lambda r: r[2].__setitem__("roi_box_px", [1, 2, 3, "x"]),
            "float size": lambda r: r[2].__setitem__("frame_size_px", [64.0, 48]),
        }
        for name, mutate in cases.items():
            with self.subTest(case=name):
                records = valid_records()
                mutate(records)
                self.assertEqual(self.report(records).status, "invalid")
        for raw in (b'{"seq":1,"type":"frame","t_s":1e400}\n', b'{"seq":1,"type":"frame","t_s":' + b"9" * 400 + b"}\n"):
            with self.subTest(raw=raw[:40]):
                records = valid_records()
                records[1] = raw
                self.assertEqual(self.report(records).status, "invalid")

    def test_unknown_fields_are_warned_without_echoing_their_names(self):
        records = valid_records()
        records[1]["participant_name_jane"] = "Jane"
        report = self.report(records)
        self.assertEqual(report.status, "complete")
        self.assert_issue(report, "warning:", "1 unknown field(s) ignored")
        self.assertNotIn("jane", " ".join(report.issues).lower())

    def test_describe_exact_values(self):
        path = self.write(valid_records())
        text = summary.describe(summary.read_session(path), path.name)
        self.assertIn("Exposure (last poll - first poll): 0.08 s", text)
        self.assertIn("First F event after the first poll: 0.034 s", text)
        self.assertIn("loop interval (consecutive t_read_end_s): n=2  min=0.04  median=0.04  max=0.04", text)
        self.assertIn("poll window of rank-0 F events (t_key_s - t_prev_poll_s): n=2  min=0.029  median=0.029  max=0.029", text)
        self.assertIn("gap of rejected F events to the previous F event: n=1  min=0.1  median=0.1  max=0.1", text)
        self.assertIn("End: reason quit_key, exit code 0", text)
        self.assertIn("lighting typical", text)

    def test_empty_series_are_marked_not_available(self):
        records = [r for r in valid_records() if r["type"] != "selection_commit" and not (r["type"] == "focus_key" and r["accepted"])]
        for seq, r in enumerate(records):
            r["seq"] = seq
        records[-1].update(focus_key_events=1, accepted_selections=0)
        text = summary.describe(summary.read_session(self.write(records)), "x.jsonl")
        self.assertIn("system latency (t_commit_s - t_key_s): n=0: not available", text)

    def test_files_it_cannot_interpret_print_issues_only(self):
        records = valid_records()
        records[0]["schema"] = "focusbci.session.v2"
        records[0]["session_kind"] = "participant Jane Doe"
        del records[1]["t_read_end_s"]  # a v2 rename must not crash the summary
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(summary.main([str(self.write(records))]), 5)
        self.assertIn("unsupported schema version", out.getvalue())
        self.assertIn("No statistics", out.getvalue())
        self.assertNotIn("Jane", out.getvalue())

    def test_invalid_records_do_not_crash_the_summary(self):
        records = valid_records()
        records[1]["t_read_end_s"] = "late"
        records[0]["software"] = ["not", "a", "dict"]
        records[0]["lighting_note"] = "Jane's flat"
        records[0]["config"]["lighting"] = "Jane's flat"
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(summary.main([str(self.write(records))]), 5)
        self.assertIn("frame.t_read_end_s has type str", out.getvalue())
        self.assertIn("lighting unexpected value", out.getvalue())
        self.assertNotIn("Jane", out.getvalue())

    def test_cli_exit_codes(self):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            self.assertEqual(summary.main([str(self.write(valid_records()))]), 0)
            bad = copy.deepcopy(valid_records())
            bad[0]["schema"] = "nope"
            self.assertEqual(summary.main([str(self.write(bad))]), 5)
            self.assertEqual(summary.main([str(self.dir / "missing.jsonl")]), 5)
            with self.assertRaises(SystemExit) as caught:
                summary.main([])
        self.assertEqual(caught.exception.code, 2)
        self.assertNotIn(str(self.dir), err.getvalue())



# -- Phase 3 additions (synthetic detector-on files) -----------------------------------------------
def _detector_block():
    return {
        "model_name": "yolox_s_opencv_zoo_2022nov", "model_file": "object_detection_yolox_2022nov.onnx",
        "model_sha256": "c" * 64, "model_size_bytes": 10, "model_source_url": "https://example.invalid/model",
        "model_license": "Apache-2.0", "runtime": "opencv_dnn", "engine": "ENGINE_AUTO", "backend": "DNN_BACKEND_DEFAULT",
        "target": "DNN_TARGET_CPU", "num_threads": 10, "input_size_px": [640, 640],
        "preprocessing": "yolox_zoo_bgr2rgb_letterbox114_topleft_v1", "postprocessing": "yolox_zoo_single_label_then_exclude_v1",
        "score_threshold": 0.5, "candidate_floor": 0.25, "pre_nms_top_k": 1000, "nms_iou_threshold": 0.5,
        "max_detections": 100, "class_count": 80, "class_list_sha256": class_list_sha256(), "excluded_classes": ["person"],
        "target_rule": "center_px_hit_then_smallest_area_then_confidence", "max_result_age_s": 1.0,
        "scheduling": "background_submit_when_idle", "warmup_duration_s": 0.1,
        "definitions": dict(schema.DETECTOR_DEFINITIONS), "privacy": dict(schema.DETECTOR_PRIVACY),
    }


def _detection(seq, t, index, frame_index):
    return {"seq": seq, "type": "detection", "t_s": t, "inference_index": index, "frame_index": frame_index,
            "shown_from_frame_index": frame_index + 1, "t_frame_read_end_s": t - 0.05, "t_infer_start_s": t - 0.045,
            "t_infer_end_s": t - 0.001, "n_detections": 2}


CUP = {"class_id": 41, "label": "cup", "score": 0.9, "box_px": [20, 10, 44, 40]}


def _targets(status="target", target=CUP, candidates=None, *, result=True):
    if candidates is None:
        candidates = [] if target is None else [{**target, "intersection_px": 100, "hits_center": True}]
    return {"target_status": status, "target": target, "inference_index": 1 if result else None,
            "result_frame_index": 1 if result else None, "result_age_at_frame_s": 0.04 if result else None,
            "result_age_at_key_s": 0.05 if result else None, "candidates": candidates}


def detector_records():
    records = valid_records()
    records[0].update(phase=3, detector=_detector_block())
    records.insert(2, _detection(2, 0.07, 1, 1))
    for seq, record in enumerate(records):
        record["seq"] = seq
    records[4].update(_targets())  # the selection_commit of the accepted F on frame 2
    records[-1]["detection_results"] = 1
    return records


class SchemaAdditionTests(unittest.TestCase):
    def test_optional_fields_never_shadow_required_ones(self):
        for rtype, optional in schema.OPTIONAL_FIELDS.items():
            with self.subTest(record=rtype):
                self.assertIn(rtype, schema.REQUIRED_FIELDS)
                self.assertFalse(set(optional) & set(schema.REQUIRED_FIELDS[rtype]))
                self.assertFalse(set(optional) & schema.RESERVED_KEYS)

    def test_new_enum_value_and_compatibility_rule(self):
        self.assertEqual(schema.END_REASONS[-1], "detector_error")
        docstring = " ".join(schema.__doc__.split())
        self.assertIn("and so does adding a value to an enumerated field (END_REASONS, phase)", docstring)
        self.assertEqual(schema.NO_RESULT_STATUS, "no_result_yet")


class DetectorSummaryTests(unittest.TestCase):
    setUp, write, report, assert_issue = SummaryTests.setUp, SummaryTests.write, SummaryTests.report, SummaryTests.assert_issue

    def describe(self, records):
        return summary.describe(summary.read_session(self.write(records)), "x.jsonl")

    def test_synthetic_phase3_file_is_complete_without_issues(self):
        report = self.report(detector_records())
        self.assertEqual(report.status, "complete")
        self.assertEqual(report.issues, [])

    def test_old_v1_file_has_no_detector_lines(self):
        text = self.describe(valid_records())
        self.assertNotIn("Detector", text)
        self.assertIn("Not a test of H-T1, H-T2, H-T3 or H-T4", text)

    def test_detector_lines(self):
        text = self.describe(detector_records())
        self.assertIn("model yolox_s_opencv_zoo_2022nov  SHA-256 cccccccccccc  "
                      "rule center_px_hit_then_smallest_area_then_confidence", text)
        self.assertIn("max result age 1 s, excluded classes as registered yes", text)
        self.assertNotIn("label shown", text)
        self.assertIn("Detection results: 1 records (session_end.detection_results 1)", text)
        self.assertIn("inference duration (t_infer_end_s - t_infer_start_s): n=1  min=0.044", text)
        self.assertIn("result age at frame, accepted selections: n=1  min=0.04", text)
        self.assertIn("result age at key, accepted selections: n=1  min=0.05", text)
        self.assertIn("frame lag at selection (key frame_index - result_frame_index): n=1  min=1  median=1  max=1", text)
        self.assertIn("Target status at accepted selections: target=1, none_at_center=0, no_result_yet=0, stale_result=0", text)
        self.assertIn("Target labels at accepted selections: cup=1", text)
        self.assertNotIn("p95", text)
        self.assertNotIn("percentile", text.lower())

    def test_nested_type_errors_are_reported(self):
        cases = {
            "detector field missing": lambda r: r[0]["detector"].pop("model_sha256"),
            "detector field type": lambda r: r[0]["detector"].__setitem__("num_threads", "10"),
            "short input size": lambda r: r[0]["detector"].__setitem__("input_size_px", [640]),
            "bad hash": lambda r: r[0]["detector"].__setitem__("model_sha256", "C" * 64),
            "target not an object": lambda r: r[4].__setitem__("target", ["cup"]),
            "target box": lambda r: r[4]["target"].__setitem__("box_px", [1, 2, 3]),
            "candidate type": lambda r: r[4]["candidates"].__setitem__(0, "cup"),
            "candidate field": lambda r: r[4]["candidates"][0].pop("hits_center"),
            "status": lambda r: r[4].__setitem__("target_status", "maybe"),
            "status vs target": lambda r: r[4].__setitem__("target_status", "none_at_center"),
            "partial fields": lambda r: r[4].pop("candidates"),
            "age outside [0, t_s]": lambda r: r[4].__setitem__("result_age_at_key_s", 99.0),
            "detection type": lambda r: r[2].__setitem__("n_detections", 2.0),
        }
        for name, mutate in cases.items():
            with self.subTest(case=name):
                records = copy.deepcopy(detector_records())
                mutate(records)
                self.assertEqual(self.report(records).status, "invalid", name)

    def test_status_consistency(self):
        records = detector_records()
        records[4].update(_targets("no_result_yet", None, [CUP | {"intersection_px": 1, "hits_center": False}], result=False))
        self.assert_issue(self.report(records), "error:", "no_result_yet selection with result fields or candidates")
        records = detector_records()
        records[4].update(_targets("none_at_center", None, result=False))
        self.assert_issue(self.report(records), "error:", "lacks its result fields")
        records = detector_records()
        records[4].update(_targets("no_result_yet", None, result=False))
        self.assertEqual(self.report(records).issues, [])

    def test_privacy_block_values_are_fixed(self):
        for name, value in (("frames_stored", True), ("detections_stored", "all"), ("crops_stored", None)):
            with self.subTest(field=name):
                records = detector_records()
                records[0]["detector"]["privacy"][name] = value
                self.assert_issue(self.report(records), "error:", "privacy differs")

    def test_person_is_never_printed(self):
        person = {"class_id": 0, "label": "person", "score": 0.99, "box_px": [0, 0, 64, 48]}
        for keep_excluded in (True, False):
            with self.subTest(excluded_classes_field=keep_excluded):
                records = detector_records()
                records[4].update(_targets(target=person))
                records[4]["candidates"].append({**CUP, "intersection_px": 100, "hits_center": True})
                if not keep_excluded:
                    del records[0]["detector"]["excluded_classes"]
                out = io.StringIO()
                with redirect_stdout(out):
                    summary.main([str(self.write(records))])
                text = out.getvalue()
                self.assertNotIn("person", text.lower())
                self.assertIn("selection_commit.target.label is an unexpected value", text)
                self.assertIn("Target labels at accepted selections: unexpected value=1", text)

    def test_a_label_that_contradicts_its_class_id_is_not_printed(self):
        records = detector_records()
        records[4].update(_targets(target={**CUP, "class_id": 0}))
        text = self.describe(records)
        self.assertIn("Target labels at accepted selections: unexpected value=1", text)
        self.assertNotIn("cup=", text)

    def test_unknown_labels_are_unexpected_values(self):
        records = detector_records()
        unicorn = {"class_id": 41, "label": "unicorn Jane", "score": 0.9, "box_px": [20, 10, 44, 40]}
        records[4].update(_targets(target=unicorn))
        records[0]["detector"]["model_name"] = "Jane's model"
        records[0]["detector"]["target_rule"] = "Jane's rule"
        text = self.describe(records)
        self.assertNotIn("Jane", text)
        self.assertNotIn("unicorn", text)
        self.assertIn("model unexpected value", text)
        self.assertIn("rule unexpected value", text)
        self.assertIn("label is an unexpected value", text)

    def test_candidate_labels_are_never_printed(self):
        records = detector_records()
        bottle = {"class_id": 39, "label": "bottle", "score": 0.3, "box_px": [30, 25, 40, 35]}
        records[4]["candidates"].append({**bottle, "intersection_px": 28, "hits_center": False})
        text = self.describe(records)
        self.assertEqual(self.report(records).issues, [])
        self.assertNotIn("bottle", text)

    def test_inference_index_gaps_repeats_and_count_mismatch_warn(self):
        records = detector_records()
        records.insert(3, _detection(3, 0.075, 3, 2))
        for seq, record in enumerate(records):
            record["seq"] = seq
        records[-1]["detection_results"] = 2
        self.assert_issue(self.report(records), "warning:", "inference_index 3 (gap or repeat; expected 2)")
        records[3]["inference_index"] = 1
        self.assert_issue(self.report(records), "warning:", "inference_index 1 (gap or repeat; expected 2)")
        records = detector_records()
        records[-1]["detection_results"] = 5
        self.assert_issue(self.report(records), "warning:", "session_end.detection_results=5 but 1 records are present")
        records = detector_records()
        del records[-1]["detection_results"]
        self.assert_issue(self.report(records), "warning:", "session_end lacks detection_results")

    def test_phase_and_detector_block_must_agree(self):
        records = detector_records()
        records[0]["phase"] = 2
        self.assert_issue(self.report(records), "warning:", "phase and the presence of a detector block disagree")
        records = valid_records()
        records[3].update(_targets())
        self.assert_issue(self.report(records), "warning:", "detector target fields but no detector block")

    def test_detector_error_is_a_known_end_reason(self):
        records = detector_records()
        records[-1].update(reason="detector_error", error_class="InferenceError", exit_code=6)
        report = self.report(records)
        self.assertEqual(report.issues, [])
        self.assertIn("End: reason detector_error, exit code 6", self.describe(records))

    def test_detector_on_commit_without_target_fields_warns(self):
        records = detector_records()
        for name in schema.SELECTION_TARGET_FIELDS:
            del records[4][name]
        self.assert_issue(self.report(records), "warning:", "lacks the detector target fields")


if __name__ == "__main__":
    unittest.main()
