# First checker run

I ran the checker on `data/demo_baseline_02.csv`, the original export of the completed scripted Feel/high-help DEMO run. The input had 375 rows and ended with the debrief. Predictions are in commit `bdbea98` and the export is in `5fdd1a4`. The [console log](first_run.txt) and [JSON output](first_run.json) preserve the results before any changes to the task or spec.

## What the checker found

| Property | First-run evidence | Follow-up |
|---|---|---|
| D14, O6, O7 | All 15 practice rows log the main partner's initials and help rate. The spec calls for `Z.I.` and `0.50`. The practice order and trial count matched. | The source now sets the partner fields on each row. Confirm the corrected values in a new Cognition.run export. |
| O20 | Nine rows outside the spec's response list contain a Space response. They are the slider example, partner introduction, and seven breaks. | O20 now includes those three screen types. |
| O21 | The fullscreen plugin supplies `rt` on its row, outside the list in O21. | O21 now includes the fullscreen RT when the prompt is submitted. |
| Q9, I1–I3, I5 | The baseline export lacks onset, response and offset timestamps, the refresh estimate, frame intervals, and window dimensions. Cognition.run supplies `user_agent`. | Collect instrumented exports for software timing and verify where the browser metadata come from. |

The first run gave 89 `PASS`, 5 `FAIL`, 6 `PILOT`, and 15 `UNDETERMINED` across 115 properties. A `PASS` covers the specific criterion in the result. If a property includes a screen or source claim, check the separate `follow_up` entry before marking it settled.

With the updated O20 and O21 rules, the original export gives 91 `PASS`, 3 `FAIL`, 6 `PILOT`, and 15 `UNDETERMINED`. The three remaining failures are the original practice metadata. The archived first-run output still shows all five initial findings.

## Property mapping

The first-run JSON has one entry for each D1–D16, Q1–Q23, O1–O71 and I1–I5. Each entry gives the input path, expected criterion, observed evidence, verdict, and any source or pilot follow-up. For O properties, the criterion starts with the column name and specifies which rows carry a value. The source is grouped under `check_design`, `check_presentation`, `output_fields`, and `check_instrumentation` in `check_a7.py`.

The timing checks are ready for exports that include the timestamp and refresh fields already named in the spec. For I3, export `frame_intervals_ms` as a JSON array of positive millisecond intervals spanning the fixation onset estimate to the next screen's onset estimate. The checker compares the total with the logged duration within one refresh period and counts intervals above 1.5 refresh periods. It lists fixation trials with late intervals or out-of-tolerance duration. Source review still needs to trace the startup refresh sampling and establish the clock for onsets and responses.

The initial results on this page are archived in `df454aa`. The current checker includes the I3 correction prompted by the [deliberate fault corpus](../faults/README.md).

## Human and source checks

Use the `follow_up` text in the JSON as the checklist. Record the run identifier, condition, observed behavior and any failure alongside the relevant property ID. A scripted run cannot show how a naive tester understood the instructions.

- **Opening and consent-free DEMO flow.** Compare Q1–Q3 with the actual opening screens. Try another key, early and late Space, and a held Space. Record any skipped screen or accepted ineligible key. Test the debrief under Q21 and review the live credit setup privately.
- **Instructions, reminders and questionnaires.** Compare both condition variants and the shared screens for Q4–Q7 and Q17–Q20. Try leaving required answers blank, submitting a wrong comprehension answer, and entering optional demographics text. Record unexpected gating, feedback or text differences.
- **Trial controls and images.** For Q9–Q16, Q22 and Q23, watch help and no-help trials, including both types of emotion probe. Try clicking the slider at its starting value, attempting to submit an attention check below 100, submitting a typing entry twice too quickly, and pressing Space on a memory question. Record the exact screen and the action that produced unexpected behavior.
- **Source review.** Trace assignment and schedule generation for D3–D4 and D7–D8, ID use for D16, and the clock and recording hooks for I1–I5. Keep the wording comparison under Q4 open until the reference version is settled.
