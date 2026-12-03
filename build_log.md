# Assignment 7 build log

## November 13, 2026

I froze my first spec at `spec-v1` (`4138198`). I then confirmed the study details in Q21 and cleaned up the revision log in `6cfaa0b` and `f93c9fb`.

## December 1, 2026

- **Set up the DEMO.** `f5b526b` saves the JavaScript, CSS, and six images with live SONA credit disabled for the DEMO. We pulled the wording from the code in `df143b9` and trimmed the opening note in `31af690`. The Word file originally cited in Q4 was not verified. [DEMO files](experiment/README.md)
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
- Reviewed the received comments and drafted responses in the spec. I kept the task’s reload and Space behavior. The quiet repeat’s reaction times are present, while one event timestamp is missing and five intervals exceed the checker tolerance. The original Q4 Word reference and held-Space transition still needed checking. [Review notes](reviews/response_draft.md)

## December 3, 2026

- Compared my newly supplied wording source with the committed experiment. They match after normalizing line endings and the final newline. I updated Q4 to use my confirmed code as the reference; I have not verified the earlier Word document.

## AI use

I developed the original experiment on Cognition.run and wrote the initial experimental specification myself. I also extracted the experimental wording directly from the code and completed much of the initial writing and editing. Throughout the assignment, I spent considerable time reviewing, proofreading, and checking the work against my specification. I went through the experimental outputs, reviewed the verification results, and made the final decisions about how to address the issues identified during testing and peer review.

I used Codex through T3 Code (Sol 6.2) to help automate the more technical and repetitive parts of the assignment. This included running DEMO tests, automating test responses, developing and correcting the verification checker, generating synthetic fault files, and testing whether the checker could detect errors. Codex also helped troubleshoot issues, including the I3 timing check, and analyze the timing results.

For the written components, I used Codex to help with the verification matrix, timing audit, pilot notes, reports, and supporting documentation. I spent a considerable amount of time working through these materials, reviewing and editing them, checking results, and making sure everything matched my experiment and specification. I also made all the final decisions on the peer-review feedback, including keeping the existing reload and held-Space behavior since the experiment had already collected data. For the Q4 wording issue, I went back to my original verified code and used it to check the instructions.

I used Codex to help manage my GitHub repository, including organizing the assignment files, creating commits, pushing the work to GitHub, and preparing the final submission. I reviewed the proposed changes and approved the Git operations. This was done to help me save time.

Overall, AI helped with coding, automation, verification, and documentation. However, I remained actively involved throughout the process, reviewing the work, checking the evidence, making corrections, and making the final decisions about the experiment and the project.
