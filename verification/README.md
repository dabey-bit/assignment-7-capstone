# First checker run

I ran the checker on the original 375-row, scripted Feel/high-help DEMO export. It ended with the debrief. Predictions are in `bdbea98` and the export first appeared at `data/demo_baseline_02.csv` in `5fdd1a4`. The [archived export](../data/superseded/demo_baseline_02.csv), [console log](first_run.txt), and [JSON output](first_run.json) preserve the first run.

## What the checker found

| Property | First-run evidence | Follow-up |
|---|---|---|
| D14, O6, O7 | All 15 practice rows log the main partner's initials and help rate. The spec calls for `Z.I.` and `0.50`. The practice order and trial count matched. | After the fix, all 15 practice rows in DEMO run #3 carry `Z.I.` and `0.50`. |
| O20 | Nine rows outside the spec's response list contain a Space response. They are the slider example, partner introduction, and seven breaks. | O20 now includes those three screen types. |
| O21 | The fullscreen plugin supplies `rt` on its row, outside the list in O21. | O21 now includes the fullscreen RT when the prompt is submitted. |
| Q9, I1–I3, I5 | The baseline export lacks onset, response and offset timestamps, the refresh estimate, frame intervals, and window dimensions. Cognition.run supplies `user_agent`. | Collect instrumented exports for software timing and verify where the browser metadata come from. |

The first run gave 89 `PASS`, 5 `FAIL`, 6 `PILOT`, and 15 `UNDETERMINED` across 115 properties. A `PASS` covers the specific criterion in the result. If a property includes a screen or source claim, check the separate `follow_up` entry before marking it settled.

With the updated O20 and O21 rules, the original export gives 91 `PASS`, 3 `FAIL`, 6 `PILOT`, and 15 `UNDETERMINED`. The three remaining failures are the original practice metadata. The archived first-run output still shows all five initial findings.

## Property mapping

The first-run JSON has one entry for each D1–D16, Q1–Q23, O1–O71 and I1–I5. Each entry gives the input path, expected criterion, observed evidence, verdict, and any source or pilot follow-up. For O properties, the criterion starts with the column name and specifies which rows carry a value. The source is grouped under `check_design`, `check_presentation`, `output_fields`, and `check_instrumentation` in `check_a7.py`.

The checker reads the 60 startup intervals from `refresh_samples_ms` on the preload row. Each main expectation row supplies the end and `frame_intervals_ms` for its preceding fixation. The checker joins the rows by trial number, checks interval coverage, and lists trials with late intervals or a duration outside the one-refresh-period tolerance. These are software timing checks.

The initial results on this page are archived in `df454aa`. The current checker includes the I3 correction prompted by the [deliberate fault corpus](../faults/README.md).

## Instrumented DEMO check

Run #3 gave 105 `PASS`, 1 `FAIL`, 6 `PILOT`, and 3 `UNDETERMINED`. Q9 failed because 11 of 80 fixation durations fell outside 1250 ms ± one refresh interval. The median was 1266.285 ms and the range was 1249.300–1283.392 ms. No callback interval exceeded the late-frame threshold. I1, I2, I3, and I5 passed. [Run #3 results](timing_smoke.json)

## Human and source checks

Use the `follow_up` text in the JSON as the checklist. Record the run identifier, condition, observed behavior and any failure alongside the relevant property ID. A scripted run cannot show how a naive tester understood the instructions.

- **Opening and consent-free DEMO flow.** Compare Q1–Q3 with the actual opening screens. Try another key, early and late Space, and a held Space. Record any skipped screen or accepted ineligible key. Test the debrief under Q21 and review the live credit setup privately.
- **Instructions, reminders and questionnaires.** Compare both condition variants and the shared screens for Q4–Q7 and Q17–Q20. Try leaving required answers blank, submitting a wrong comprehension answer, and entering optional demographics text. Record unexpected gating, feedback or text differences.
- **Trial controls and images.** For Q9–Q16, Q22 and Q23, watch help and no-help trials, including both types of emotion probe. Try clicking the slider at its starting value, attempting to submit an attention check below 100, submitting a typing entry twice too quickly, and pressing Space on a memory question. Record the exact screen and the action that produced unexpected behavior.
- **Source review.** Trace assignment and schedule generation for D3–D4 and D7–D8, ID use for D16, and the clock and recording hooks for I1–I5. Keep the wording comparison under Q4 open until the reference version is settled.
