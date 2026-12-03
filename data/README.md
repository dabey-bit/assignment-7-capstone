# DEMO test runs

These are original Cognition.run DEMO exports for Assignment 7. Predictions were saved in `bdbea98` before testing. IP address, SONA ID, and referrer are empty.

| File | Cognition.run status | What it contains |
|---|---|---|
| [tester_01_reviewed.csv](tester_01_reviewed.csv) | Completed high-help session | User removed the ID and IP columns. Referrer and recorded-at values are blanked in the review copy. Generic answers are approved for the repo. |
| [quiet_02.csv](quiet_02.csv) | Run #11, finished | Second tester’s Feel/high-help run in Edge. Other apps were closed. Generic test answers are approved for the repo. |
| [quiet_01_quiet.csv](quiet_01_quiet.csv) | Run #8, finished | Automated Feel/high-help run without added video. Other app windows were open. |
| [video_02_muted.csv](video_02_muted.csv) | Run #9, finished | Automated Feel/high-help run with verified muted playback in a separate tab. |
| [demo_instrumented_03.csv](demo_instrumented_03.csv) | Run #3, finished | Scripted Feel/high-help test of `5e46ef2`. All 80 main trials and the debrief are present. |
| [superseded/demo_baseline_02.csv](superseded/demo_baseline_02.csv) | Run #2, finished | Scripted Feel/high-help baseline for `f5b526b` and the first checker run. The 15 practice rows carry the main partner's name and rate. |
| [incomplete/demo_baseline_01.csv](incomplete/demo_baseline_01.csv) | Run #1, timed out | Initial attempt stopped during instructions and exported seven rows. |

The automated runs used the task’s controls in Chromium 152.0.7977.169 on Windows. The DEMO served jsPsych 8.2.3, with plugin versions 2.1.0 for Fullscreen, HTML Keyboard Response, HTML Slider Response and Preload, and 2.2.1 for Survey Multi Choice.

Run #3 recorded `Z.I.` and `0.50` on all 15 practice rows. It measured 60 startup intervals, estimated 59.88 Hz, and recorded a 1439 × 852 CSS-pixel window at the start of the main task. All 225 response timestamps agreed with their reaction times within a refresh period. The checker found 11 fixation durations outside the Q9 tolerance and zero individual frame intervals above the late-frame threshold. [Checker results](../verification/timing_smoke.json)

The DEMO CSVs are original exports. `tester_01_reviewed.csv` is a privacy-edited copy. The supplied originals stay outside the repo. Run #11 passed completion and structure checks but failed Q9, O65 and I2. Its browser measured an estimated 119.05 Hz. [Timing audit](../verification/timing_audit.md) · [First tester’s checks](../verification/human_verification.md)
