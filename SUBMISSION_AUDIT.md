# Submission audit

| Item | Status | Evidence |
| --- | --- | --- |
| Spec and history | Draft complete | `spec-v1` points to `4138198`. The five received-review responses are in the revision log. The latest spec edits need a `spec-change:` commit after approval. |
| Peer reviews | Complete | [Received review](reviews/received.md) and [my review](reviews/written_for_partner.md). |
| Experiment source | Complete for DEMO | [JavaScript, stylesheet, and images](experiment/README.md). The classroom copy disables the live SONA credit redirect. |
| Checker and faults | Complete | 20 tests pass. All 79 fault files are caught. The first-run results are preserved in `verification/`. |
| Runs and pilot | Complete with limits | Original DEMO exports and the approved, privacy-edited first tester file are in `data/`. Both testers’ feedback is in [pilot notes](verification/pilot_notes.md). The quiet and video runs used different browsers and response methods. |
| Timing and report | Incomplete | [Report](a7_report.md), [matrix](verification/verification_matrix.md), and [timing audit](verification/timing_audit.md) record the results. Q9, O65, and I2 failed for the human quiet run. |
| Manual checks | Open | I tested held Space by hand during development, and the code has safeguards, but there's no separate automated Assignment 7 test. Other control edge cases and the research build’s jsPsych version still need direct verification. Q4 passes the source comparison; the old Word file’s recorded hash couldn’t be reproduced, and CSVs cannot prove what was displayed. |
| Research duplicates | Open | One private pilot session was checked. Its ID and run ID were consistent within the file. Checking for duplicate sessions needs the other research exports, kept private. |
| Presentation and package | Draft | [Outline](PRESENTATION_OUTLINE.md). The ZIP and final tag still need to be prepared and checked after approval. |

The brief gives December 4 and December 8 as presentation dates. Check Canvas for the date and whether it asks for the GitHub link, ZIP, or both.
