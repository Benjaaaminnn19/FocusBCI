"""Validate a session file and print a descriptive summary.

Run from the repository root:

    .venv/bin/python -m src.session.summary data/sessions/<file>.jsonl

The output is DESCRIPTIVE ONLY: counts plus n / min / median / max of timing series from one
session. It is not a test of any hypothesis, applies no thresholds and prints no percentiles. It
shows the file's base name only (no folders; the name itself encodes the session start time) and
no wall-clock fields. Text values from the file are echoed only when they are known values. With
the Phase 3 detector on, object labels are printed only if they are COCO class names that are not
excluded (so ``person`` is never printed, even from a malformed file); candidate labels never.
Exit codes: 0 parsed (complete or incomplete), 2 invalid arguments, 5 invalid or unreadable file.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.session.detection_schema import (
    COCO80_CLASS_NAMES,
    DETECTOR_MODEL_NAMES,
    EXCLUDED_CLASSES,
    TARGET_RULES,
    TARGET_STATUSES,
)
from src.session.schema import (
    ANALYSIS_ROLE,
    CANDIDATE_FIELDS,
    DETECTION_TARGET_FIELDS,
    DETECTOR_FIELDS,
    DETECTOR_PRIVACY,
    END_REASONS,
    LIGHTING_LEVELS,
    LIST_ELEMENTS,
    NO_RESULT_STATUS,
    OPTIONAL_FIELDS,
    REJECT_REASONS,
    REQUIRED_FIELDS,
    RESERVED_KEYS,
    SCHEMA_ID,
    SCHEMA_MAJOR,
    SCHEMA_PREFIX,
    SELECTION_PAYLOAD,
    SELECTION_TARGET_FIELDS,
    SESSION_KIND,
)

EXIT_PARSED = 0
EXIT_INVALID = 5
CLOCK_MISMATCH_TOLERANCE_S = 2.0
MAX_ABS_INT = 2**53
_VERSION_TEXT = re.compile(r"^[0-9A-Za-z.+_-]{1,32}$")
_HEX_TEXT = re.compile(r"^[0-9a-f]{40}$")
_SHA256_TEXT = re.compile(r"^[0-9a-f]{64}$")
_RESULT_FIELDS = ("inference_index", "result_frame_index", "result_age_at_frame_s", "result_age_at_key_s")
_KNOWN_RULES = ("min_gap_since_previous_focus_key_event",)


@dataclass
class SessionReport:
    status: str = "invalid"  # "complete", "incomplete" or "invalid"
    records: list[dict] = field(default_factory=list)  # every parsed JSON object
    valid: list[dict] = field(default_factory=list)  # records of known types that passed the checks
    issues: list[str] = field(default_factory=list)
    truncated_tail: bool = False
    header_ok: bool = False  # the first record is a session_start with a supported schema

    def errors(self) -> list[str]:
        return [issue for issue in self.issues if issue.startswith("error:")]


def _reject_constant(name: str) -> float:
    raise ValueError("non-finite number")


def _finite_float(text: str) -> float:
    value = float(text)
    if not math.isfinite(value):
        raise ValueError("non-finite number")
    return value


def _bounded_int(text: str) -> int:
    value = int(text)
    if abs(value) > MAX_ABS_INT:
        raise ValueError("integer out of range")
    return value


def _parse(data: bytes, report: SessionReport) -> None:
    chunks = data.split(b"\n")
    tail = chunks.pop()  # bytes after the last newline (empty if the file ends with one)
    if tail:
        report.truncated_tail = True
        report.issues.append("warning: truncated_tail: the last line has no newline and was not parsed")
    for number, chunk in enumerate(chunks, 1):
        try:
            record = json.loads(
                chunk.decode("ascii"),
                parse_constant=_reject_constant,
                parse_float=_finite_float,
                parse_int=_bounded_int,
            )
        except (UnicodeDecodeError, ValueError):
            report.issues.append(f"error: line {number}: not a valid ASCII JSON value with finite numbers")
            continue
        if not isinstance(record, dict):
            report.issues.append(f"error: line {number}: not a JSON object")
            continue
        record["_line"] = number
        report.records.append(record)


def _list_ok(value: list, allowed: tuple[type, ...], length: int | None) -> bool:
    return (length is None or len(value) == length) and all(type(item) in allowed for item in value)


def _check_record(record: dict, issues: list[str]) -> bool:
    """Type checks for one record. Returns True if the record can be used for the summary."""
    line, rtype = record["_line"], record.get("type")
    if not isinstance(rtype, str):
        issues.append(f"error: line {line}: missing or non-text record type")
        return False
    spec = REQUIRED_FIELDS.get(rtype)
    if spec is None:
        issues.append(f"warning: line {line}: unknown record type ignored")
        return False
    ok = True
    optional = OPTIONAL_FIELDS.get(rtype, {})
    checks = {"seq": (int,), "t_s": (int, float), **spec, **{name: kinds for name, kinds in optional.items() if name in record}}
    for name, allowed in checks.items():
        if name not in record:
            issues.append(f"error: line {line}: {rtype} lacks field {name!r}")
            ok = False
        elif type(record[name]) not in allowed:
            issues.append(f"error: line {line}: {rtype}.{name} has type {type(record[name]).__name__}")
            ok = False
        elif isinstance(record[name], list) and name in LIST_ELEMENTS and not _list_ok(record[name], *LIST_ELEMENTS[name]):
            issues.append(f"error: line {line}: {rtype}.{name} has the wrong length or element types")
            ok = False
    unknown = set(record) - set(spec) - set(optional) - RESERVED_KEYS - {"_line"}
    if unknown:
        issues.append(f"warning: line {line}: {len(unknown)} unknown field(s) ignored")
    if ok:
        for name, value in record.items():
            if name.endswith("_s") and name != "t_s" and type(value) in (int, float) and not 0 <= value <= record["t_s"]:
                issues.append(f"error: line {line}: {rtype}.{name} is outside [0, t_s]")
                ok = False
    return ok


def _wall(text: object) -> datetime | None:
    try:
        return datetime.strptime(str(text), "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return None


def _check_object(value: object, spec: dict, where: str, issues: list[str]) -> bool:
    """Exact-type check of a nested object (missing or mistyped fields are errors; unknown ones warnings)."""
    if not isinstance(value, dict):
        issues.append(f"error: {where} is not an object")
        return False
    ok = True
    for name, allowed in spec.items():
        if name not in value:
            issues.append(f"error: {where} lacks field {name!r}")
            ok = False
        elif type(value[name]) not in allowed:
            issues.append(f"error: {where}.{name} has type {type(value[name]).__name__}")
            ok = False
        elif isinstance(value[name], list) and name in LIST_ELEMENTS and not _list_ok(value[name], *LIST_ELEMENTS[name]):
            issues.append(f"error: {where}.{name} has the wrong length or element types")
            ok = False
    unknown = set(value) - set(spec)
    if unknown:
        issues.append(f"warning: {where} has {len(unknown)} unknown field(s) ignored")
    return ok


def excluded_labels(start: dict) -> frozenset[str]:
    """The shared excluded classes plus any the file lists; used by the label guard."""
    detector = _dict(start.get("detector"))
    listed = detector.get("excluded_classes")
    extra = {name for name in listed if isinstance(name, str)} if isinstance(listed, list) else set()
    return frozenset(EXCLUDED_CLASSES) | extra


def label_ok(detection: object, excluded: frozenset[str]) -> bool:
    """Label guard: a COCO class name, consistent with its class id, and not excluded."""
    if not isinstance(detection, dict):
        return False
    label, class_id = detection.get("label"), detection.get("class_id")
    return (
        isinstance(label, str)
        and label in COCO80_CLASS_NAMES
        and label not in excluded
        and type(class_id) is int
        and 0 <= class_id < len(COCO80_CLASS_NAMES)
        and COCO80_CLASS_NAMES[class_id] == label
    )


def _check_detection(first: dict, valid: list[dict], end: dict | None, issues: list[str]) -> None:
    """Nested and cross-record checks of the Phase 3 additions (silent for files without them)."""
    detector = first.get("detector")
    on = isinstance(detector, dict)
    if on:
        where = "session_start.detector"
        if _check_object(detector, DETECTOR_FIELDS, where, issues):
            if not _SHA256_TEXT.match(detector["model_sha256"]) or not _SHA256_TEXT.match(detector["class_list_sha256"]):
                issues.append(f"error: {where} has a malformed SHA-256 value")
            if detector["privacy"] != DETECTOR_PRIVACY:
                issues.append(f"error: {where}.privacy differs from the format's fixed privacy values")
    if on != (first.get("phase") == 3):
        issues.append("warning: session_start.phase and the presence of a detector block disagree")
    excluded = excluded_labels(first)

    detections = [r for r in valid if r["type"] == "detection"]
    if detections and not on:
        issues.append("warning: detection records without a session_start.detector block")
    expected = 1
    for record in detections:
        line = record["_line"]
        if record["inference_index"] != expected:
            issues.append(f"warning: line {line}: inference_index {record['inference_index']} (gap or repeat; expected {expected})")
        expected = record["inference_index"] + 1
        if not record["t_frame_read_end_s"] <= record["t_infer_start_s"] <= record["t_infer_end_s"]:
            issues.append(f"warning: line {line}: detection times are not in order (frame read, inference start, end)")
        if record["frame_index"] > record["shown_from_frame_index"] or record["n_detections"] < 0:
            issues.append(f"warning: line {line}: detection frame indices or count are inconsistent")

    for record in (r for r in valid if r["type"] == "selection_commit"):
        line = record["_line"]
        present = [name in record for name in SELECTION_TARGET_FIELDS]
        if any(present) and not all(present):
            issues.append(f"error: line {line}: selection_commit has only some of the detector target fields")
            continue
        if not any(present):
            if on:
                issues.append(f"warning: line {line}: selection_commit lacks the detector target fields")
            continue
        if not on:
            issues.append(f"warning: line {line}: selection_commit has detector target fields but no detector block")
        status, target = record["target_status"], record["target"]
        if status not in TARGET_STATUSES:
            issues.append(f"error: line {line}: selection_commit.target_status is an unexpected value")
        if (status == TARGET_STATUSES[0]) != (target is not None):
            issues.append(f"error: line {line}: selection_commit.target does not match its target_status")
        result_null = [record[name] is None for name in _RESULT_FIELDS]
        if status == NO_RESULT_STATUS and (not all(result_null) or record["candidates"]):
            issues.append(f"error: line {line}: no_result_yet selection with result fields or candidates")
        if status != NO_RESULT_STATUS and any(result_null):
            issues.append(f"error: line {line}: selection_commit lacks its result fields")
        objects = [] if target is None else [("target", target, DETECTION_TARGET_FIELDS)]
        objects += [(f"candidates[{i}]", c, CANDIDATE_FIELDS) for i, c in enumerate(record["candidates"])]
        for name, value, spec in objects:
            if _check_object(value, spec, f"line {line}: selection_commit.{name}", issues) and not label_ok(value, excluded):
                issues.append(f"error: line {line}: selection_commit.{name}.label is an unexpected value")

    if end is not None:
        if on and "detection_results" not in end:
            issues.append("warning: session_end lacks detection_results")
        elif "detection_results" in end and end["detection_results"] != len(detections):
            issues.append(
                f"warning: session_end.detection_results={end['detection_results']} but {len(detections)} records are present"
            )


def read_session(path: Path) -> SessionReport:
    """Parse and validate a session file (raises OSError if it cannot be read)."""
    report = SessionReport()
    _parse(Path(path).read_bytes(), report)
    records, issues = report.records, report.issues

    if not records:
        issues.append("error: no complete records")
        return report
    first = records[0]
    schema = first.get("schema")
    if first.get("type") != "session_start" or not isinstance(schema, str) or not schema.startswith(SCHEMA_PREFIX):
        issues.append("error: the first record is not a session_start with a focusbci.session schema")
        return report
    if schema[len(SCHEMA_PREFIX):] != str(SCHEMA_MAJOR):
        issues.append("error: unsupported schema version (this reader understands v1 only)")
        return report
    report.header_ok = True

    valid = report.valid = [r for r in records if _check_record(r, issues)]

    previous_seq, previous_t = None, None
    for record in records:
        seq, t_s, line = record.get("seq"), record.get("t_s"), record["_line"]
        if type(seq) is int:
            if previous_seq is None and seq != 0:
                issues.append(f"error: line {line}: seq starts at {seq}, not 0")
            elif previous_seq is not None and seq <= previous_seq:
                issues.append(f"error: line {line}: seq {seq} does not increase")
            elif previous_seq is not None and seq != previous_seq + 1:
                issues.append(f"warning: line {line}: seq gap before {seq}")
            previous_seq = seq
        if type(t_s) in (int, float):
            if previous_t is not None and t_s < previous_t:
                issues.append(f"error: line {line}: t_s decreases")
            previous_t = t_s

    ends = [r for r in valid if r["type"] == "session_end"]
    end = ends[0] if ends else None
    if end is not None and records[-1] is not end:
        issues.append("warning: records follow session_end")

    previous_frame = None
    for index, record in enumerate(valid):
        rtype = record["type"]
        if rtype == "frame":
            if previous_frame is not None and record["frame_index"] != previous_frame + 1:
                issues.append(f"warning: line {record['_line']}: frame_index jumps from {previous_frame}")
            previous_frame = record["frame_index"]
        elif rtype == "focus_key":
            payload_present = [record[name] is not None for name in SELECTION_PAYLOAD]
            if record["accepted"]:
                if not all(payload_present) or record["reject_reason"] is not None:
                    issues.append(f"error: line {record['_line']}: accepted focus_key without full selection payload")
                following = valid[index + 1] if index + 1 < len(valid) else None
                paired = (
                    following is not None
                    and following["type"] == "selection_commit"
                    and following["selection_index"] == record["selection_index"]
                )
                if not paired and not (following is None and end is None):
                    issues.append(f"warning: line {record['_line']}: accepted focus_key not followed by its selection_commit")
            elif any(payload_present) or record["reject_reason"] not in REJECT_REASONS:
                issues.append(f"error: line {record['_line']}: rejected focus_key with selection payload or unknown reason")

    if end is None:
        issues.append("warning: no session_end: crash, kill, power loss or log error")
    else:
        counted = {
            "frames": sum(r["type"] == "frame" for r in valid),
            "focus_key_events": sum(r["type"] == "focus_key" for r in valid),
            "accepted_selections": sum(r["type"] == "focus_key" and r["accepted"] for r in valid),
            "rejected_focus_key_events": sum(r["type"] == "focus_key" and not r["accepted"] for r in valid),
        }
        for name, value in counted.items():
            if end[name] != value:
                issues.append(f"warning: session_end.{name}={end[name]} but {value} records are present")
        start_wall, end_wall = _wall(first.get("wall_clock_utc")), _wall(end["wall_clock_utc_end"])
        if start_wall and end_wall:
            mismatch = (end_wall - start_wall).total_seconds() - end["t_s"]
            if abs(mismatch) > CLOCK_MISMATCH_TOLERANCE_S:
                issues.append(f"warning: wall clock and monotonic clock differ by {mismatch:.0f} s (sleep or clock change?)")
    _check_detection(first, valid, end, issues)

    if report.errors():
        report.status = "invalid"
    else:
        report.status = "complete" if end is not None else "incomplete"
    return report


# -- description -------------------------------------------------------------------
def _series_line(label: str, values: list[float]) -> str:
    if not values:
        return f"  {label}: n=0: not available"
    return (
        f"  {label}: n={len(values)}  min={min(values):.6g}  median={statistics.median(values):.6g}  "
        f"max={max(values):.6g}"
    )


def _known(value: object, allowed: tuple = (), pattern: re.Pattern | None = None) -> str:
    """Echo a text value from the file only if it is a known value; never echo free text."""
    if value is None:
        return "none"
    if isinstance(value, str) and (value in allowed or (pattern is not None and pattern.match(value))):
        return value
    if type(value) in (int, float):
        return f"{value:.6g}"
    return "unexpected value"


def _dict(value: object) -> dict:
    return value if isinstance(value, dict) else {}


def _flag(value: object) -> str:
    return "yes" if value is True else "no" if value is False else "unknown"


def describe(report: SessionReport, file_name: str) -> str:
    """Fixed-format, descriptive-only text from the records that passed validation."""
    lines = [
        "DESCRIPTIVE ONLY: single session, developer self-test, exploratory.",
        "Not a test of H-T1, H-T2, H-T3 or H-T4; no thresholds are defined. Times in seconds.",
        f"File: {Path(file_name).name}",
        f"Status: {report.status}",
    ]
    if report.issues:
        lines.append("Issues:")
        lines += [f"  {issue}" for issue in report.issues]
    else:
        lines.append("Issues: none")
    if not report.header_ok:
        lines.append("No statistics: the file does not start with a supported session_start.")
        return "\n".join(lines)

    start = report.records[0]
    software, config = _dict(start.get("software")), _dict(start.get("config"))
    commit = software.get("git_commit")
    resolution = _dict(start.get("camera")).get("delivered_resolution")
    resolution_ok = isinstance(resolution, list) and len(resolution) == 2 and all(type(v) is int for v in resolution)
    lines += [
        f"Schema: {SCHEMA_ID}  kind: {_known(start.get('session_kind'), (SESSION_KIND,))}  "
        f"role: {_known(start.get('analysis_role'), (ANALYSIS_ROLE,))}",
        f"Research plan version: {_known(_dict(start.get('protocol')).get('research_plan_version'), pattern=_VERSION_TEXT)}  protocol: none",
        f"Git commit: {commit[:12] if isinstance(commit, str) and _HEX_TEXT.match(commit) else 'unknown'}  "
        f"tracked changes: {_flag(software.get('git_dirty_tracked'))}  "
        f"untracked files: {_flag(software.get('git_untracked_present'))}",
        f"Python {_known(software.get('python'), pattern=_VERSION_TEXT)}  OpenCV {_known(software.get('opencv'), pattern=_VERSION_TEXT)}  "
        f"NumPy {_known(software.get('numpy'), pattern=_VERSION_TEXT)}",
        f"Config: refractory {_known(config.get('refractory_s'))} s ({_known(config.get('refractory_rule'), _KNOWN_RULES)}), "
        f"feedback {_known(config.get('feedback_s'))} s, lighting {_known(config.get('lighting'), LIGHTING_LEVELS)}, "
        f"delivered resolution {'x'.join(map(str, resolution)) if resolution_ok else 'unknown'}",
    ]

    valid = report.valid
    counts: dict[str, int] = {}
    for record in valid:
        counts[record["type"]] = counts.get(record["type"], 0) + 1
    lines.append("Records: " + ", ".join(f"{name}={n}" for name, n in sorted(counts.items())))

    end = next((r for r in valid if r["type"] == "session_end"), None)
    frames = [r for r in valid if r["type"] == "frame"]
    keys = [r for r in valid if r["type"] == "focus_key"]
    commits = [r for r in valid if r["type"] == "selection_commit"]
    if end is not None:
        lines.append(f"End: reason {_known(end['reason'], END_REASONS)}, exit code {end['exit_code']}")
        failed = end["failed_read_attempts_total"]
        lines.append(
            f"Counts: frames {end['frames']}; F events raw {end['focus_key_events']}, accepted "
            f"{end['accepted_selections']}, rejected {end['rejected_focus_key_events']}; other keys "
            f"{end['other_key_events']} (codes not stored); failed read attempts "
            f"{'not recorded' if failed is None else failed}"
        )
        first_poll, last_poll = end["t_first_poll_s"], end["t_last_poll_s"]
        if first_poll is not None and last_poll is not None:
            lines.append(f"Exposure (last poll - first poll): {last_poll - first_poll:.6g} s")
            if keys:
                lines.append(f"First F event after the first poll: {keys[0]['t_key_s'] - first_poll:.6g} s")
    else:
        accepted = sum(1 for k in keys if k["accepted"])
        lines.append(f"Counts (no session_end): frames {len(frames)}; F events raw {len(keys)}, accepted {accepted}")

    ends_of_reads = [f["t_read_end_s"] for f in frames]
    intervals = [b - a for a, b in zip(ends_of_reads, ends_of_reads[1:])]
    if len(ends_of_reads) >= 2 and ends_of_reads[-1] > ends_of_reads[0]:
        mean_rate = (len(ends_of_reads) - 1) / (ends_of_reads[-1] - ends_of_reads[0])
        lines.append(f"Mean display-loop rate from frame timestamps: {mean_rate:.4g} frames/s")
    lines.append("Timing series (n, min, median, max; no exclusions):")
    lines.append(_series_line("loop interval (consecutive t_read_end_s)", intervals))
    lines.append(_series_line("time blocked in camera.read", [f["t_read_end_s"] - f["t_read_start_s"] for f in frames]))
    lines.append(_series_line("imshow + first waitKeyEx", [f["t_poll_s"] - f["t_gui_start_s"] for f in frames]))
    lines.append(_series_line("system latency (t_commit_s - t_key_s)", [c["system_latency_s"] for c in commits]))
    lines.append(
        _series_line(
            "poll window of rank-0 F events (t_key_s - t_prev_poll_s)",
            [k["t_key_s"] - k["t_prev_poll_s"] for k in keys if k["poll_rank"] == 0 and k["t_prev_poll_s"] is not None],
        )
    )
    lines.append(
        _series_line(
            "gap of rejected F events to the previous F event",
            [k["gap_since_prev_focus_key_s"] for k in keys if not k["accepted"] and k["gap_since_prev_focus_key_s"] is not None],
        )
    )
    if isinstance(start.get("detector"), dict):
        lines += _describe_detection(start, valid, end)
    return "\n".join(lines)


def _number(value: object) -> float | None:
    return value if type(value) in (int, float) else None


def _describe_detection(start: dict, valid: list[dict], end: dict | None) -> list[str]:
    """Detector lines: guarded identifiers, counts and n/min/median/max series; candidate labels are never printed."""
    detector = start["detector"]
    sha = detector.get("model_sha256")
    excluded = excluded_labels(start)
    listed = detector.get("excluded_classes")
    as_registered = isinstance(listed, list) and tuple(listed) == EXCLUDED_CLASSES
    lines = [
        "Detector (Phase 3, exploratory): "
        f"model {_known(detector.get('model_name'), DETECTOR_MODEL_NAMES)}  "
        f"SHA-256 {sha[:12] if isinstance(sha, str) and _SHA256_TEXT.match(sha) else 'unknown'}  "
        f"rule {_known(detector.get('target_rule'), TARGET_RULES)}",
        f"Detector settings: score threshold {_known(_number(detector.get('score_threshold')))}, "
        f"candidate floor {_known(_number(detector.get('candidate_floor')))}, "
        f"max result age {_known(_number(detector.get('max_result_age_s')))} s, "
        f"excluded classes as registered {_flag(as_registered)}",
    ]
    detections = [r for r in valid if r["type"] == "detection"]
    logged = end.get("detection_results") if end is not None else None
    lines.append(
        f"Detection results: {len(detections)} records"
        + (f" (session_end.detection_results {logged})" if type(logged) is int else "")
    )
    commits = [r for r in valid if r["type"] == "selection_commit" and "target_status" in r]
    key_frames = {
        k["selection_index"]: k["frame_index"] for k in valid if k["type"] == "focus_key" and k["accepted"]
    }
    lags = [
        key_frames[c["selection_index"]] - c["result_frame_index"]
        for c in commits
        if type(c.get("result_frame_index")) is int and c["selection_index"] in key_frames
    ]
    ages = {name: [c[name] for c in commits if _number(c.get(name)) is not None] for name in _RESULT_FIELDS[2:]}
    lines += [
        _series_line(
            "inference duration (t_infer_end_s - t_infer_start_s)", [d["t_infer_end_s"] - d["t_infer_start_s"] for d in detections]
        ),
        _series_line("result age at frame, accepted selections", ages["result_age_at_frame_s"]),
        _series_line("result age at key, accepted selections", ages["result_age_at_key_s"]),
        _series_line("frame lag at selection (key frame_index - result_frame_index)", lags),
    ]
    statuses = {status: 0 for status in TARGET_STATUSES}
    unexpected_status = 0
    labels: dict[str, int] = {}
    unexpected_label = 0
    for commit in commits:
        status = commit["target_status"]
        if status in statuses:
            statuses[status] += 1
        else:
            unexpected_status += 1
        target = commit.get("target")
        if target is not None:
            if label_ok(target, excluded):
                labels[target["label"]] = labels.get(target["label"], 0) + 1
            else:
                unexpected_label += 1
    status_text = ", ".join(f"{name}={n}" for name, n in statuses.items())
    lines.append(
        f"Target status at accepted selections: {status_text}"
        + (f", unexpected value={unexpected_status}" if unexpected_status else "")
    )
    label_items = [f"{name}={n}" for name, n in sorted(labels.items())]
    if unexpected_label:
        label_items.append(f"unexpected value={unexpected_label}")
    lines.append(f"Target labels at accepted selections: {', '.join(label_items) if label_items else 'none'}")
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m src.session.summary",
        description="Validate a FocusBCI session file and print descriptive statistics (no hypothesis tests).",
    )
    parser.add_argument("file", type=Path, help="session file, e.g. data/sessions/session_....jsonl")
    args = parser.parse_args(argv)
    try:
        report = read_session(args.file)
    except OSError as exc:
        print(f"[summary error] could not read {args.file.name}: {exc.strerror or 'OSError'}", file=sys.stderr)
        return EXIT_INVALID
    print(describe(report, args.file.name))
    return EXIT_INVALID if report.status == "invalid" else EXIT_PARSED


if __name__ == "__main__":
    sys.exit(main())
