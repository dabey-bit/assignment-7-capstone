# Assignment 7 predictions

These predictions were recorded before the first Run-mode test of **Value Learning and Emotion Study DEMO**. The starting build is the Cognition.run export in commit `f5b526b`, with the live SONA credit redirect removed. The test link will omit `sona_id`.

| What I'll check | What I expect in the baseline run |
|---|---|
| Assignment and trial counts | With valid `condition` and `help` URL overrides, the export should show the chosen conditions and `assignment_source=url_override`. There should be 80 main expectation rows across eight sections. With high help, each section should have seven help outcomes. With low help, it should have three. |
| Practice and probe trials | Practice should have four trials with help outcomes of 1, 0, 1, and 0. The main task should have two emotion ratings on every fifth trial and a typing screen after each no-help outcome. |
| Memory and attention | The main task should have 16 memory checks and four attention checks. Memory answers should be scored against the outcome on the trial before the one just finished. The attention slider should submit only at its far-right value. |
| Output relationships | Outcome rows should include the expectation and prediction error. The error should equal the outcome multiplied by 100 minus the expectation. The first main trial starts a new history, so the previous-trial fields should be empty. |
| Timing | The inter-trial timer is set to 1250 ms, and the outcome has a 300 ms minimum response time in the jsPsych initialization. I expect ordinary response times in the export. This build has no frame intervals or same-clock onset and response fields, so display duration and onset-to-response agreement will be UNDETERMINED. |
| What I'll watch in the browser | The images and custom layout should load, the typing box should clear after each accepted entry, and the debrief should finish the task without sending the tester to SONA. I'll check separately whether holding Space can carry over between screens. |

The first completed export will be a baseline test. The quiet and muted-video timing runs need the instrumented build.
