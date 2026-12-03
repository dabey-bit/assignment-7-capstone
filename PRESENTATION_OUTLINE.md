# Assignment 7 presentation outline

## 1 minute · Question and task

Explain the Feel vs. Not Feel instruction and high vs. low help rates. Walk through one trial from the inter-trial screen to the outcome. Point out where emotion ratings, typing, and the memory or attention checks appear. [Specification](spec.md)

## 3 minutes · Properties and fixes

- Show D6 and D9/D11 on the output. The checker verifies the help count and positions of the memory and attention checks.
- Show D14, O6, and O7 as the check-caught failure. The first export carried the main partner’s metadata on practice rows. Run #3 verified the corrected values. The private human export showed the same earlier metadata issue.
- Show the truncated-frame fixture as the missed failure. It was synthetic. The first I3 check accepted one interval with a correct late count. The revised check compares the interval total with fixation duration. [First-run notes](verification/README.md) · [Fault replay](faults/README.md)

## 4 minutes · Timing

Show the measured fixation durations and late callback counts for the two timing runs. Explain the 1250 ms timer, one-refresh tolerance, and how the checker joins fixation to expectation. State the verified video playback and the limitation on the quiet setup. Cover the three evidence bins, including the software event clocks, source-configured delays, and physical timing that would need hardware. [Timing audit](verification/timing_audit.md)

## 2–3 minutes · Review and limits

Use one received peer-review comment and the final recorded decision from the spec. The naive tester found the instructions understandable and the layout simple, but the task felt long. The same tester tried low help without completing it and found the repeated typing effortful. Explain which control tests, wording checks, and hardware measurements remain open. [Pilot notes](verification/pilot_notes.md) · [Verification matrix](verification/verification_matrix.md)

The second tester liked the layout but found the task’s purpose unclear and the two-trials-back questions difficult at times. Discuss the goal-clarity concern and what evidence would show whether the memory question was misunderstood.

Allow about 5 minutes for questions.
