"""Regenerate the synthetic Assignment 7 fault fixtures and replay the checker."""

import argparse
import csv
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Callable

import check_a7 as checker


BASELINE = Path("data/superseded/demo_baseline_02.csv")
SYNTHETIC = "base_synthetic.csv"
MANUAL_ONLY = {"D8", "Q3", "Q4", "Q5", "Q7", "Q12", "Q15", "Q21", "I4"}
TIMING_COLUMNS = {"onset_ms", "offset_ms", "response_ms", "late_frames", "frame_intervals_ms", "refresh_samples_ms",
                  "refresh_hz_est", "window_width", "window_height"}


def compact_json(value):
    return json.dumps(value, separators=(",", ":"))


def write_csv(path, columns, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def synthetic_base():
    session = checker.Session.read(BASELINE)
    columns = [field.name for field in checker.output_fields(session, "test")] + ["frame_intervals_ms", "refresh_samples_ms"]
    rows = []
    # Deliberately artificial clock. No samples from this clock belong in data/ or the timing audit.
    tick = 0
    samples = compact_json([16.67] * 75)
    calibration = compact_json([1000 / 60] * 60)
    in_main = False
    for original in session.rows:
        row = {column: original.get(column, "") for column in columns}
        row.update(dict.fromkeys(TIMING_COLUMNS, ""))
        label = checker.event(row)
        if checker.practice(row):
            row.update(partner_name="Z.I.", partner_help_rate="0.50")
        row.update(refresh_hz_est="60", user_agent="Synthetic A7 test browser")
        if label == "preload":
            row["refresh_samples_ms"] = calibration
        in_main = in_main or label == "fixation"
        if in_main:
            row.update(window_width="1280", window_height="800")
        if label in checker.TIMED_SCREEN:
            row["onset_ms"] = str(tick)
        if label in checker.TIMED_RESPONSE:
            rt_column = "memory_rt" if label == "memory_check" else "rt"
            row["response_ms"] = str(tick + float(row[rt_column]))
        if checker.fixation_end(row):
            row.update(offset_ms=str(tick), late_frames="0", frame_intervals_ms=samples)
        rows.append(row)
        tick += 1250 if label == "fixation" else 2000
    return columns, rows


@dataclass(frozen=True)
class Fault:
    name: str
    targets: tuple[str, ...]
    change: Callable


def label(row):
    # Render the actual index and event to make faults traceable after mutations shift rows.
    return f"data row {int(row['trial_index']) + 1} (`{row['event']}`)"


def short_value(value):
    return repr(value) if len(value) <= 64 else f"<value with {len(value)} characters>"


def first_line(rows, selector):
    return next((index, row) for index, row in enumerate(rows) if selector(row))


def edit(column, replacement, selector):
    def apply(_columns, rows):
        _index, row = first_line(rows, selector)
        old = row[column]
        new = replacement(old) if callable(replacement) else replacement
        if old == new:
            raise ValueError(f"Fault would leave {column} unchanged at {label(row)}")
        target = label(row)
        row[column] = new
        return f"Set `{column}` on {target} from `{short_value(old)}` to `{short_value(new)}`."
    return apply


def remove_row(selector):
    def apply(_columns, rows):
        index, row = first_line(rows, selector)
        del rows[index]
        return f"Removed {label(row)}."
    return apply


def duplicate_row(selector):
    def apply(_columns, rows):
        index, row = first_line(rows, selector)
        rows.insert(index + 1, row.copy())
        return f"Duplicated {label(row)} immediately after the original."
    return apply


def swap_rows(first, second):
    def apply(_columns, rows):
        first_index, first_row = first_line(rows, first)
        second_index, second_row = first_line(rows, second)
        rows[first_index], rows[second_index] = second_row, first_row
        return f"Swapped {label(first_row)} and {label(second_row)} without changing their logged indices."
    return apply


def remove_column(name):
    def apply(columns, rows):
        columns.remove(name)
        for row in rows:
            row.pop(name)
        return f"Removed the `{name}` column and its values from the whole file."
    return apply


def combined(*mutations):
    def apply(columns, rows):
        return " ".join(change(columns, rows) for change in mutations)
    return apply


def on(name, where=checker.any_row):
    return lambda row: checker.event(row) == name and where(row)


def at(name, trial=None, where=checker.main):
    return on(name, lambda row: where(row) and (trial is None or checker.trial_number(row) == trial))


def flip(value):
    return {"false": "true", "true": "false"}[value]


def cases():
    first = on("preload")
    fixation = on("fixation")
    fixation_end = at("expectation")
    expectation = on("expectation")
    outcome = on("outcome")
    attention = on("attention_check")
    memory = at("memory_check")
    past = at("expectation", 2)
    practice = at("expectation", where=checker.practice)
    p1 = on("comprehension_check", lambda row: checker.selected(row, 1))
    p2 = on("comprehension_check", lambda row: checker.selected(row, 2))
    post = on("emotion_rating", checker.post)

    def cell(name, targets, column, replacement, selector):
        return Fault(name, tuple(targets.split()), edit(column, replacement, selector))

    return [
        cell("mixed-condition", "D1 O2", "condition", "notfeel", first),
        cell("mixed-help-condition", "D2 O3", "help_condition", "low", first),
        cell("invalid-assignment-source", "D3 O4", "assignment_source", "unrecognized", first),
        cell("unknown-partner-image", "D4 O5", "partner_image", "unrecognized.png", at("expectation")),
        cell("trial-number-outside-range", "D5 O14", "trial_number", "81", at("expectation")),
        cell("incorrect-help-count", "D6 D7 Q14", "outcome", "0", at("outcome", where=lambda row: checker.main(row) and row["outcome"] == "1")),
        cell("memory-on-prohibited-position", "D9 D12 O39 O40", "after_trial_in_partner", "4", memory),
        cell("wrong-memory-target", "D10 O41", "target_trial_in_partner", "1", memory),
        cell("attention-on-wrong-trial", "D11 O48", "after_trial", "13", attention),
        cell("probe-in-wrong-trial", "D13 O18", "is_probe", flip, fixation),
        cell("practice-partner-label", "D14 O6", "partner_name", "D.J.", practice),
        cell("practice-partner-rate", "O7", "partner_help_rate", "0.70", practice),
        cell("incorrect-previous-expectation", "D15 O28", "prev_expectation", "999", past),
        cell("inconsistent-sona-id", "D16 O1", "sona_id", "DEMO-SYNTHETIC-ID", first),
        cell("fullscreen-failed", "Q1", "success", "false", on("fullscreen")),
        Fault("opening-event-order", ("Q2", "O12"), swap_rows(on("welcome"), on("instruction"))),
        cell("invalid-break-section", "Q6 Q17 O17", "section_number", "8", on("section_break")),
        Fault("missing-fixation", ("Q8",), remove_row(fixation)),
        cell("slow-fixation", "Q9", "offset_ms", lambda value: str(float(value) + 35), fixation_end),
        cell("wrong-slider-start", "Q10 O63", "slider_start", "49", expectation),
        cell("wrong-post-outcome-banner", "Q11 O33", "received_help", flip, post),
        cell("outcome-response-too-early", "Q13 O21", "rt", "299", outcome),
        cell("below-maximum-attention-response", "Q16 O20 O49", "response", "99", attention),
        cell("unexpected-break-key", "O20", "response", "Enter", on("section_break")),
        cell("missing-fullscreen-rt", "O21", "rt", "", on("fullscreen")),
        cell("unknown-end-measure", "Q18 O57", "item", "unrecognized", on("end_measure")),
        cell("blank-open-ended-answer", "Q19 O58", "emotion_basis", "   ", on("open_ended")),
        cell("blank-age", "Q20 O59", "age", "", on("demographics_age")),
        cell("missing-rating-response", "Q22", "response", "", expectation),
        cell("invalid-preload-success", "Q23 O62", "success", "unknown", first),
        cell("incorrect-practice-help-level", "O8", "partner_help_level", "high", practice),
        cell("incorrect-partner-slot", "O9", "partner_slot", "1", practice),
        cell("unknown-event", "O10", "event", "unrecognized", on("welcome")),
        Fault("missing-plugin-column", ("O11",), remove_column("trial_type")),
        cell("negative-elapsed-time", "O13", "time_elapsed", "-1", first),
        cell("incorrect-trial-in-partner", "O15", "trial_in_partner", "2", fixation),
        cell("incorrect-trial-in-section", "O16", "trial_in_section", "9", memory),
        cell("invalid-practice-flag", "O19", "is_practice", "unknown", expectation),
        cell("first-move-after-response", "O22", "first_move_rt", "10000", expectation),
        cell("outcome-outside-binary-range", "O23", "outcome", "2", outcome),
        cell("incorrect-copied-expectation", "O24", "expectation", "999", outcome),
        cell("incorrect-copied-expectation-rt", "O25", "expectation_rt", "-1", outcome),
        cell("incorrect-copied-first-move-rt", "O26", "expectation_first_move_rt", "-1", outcome),
        cell("incorrect-prediction-error", "O27", "rpe", "101", outcome),
        cell("incorrect-previous-outcome", "O29", "prev_outcome", "2", past),
        cell("incorrect-previous-rpe", "O30", "prev_rpe", "101", past),
        cell("incorrect-expectation-update", "O31", "update_from_prev", "101", past),
        cell("invalid-rating-phase", "O32", "rating_timing", "unknown", on("emotion_rating")),
        cell("incorrect-copied-pre-emotion", "O34", "pre_emotion", "101", post),
        cell("incorrect-copied-post-emotion", "O35", "post_emotion", "101", post),
        cell("incorrect-emotion-change", "O36", "emotion_change", "201", post),
        cell("incomplete-typing", "O37", "typing_completed", "false", on("typing_task")),
        cell("incorrect-typing-count", "O38 Q14", "typing_count", "19", on("typing_task")),
        cell("invalid-memory-response", "O42", "memory_response", "unknown", memory),
        cell("negative-memory-rt", "O43", "memory_rt", "-1", memory),
        cell("wrong-memory-correct-answer", "O44", "memory_correct_answer", lambda value: "yes" if value == "no" else "no", memory),
        cell("incorrect-memory-score", "O45", "memory_correct", flip, memory),
        cell("incorrect-memory-one-back-score", "O46", "matches_one_back", flip, memory),
        cell("invalid-attention-check-number", "O47", "check_number", "99", attention),
        cell("invalid-attention-attempt-count", "O50", "attention_failed_attempts", "-1", attention),
        cell("invalid-comprehension-page", "O51", "page", "3", p1),
        cell("incorrect-comprehension-score-first-page", "O52", "comprehension_score_p1", "-1", p1),
        cell("incorrect-comprehension-score-second-page", "O53", "comprehension_score_p2", "-1", p2),
        cell("incorrect-comprehension-answer-key", "O54", "strategy_comp_correct_answer", "unrecognized", p2),
        cell("incorrect-ignore-option-flag", "O55", "chose_ignore_option", flip, p2),
        cell("incorrect-total-comprehension-score", "O56", "comprehension_score", "4", p2),
        cell("unexpected-self-describe-text", "O60", "gender_self_describe", "Synthetic test text", on("demographics_gender")),
        cell("unexpected-other-race-text", "O61", "race_other_text", "Synthetic test text", on("demographics_race")),
        cell("negative-onset", "O64 I1", "onset_ms", "-1", fixation),
        cell("negative-response-timestamp", "O65 I2", "response_ms", "-1", expectation),
        cell("negative-offset", "O66", "offset_ms", "-1", fixation_end),
        cell("negative-refresh-rate", "O67", "refresh_hz_est", "-60", first),
        cell("incorrect-late-frame-count", "O68 I3", "late_frames", "-1", fixation_end),
        cell("missing-user-agent", "O69 I5", "user_agent", "", first),
        cell("zero-window-width", "O70", "window_width", "0", fixation),
        cell("negative-window-height", "O71", "window_height", "-1", fixation),
        cell("truncated-frame-intervals", "I3", "frame_intervals_ms", "[16.67]", fixation_end),
        cell("truncated-refresh-sample", "I3", "refresh_samples_ms", "[16.67]", first),
        Fault("combined-trial-and-rating-faults", ("D5", "O12", "Q10"), combined(
            edit("response", "101", expectation), duplicate_row(at("expectation", 79)))),
    ]


def generate(destination):
    destination.mkdir(parents=True, exist_ok=True)
    columns, rows = synthetic_base()
    base = destination / SYNTHETIC
    write_csv(base, columns, rows)
    base_results = checker.run_checks(checker.Session.read(base), "test")
    capable = {result.property_id for result in base_results if result.verdict == "PASS"}
    unexpected = [f"{result.property_id} {result.verdict}" for result in base_results
                  if result.verdict == "FAIL" or (result.property_id in MANUAL_ONLY) == (result.verdict == "PASS")]
    if unexpected:
        raise ValueError(f"Synthetic base did not establish the expected check coverage: {', '.join(unexpected)}")

    definition = cases()
    planned = {target for fault in definition for target in fault.targets}
    if capable != planned:
        raise ValueError(f"Coverage mismatch. Missing: {sorted(capable - planned)}. Extra: {sorted(planned - capable)}.")
    expected_names = {fault.name + ".csv" for fault in definition} | {SYNTHETIC}
    extra = {path.name for path in destination.glob("*.csv")} - expected_names
    if extra:
        raise ValueError(f"Unregistered CSV fixtures: {', '.join(sorted(extra))}")

    results = []
    for fault in definition:
        fault_columns = columns.copy()
        fault_rows = [row.copy() for row in rows]
        change = fault.change(fault_columns, fault_rows)
        path = destination / (fault.name + ".csv")
        write_csv(path, fault_columns, fault_rows)
        check = checker.run_checks(checker.Session.read(path), "test")
        detected = [result.property_id for result in check if result.verdict == "FAIL"]
        results.append({"file": path.name, "base": SYNTHETIC, "change": change,
                        "expected_fail": list(fault.targets), "actual_fail": detected,
                        "missed": [target for target in fault.targets if target not in detected]})
    missed = [result for result in results if result["missed"]]
    caught = {target for result in results for target in result["expected_fail"] if target in result["actual_fail"]}
    report = {"original_export": BASELINE.as_posix(), "synthetic_base": SYNTHETIC,
              "pass_capable_checks": len(capable), "checks_with_detected_faults": len(caught),
              "fault_files": len(results), "files_with_missed_targets": len(missed), "results": results}
    (destination / "detection.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    write_readme(destination, report)
    print(f"Replayed {len(results)} fault files for {len(capable)} PASS-capable checks.")
    print(f"Caught a targeted fault for {len(caught)} checks. {len(missed)} files had an undetected target.")
    for result in missed:
        print(f"{result['file']} missed {', '.join(result['missed'])}")
    return int(bool(missed))


def write_readme(destination, report):
    lines = [
        "# Assignment 7 fault files", "",
        f"The files in this folder are deliberately edited test fixtures. The original [DEMO CSV](../{BASELINE.as_posix()}) is in `data/superseded/`.", "",
        "[base_synthetic.csv](base_synthetic.csv) keeps the DEMO trial sequence. It corrects the known practice name and rate and keeps the checker columns, including the Space responses and fullscreen RT from the original export. It adds an artificial 60 Hz clock, fixation frame intervals, and window dimensions, and uses a placeholder browser string. Use the real DEMO CSV for observations about the original build.", "",
        "## Verify the corpus", "",
        "Run `python -B -X utf8 generate_faults.py` from the repository root. It regenerates every CSV, runs the checker on each one, and exits nonzero if an intended failure is missed. Use `python -B -X utf8 check_a7.py faults/missing-fixation.csv` to inspect one fixture. Data row numbers count from 1 after the header.", "",
        f"The replay covered {report['fault_files']} fault files for {report['pass_capable_checks']} checks that can return PASS. "
        f"It found a targeted failure for {report['checks_with_detected_faults']} checks. "
        f"Files with any undetected target: {report['files_with_missed_targets']}.", "",
        "Every fault uses `base_synthetic.csv` as its base. The [JSON report](detection.json) lists all actual failures, including side effects beyond the intended IDs.", "",
        "| Fault file | Deliberate change | Expected FAIL | Missed |",
        "| --- | --- | --- | --- |",
    ]
    for result in report["results"]:
        expected = ", ".join(result["expected_fail"])
        missed = ", ".join(result["missed"]) or "None"
        lines.append(f"| [{result['file']}]({result['file']}) | {result['change']} | {expected} | {missed} |")
    (destination / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("faults"))
    raise SystemExit(generate(parser.parse_args().output))
