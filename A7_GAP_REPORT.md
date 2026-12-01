# Assignment 7 gap report

I have the spec and editable Cognition.run export for one session of the Feel vs. Not Feel task. The `spec-v1` tag points to `4138198`, the first spec commit. A source check built all four condition combinations with 80 main trials and the expected number of help trials in each section. I still need a full run in Cognition.run.

| Assignment item | Status | What I found and what comes next |
|---|---|---|
| Spec and Git history | Complete | `spec.md` has the D/Q/O/I properties and links them to the Methods. The original tag and the two later `spec-change:` commits are in Git. |
| Peer review | Incomplete | My review for Sepideh has six entries with two possible builds and a suggested clarification for each. The review I received raises five issues. I still need to log a decision on each one, especially assignment after a reload and whether holding Space can skip the outcome. |
| Editable build and materials | Incomplete | The local source snapshot, `f5b526b`, includes the JavaScript, CSS, and six stimuli. The classroom copy has the live credit redirect removed. The task generates its schedule at runtime. I found a copy of `Experiment Wording.docx`, and its hash differs from the one in Q4. I still need to confirm the approved copy and the jsPsych and plugin versions. |
| Checker and fault files | Missing | I can use the A6 checker as a model. For A7, I need to check this task's own export, save the first checker results, then make a fault file for every check that can pass. |
| Timing | Incomplete | The inter-trial screen is set to 1250 ms. The export records response times. I still need to log screen and response timestamps on a common clock and record frame intervals. These measurements will show browser timing. Physical display timing would need hardware. |
| Classroom runs and final report | Blocked | I need to commit predictions first, then do the quiet and muted-video runs and have someone who hasn't read the spec try the task. The timing report and verification matrix depend on those results. |
| Submission | Incomplete | I still need the official handout to confirm point values and the presentation date. The brief mentions both December 4 and December 8. I'll prepare the GitHub link and a ZIP with `.git` and check Canvas for what to submit. |

I'd start by confirming the Cognition.run versions and the wording file. Then I can finish the review responses, build the checker, and get the classroom copy ready to test.
