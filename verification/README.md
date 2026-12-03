# First checker run

I checked the original 375-row Feel/high DEMO export after recording predictions in `bdbea98`. The export is in `5fdd1a4`. [Archived CSV](../data/superseded/demo_baseline_02.csv) · [First console log](first_run.txt) · [First JSON results](first_run.json)

## What the checker found

| Property | First-run evidence | Follow-up |
|---|---|---|
| D14, O6, O7 | All 15 practice rows log the main partner's initials and help rate. The spec calls for `Z.I.` and `0.50`. The practice order and trial count matched. | After the fix, all 15 practice rows in DEMO run #3 carry `Z.I.` and `0.50`. |
| O20 | Nine rows outside the spec's response list contain a Space response. They are the slider example, partner introduction, and seven breaks. | O20 now includes those three screen types. |
| O21 | The fullscreen plugin supplies `rt` on its row, outside the list in O21. | O21 now includes the fullscreen RT when the prompt is submitted. |
| Q9, I1–I3, I5 | The baseline export lacks onset, response and offset timestamps, the refresh estimate, frame intervals, and window dimensions. Cognition.run supplies `user_agent`. | Collect instrumented exports for software timing and verify where the browser metadata come from. |

The first run gave 89 PASS, 5 FAIL, 6 PILOT, and 15 UNDETERMINED. PASS covers the stated file criterion. Check `follow_up` for any screen or source evidence still needed.

After clarifying O20 and O21, the same export has three failures, all practice metadata. The archived first results still show the original five findings.

## Property mapping

The JSON has one entry per D/Q/O/I property, with the file, criterion, evidence, verdict, and follow-up. Each O criterion names its column and required rows. The checks are grouped by family in `check_a7.py`.

For timing, the checker reads 60 startup samples and joins each fixation to its expectation row. It checks the frame intervals and flags durations outside one sampled refresh period of 1250 ms.

The initial results on this page are archived in `df454aa`. The current checker includes the I3 correction prompted by the [deliberate fault corpus](../faults/README.md).

## Instrumented DEMO check

Run #3 gave 105 `PASS`, 1 `FAIL`, 6 `PILOT`, and 3 `UNDETERMINED`. Q9 failed because 11 of 80 fixation durations fell outside 1250 ms ± one refresh interval. The median was 1266.285 ms and the range was 1249.300–1283.392 ms. No callback interval exceeded the late-frame threshold. I1, I2, I3, and I5 passed. [Run #3 results](timing_smoke.json)

The first tester’s original check is summarized alongside the approved, privacy-edited CSV. The second tester’s `quiet_02` export fails Q9, O65, and I2. [First tester](human_verification.md) · [Quiet-repeat results](quiet_repeat_checks.json) · [Matrix](verification_matrix.md) · [Timing audit](timing_audit.md)

Both testers hadn’t read the spec. Their comments are recorded alongside the checks still needed. [Pilot notes](pilot_notes.md)

## Human and source checks

Use `follow_up` in the JSON as the checklist. Record the run, condition, property ID, action, and result.

- **Q1–Q3, Q21.** Test fullscreen, another key, early and held Space, and the debrief. Review live credit privately. I tested held Space by hand during development; this checklist is for a recorded repeat.
- **Q4–Q7, Q17–Q20.** Compare the text in both conditions. Try blank answers, wrong comprehension answers, and optional demographic text.
- **Q9–Q16, Q22–Q23.** Watch both outcome types and their emotion probes. Test a slider click at its start value, attention below 100, fast repeated typing, and Space on a memory question.
- **D3–D4, D7–D8, D16, I1–I5.** Trace assignment, schedules, ID use, and timing clocks in the source. Q4 passed the source comparison; a CSV alone cannot establish the wording shown.
