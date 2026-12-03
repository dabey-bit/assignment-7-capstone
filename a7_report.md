# Assignment 7 report

I checked one session of my Feel vs. Not Feel task. The task generates each help schedule at runtime. The DEMO uses the same task structure with the live SONA credit redirect disabled. [Specification](spec.md) · [DEMO setup](experiment/README.md)

## What the checks found

| Run | PASS | FAIL | PILOT | UNDETERMINED |
| --- | ---: | ---: | ---: | ---: |
| [Baseline](data/superseded/demo_baseline_02.csv) | 91 | 3 | 6 | 15 |
| [Timing smoke](data/demo_instrumented_03.csv) | 105 | 1 | 6 | 3 |
| [Quiet](data/quiet_01_quiet.csv) | 105 | 1 | 6 | 3 |
| [Muted video](data/video_02_muted.csv) | 105 | 1 | 6 | 3 |
| [Human quiet repeat](data/quiet_02.csv) | 103 | 3 | 6 | 3 |
| [First tester (edited)](data/tester_01_reviewed.csv) | 89 | 5 | 6 | 15 |
| [First tester original, private](verification/human_verification.md) | 91 | 3 | 6 | 15 |
| DEMO pilot export | 104 | 2 | 6 | 3 |

The first tester has all 80 main trials and reaches the debrief. I supplied an edited copy with generic answers and the SONA ID, run ID, and IP columns removed. The review copy also blanks referrer and recorded-at values. It has the original practice metadata issue and two schema failures because the ID column was removed. Both columns describe the same session. [Privacy edits and checks](verification/human_verification.md)

The tester hadn’t read the spec. They found the instructions clear but long and the layout simple. They also tried low help without finishing and found the typing effortful. [Pilot notes](verification/pilot_notes.md)

The second tester’s quiet repeat also has all 80 trials and ends at the debrief. They hadn’t read the spec. They liked the layout, found the task’s purpose unclear, and sometimes struggled with two-trials-back memory. They used Edge 158.0.0.0 on Windows with other apps closed. The browser measured an estimated 119.05 Hz. [Second tester notes](verification/pilot_notes.md)

The human quiet repeat failed Q9, O65, and I2. It had 44 fixation durations outside the calibrated tolerance, one missing response timestamp, and five further response-clock mismatches. These findings are retained in the report. [Quiet-repeat checks](verification/quiet_repeat_checks.json)

The dashboard also had a finished `pilot_03` export with 407 rows and all 80 main trials. The checker flagged Q9 and I2. Its connection to the reported participant feedback is unverified.

The instrumented smoke run confirmed the browser logs and practice metadata. Q9 flagged 11 of 80 estimated fixation durations. The per-run breakdown, browser timing limits, and complete property matrix are available below. [Timing audit](verification/timing_audit.md) · [Verification matrix](verification/verification_matrix.md)

## Fixes and preserved evidence

| Commit | What the check found | Result |
| --- | --- | --- |
| `e44aa2b` | The synthetic truncated-frame fixture originally passed I3 with only one interval. | The checker now compares interval coverage with the measured duration. The fault replay catches the truncated log. |
| `0735594` | D14, O6 and O7 caught the main partner’s fields on 15 practice rows. | All 15 rows carry `Z.I.` and `0.50` in the instrumented smoke run. The original export is in `data/superseded/`. |

O20 and O21 were clarified after the first checker run to include the Space and fullscreen fields that jsPsych already exports. The original verdicts and the deliberate faults are preserved. [First run](verification/first_run.json) · [Fault replay](faults/README.md)

## Open evidence

For D8, the DEMO builds a shuffled schedule before the first trial and reads each main outcome from that schedule. The checker marks the file-only verdict UNDETERMINED because a CSV cannot show how an outcome was chosen. [DEMO source](experiment/experiment.js)

Q4 passes the source comparison: my supplied, verified code matches the committed source after normalizing line endings and the final newline. I wrote and reviewed this wording when I built the task. The available copy of the Word file cited earlier doesn’t reproduce its recorded hash, and a CSV can’t prove what each participant saw. [Wording check](verification/wording_review.md) The second tester’s purpose confusion needs review. The quiet repeat’s missing timestamp and clock mismatches remain open. The installed Windows edition is unknown. I tested held Space by hand during development, and the code has safeguards, but there's no separate automated Assignment 7 test. Other control edge cases and the original research plugin version still need checking. [Peer-review responses](spec.md) · [Review notes](reviews/response_draft.md)
