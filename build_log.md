# Assignment 7 build log

## November 13, 2026

I froze my first spec at `spec-v1` (`4138198`). I then confirmed the study details in Q21 and cleaned up the revision log in `6cfaa0b` and `f93c9fb`.

## December 1, 2026

- **Set up the DEMO.** `f5b526b` saves the JavaScript, CSS, and six images with live SONA credit disabled for the DEMO. We pulled the wording from the code in `df143b9` and trimmed the opening note in `31af690`. I still need to confirm the Word file cited in Q4. [DEMO files](experiment/README.md)
- **Saved the first runs.** `bdbea98` records the predictions before testing. The first attempt stopped during instructions. The scripted Feel/high-help run reached the debrief after all 80 main trials. IP storage was off, and both exports are in `5fdd1a4`. [Run notes](data/README.md)
- **Checked the first export.** `df454aa` preserves five failures. Practice rows carry the main partner’s details, and jsPsych logs Space responses and fullscreen reaction time on rows the spec leaves out. [First-run results](verification/README.md)
- **Tried deliberate faults.** `fd720bd` saves 76 faults built from a synthetic copy of the DEMO data. I3 missed a fixation log with only one frame interval. In `e44aa2b`, we added a check that the intervals cover the recorded duration within one refresh period. The replay then caught every planned fault across all 106 checks that can pass. [Fault results](faults/README.md)

I’d fix the export discrepancies and add timing logs next. After that, I need the quiet run, muted-video run, and human pilot.

## AI use to date

I developed the original experiment on Cognition.run and wrote the specification myself, including much of the writing, proofreading, and verification. I also extracted the experimental wording from the code. I used Codex through T3 Code (Sol 6.2) to help run the DEMO on Cognition.run, automate test responses, generate checkers and synthetic fault files, assist with documentation, and commit changes to GitHub. Codex also helped correct the I3 checker after fault testing. I manually reviewed and verified the outputs against my specification. The DEMO CSVs are original exports, the fault-file timing values are synthetic, and the human pilot is still pending.