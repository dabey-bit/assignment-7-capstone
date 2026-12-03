"""Regression checks against the de-identified DEMO input and edited test copies."""

from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import re
import tempfile
import unittest

import check_a7 as a7
import generate_faults as faults


ROOT = Path(__file__).resolve().parent
BASELINE = ROOT / faults.BASELINE


class CheckerTest(unittest.TestCase):
    def setUp(self):
        self.session = a7.Session.read(BASELINE)

    def verdicts(self, kind="test"):
        return {result.property_id: result.verdict for result in a7.run_checks(self.session, kind)}

    def edit(self, event, **fields):
        self.session.select(event)[0].update(fields)

    def edit_fixation_end(self, **fields):
        self.session.select("expectation", a7.main)[0].update(fields)

    def test_baseline_covers_every_spec_id(self):
        properties = set(re.findall(r"^\| ([DQOI]\d+) \|", (ROOT / "spec.md").read_text(encoding="utf-8"), re.M))
        verdicts = self.verdicts()
        self.assertEqual(properties, set(verdicts))
        self.assertEqual({key for key, value in verdicts.items() if value == "FAIL"}, {"D14", "O6", "O7"})
        self.assertEqual(verdicts["O20"], "PASS")
        self.assertEqual(verdicts["O21"], "PASS")
        self.assertEqual(verdicts["O69"], "PASS")
        self.assertEqual(verdicts["I5"], "UNDETERMINED")

    def test_research_mode_rejects_forced_assignment(self):
        verdicts = self.verdicts("research")
        self.assertEqual(verdicts["D3"], "FAIL")
        self.assertEqual(verdicts["O4"], "FAIL")

    def test_excel_boolean_case_preserves_verdicts(self):
        expected = self.verdicts()
        for row in self.session.rows:
            for name, value in row.items():
                if value in {"true", "false"}:
                    row[name] = value.upper()
        self.assertEqual(self.verdicts(), expected)

    def test_invalid_boolean_still_fails(self):
        self.edit("typing_task", typing_completed="YES")
        self.edit("attention_check", attention_passed="YES")
        verdicts = self.verdicts()
        self.assertEqual(verdicts["O37"], "FAIL")
        self.assertEqual(verdicts["O49"], "FAIL")

    def test_help_schedule_detects_a_valid_but_incorrect_outcome(self):
        outcome = next(row for row in self.session.select("outcome", a7.main) if row["outcome"] == "1")
        outcome["outcome"] = "0"
        verdicts = self.verdicts()
        for pid in ("D6", "D7", "Q8", "Q14", "O27"):
            self.assertEqual(verdicts[pid], "FAIL", pid)

    def test_check_placement_and_out_of_range_slider(self):
        self.edit("attention_check", after_trial="15", response="101")
        verdicts = self.verdicts()
        for pid in ("D11", "D12", "Q16", "O48", "O49"):
            self.assertEqual(verdicts[pid], "FAIL", pid)

    def test_navigation_rows_require_a_space_response(self):
        self.edit("slider_example", response="Enter")
        self.edit("partner_intro", response="")
        self.edit("section_break", response="Enter")
        self.assertEqual(self.verdicts()["O20"], "FAIL")
        result = next(result for result in self.session.results if result.property_id == "O20")
        self.assertIn("Invalid value or relationship on 2 rows", result.evidence)
        self.assertIn("Missing on 1 rows", result.evidence)

    def test_successful_fullscreen_requires_response_time(self):
        self.edit("fullscreen", rt="")
        self.assertEqual(self.verdicts()["O21"], "FAIL")

    def test_skipped_fullscreen_has_no_response_time(self):
        self.edit("fullscreen", success="false", rt="")
        verdicts = self.verdicts()
        self.assertEqual(verdicts["Q1"], "FAIL")
        self.assertEqual(verdicts["O21"], "PASS")

    def test_empty_optional_text_and_unexpected_text(self):
        self.edit("demographics_gender", gender_self_describe="Test text")
        verdicts = self.verdicts()
        self.assertEqual(verdicts["O60"], "FAIL")
        self.assertEqual(verdicts["O61"], "PASS")
        self.assertEqual(verdicts["Q20"], "FAIL")

    def test_missing_required_column(self):
        self.session.columns.remove("event")
        for row in self.session.rows:
            row.pop("event")
        verdicts = self.verdicts()
        self.assertEqual(verdicts["O10"], "FAIL")
        self.assertEqual(verdicts["Q8"], "FAIL")

    def test_missing_or_invalid_instrumentation(self):
        self.session.columns.add("onset_ms")
        for row in self.session.rows:
            row["onset_ms"] = ""
        self.edit("fixation", onset_ms="NaN")
        verdicts = self.verdicts()
        self.assertEqual(verdicts["O64"], "FAIL")
        self.assertEqual(verdicts["O65"], "UNDETERMINED")
        self.assertEqual(verdicts["Q9"], "UNDETERMINED")

    def add_synthetic_timing(self):
        columns, rows = faults.synthetic_base()
        self.session = a7.Session(BASELINE, columns, rows)

    def test_instrumented_values_and_tolerance(self):
        self.add_synthetic_timing()
        verdicts = self.verdicts()
        for pid in ("Q9", "I1", "I2", "I3", "I5", "O64", "O65", "O66", "O67", "O68", "O70", "O71"):
            self.assertEqual(verdicts[pid], "PASS", pid)

    def test_swapped_timestamps_and_a_late_frame(self):
        self.add_synthetic_timing()
        self.edit_fixation_end(offset_ms="1", frame_intervals_ms="[16.7, 25.1]")
        self.edit("memory_check", response_ms="1")
        verdicts = self.verdicts()
        for pid in ("Q9", "I1", "I2", "I3"):
            self.assertEqual(verdicts[pid], "FAIL", pid)

    def test_truncated_frame_series_fails_with_the_right_count(self):
        self.add_synthetic_timing()
        self.edit_fixation_end(frame_intervals_ms="[16.67]")
        verdicts = self.verdicts()
        self.assertEqual(verdicts["Q9"], "PASS")
        self.assertEqual(verdicts["O68"], "PASS")
        self.assertEqual(verdicts["I3"], "FAIL")

    def test_full_frame_series_can_include_a_correctly_reported_late_frame(self):
        self.add_synthetic_timing()
        self.edit_fixation_end(frame_intervals_ms=json.dumps([26] + [1000 / 60] * 74), late_frames="1")
        verdicts = self.verdicts()
        self.assertEqual(verdicts["I3"], "PASS")
        result = next(result for result in self.session.results if result.property_id == "I3")
        self.assertIn("Timing audit trial numbers: 1.", result.evidence)

    def test_new_offset_rejects_fabricated_expectation_boundary(self):
        self.add_synthetic_timing()
        self.edit_fixation_end(offset_ms="90000")
        verdicts = self.verdicts()
        self.assertEqual(verdicts["I1"], "FAIL")
        self.assertEqual(verdicts["O66"], "PASS")

    def test_window_size_is_recorded_only_from_main_task(self):
        self.add_synthetic_timing()
        self.edit("fullscreen", window_width="1280", window_height="800")
        verdicts = self.verdicts()
        for pid in ("I5", "O70", "O71"):
            self.assertEqual(verdicts[pid], "FAIL", pid)

    def test_cli_writes_results_and_exits_nonzero_on_failures(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "results.json"
            console = io.StringIO()
            with redirect_stdout(console):
                status = a7.main_cli([str(BASELINE), "--json", str(output)])
            self.assertEqual(status, 1)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["summary"]["FAIL"], 3)
            self.assertEqual(report["design_cells_by_file"]["feel/high"], 1)
            self.assertIn("D14 FAIL", console.getvalue())

    def test_held_out_combined_faults_on_unrelated_filename(self):
        columns, rows = faults.synthetic_base()
        memory = next(row for row in rows if row["event"] == "memory_check")
        memory["memory_rt"] = "-20"
        end = next(row for row in rows if row.get("item") == "strategy_success")
        rows.remove(end)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "session.csv"
            faults.write_csv(path, columns, rows)
            session = a7.Session.read(path)
            failed = {result.property_id for result in a7.run_checks(session, "test")
                      if result.verdict == "FAIL"}
        self.assertTrue({"Q18", "I2", "O12", "O43"} <= failed, failed)


if __name__ == "__main__":
    unittest.main()
