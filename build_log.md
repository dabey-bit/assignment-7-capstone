# Assignment 7 build log

## November 13, 2026

I froze my first spec at `spec-v1` (`4138198`). I then confirmed the study details in Q21 and cleaned up the revision log in `6cfaa0b` and `f93c9fb`.

## December 1, 2026

- **Set up the DEMO.** `f5b526b` saves the JavaScript, CSS, and six images with live SONA credit disabled for the DEMO. We pulled the wording from the code in `df143b9` and trimmed the opening note in `31af690`. I still need to confirm the Word file cited in Q4. [DEMO files](experiment/README.md)
- **Saved the first runs.** `bdbea98` records the predictions before testing. The first attempt stopped during instructions. The scripted Feel/high-help run reached the debrief after all 80 main trials. IP storage was off, and both exports are in `5fdd1a4`. [Run notes](data/README.md)
- **Checked the first export.** `df454aa` preserves five failures. Practice rows carry the main partner’s details, and jsPsych logs Space responses and fullscreen reaction time on rows the spec leaves out. [First-run results](verification/README.md)
- **Tried deliberate faults.** `fd720bd` saves 76 faults built from a synthetic copy of the DEMO data. I3 missed a fixation log with only one frame interval. In `e44aa2b`, we added a check that the intervals cover the recorded duration within one refresh period. The replay then caught every planned fault across all 106 checks that can pass. [Fault results](faults/README.md)

## December 2, 2026

- Fixed the practice metadata in `0735594` and updated O20 and O21 in `4821f48`. Run #3 verified the practice fields and the browser timing hooks in `5e46ef2`. [Run notes](data/README.md)
- Checked an earlier human export privately. It completed all 80 main trials and showed the same practice metadata issue. I kept the aggregate summary. [Human verification](verification/human_verification.md)
- Saved the quiet-labeled and muted-video DEMO exports. The host had other apps open for the quiet run, and playback was verified for the video run. The existing `pilot_03` export also reached the debrief. [Timing audit](verification/timing_audit.md)
- Confirmed that the participant in the uploaded high-help run had not read the spec. They found the instructions clear and the layout simple, but the task felt long. The same participant tried low help without completing it and found the repeated typing effortful. [Pilot notes](verification/pilot_notes.md)
- Downloaded the second tester’s completed `quiet_02` run. They used Edge 158.0.0.0 with other apps closed. The browser measured an estimated 119.05 Hz. Q9, O65 and I2 failed. [Run checks](verification/quiet_repeat_checks.json)
- Added their feedback. They liked the layout but found the purpose unclear and sometimes struggled with memory questions. They hadn’t read the spec. [Pilot notes](verification/pilot_notes.md)
- Prepared the first tester’s approved revision for the repo. Their latest file removes ID and IP columns. The review copy also blanks referrer and recorded-at values. The checker now accepts Excel’s uppercase booleans. The missing ID column is reported as a privacy-related schema failure.
- Reviewed the received comments and drafted responses in the spec. I kept the task’s reload and Space behavior. The quiet repeat’s reaction times are present, while one event timestamp is missing and five intervals exceed the checker tolerance. The approved Q4 Word file and held-Space transition still need checking. [Review notes](reviews/response_draft.md)

## AI use to date

I developed the original experiment on Cognition.run and wrote the specification myself, including much of the writing, proofreading, and verification. I also extracted the experimental wording from the code. I used Codex through T3 Code (Sol 6.2) to help run the DEMO on Cognition.run, automate test responses, generate checkers and synthetic fault files, assist with documentation, and commit changes to GitHub. Codex also helped correct the I3 checker after fault testing. I manually reviewed and verified the outputs against my specification. The DEMO CSVs are original exports, the fault-file timing values are synthetic, and both human testers’ comments are recorded.

For the latest checks, I provided an earlier human pilot export and the participant’s feedback. Codex checked the file privately, ran through the DEMO for the timing tests, and helped review the results, spec, and documentation. It prepared the timing audit, matrix, and pilot notes. I used Codex to make Git commits because it was easier while I was working on other things. The separate `pilot_03` export has yet to be linked to these observations.
