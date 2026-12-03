# Assignment 7 presentation outline

## My research question and task (2 minutes)

I developed this task to look at value learning and emotion. Participants receive Feel or Not Feel instructions and either high or low help. I’ll walk through a trial, then show where the emotion ratings, typing, and memory and attention checks appear. [Specification](spec.md)

## My specification and checks (3 minutes)

I’ll use D6 and D9/D11 to show how I specified the help count and the positions of the memory and attention checks. I used Codex to build a checker and test it with deliberate faults.

The first export carried the main partner’s metadata on practice rows. D14, O6, and O7 caught that problem, and run #3 checked the corrected values. The first I3 check missed a synthetic truncated-frame fault; the revised check compares the interval total with fixation duration. [First-run notes](verification/README.md) · [Fault replay](faults/README.md)

## Timing and what the results mean (3 minutes)

I’ll show the fixation durations and late callbacks from the quiet and muted-video runs. The target was 1250 ms, with a one-refresh tolerance. The setups used different browsers and response methods, so I can’t attribute differences to video alone. I’ll distinguish software event clocks, configured delays, and physical timing, which needs hardware. [Timing audit](verification/timing_audit.md)

## Review and remaining questions (3–4 minutes)

I kept the existing reload and held-Space behavior because I have already collected data. Reload can redraw the assignment. For held Space, the task already has safeguards and I tested it by hand during development; I didn’t add a separate automated test in Assignment 7. I’ll explain a peer-review comment and the decision recorded in my spec.

One tester said the instructions made sense and the layout was simple, but the task felt long; they also found the low-help typing effortful during an incomplete trial. A second tester liked the layout but was unsure of the task’s purpose and sometimes struggled to remember two trials back. [Pilot notes](verification/pilot_notes.md)

Q4 passes the source comparison against the wording I wrote and reviewed when I built the task. A CSV alone still can’t show the wording a participant saw, so the CSV check stays UNDETERMINED. I’ll also explain the missing response timestamp, five timing mismatches, and the physical measurements that remain open. [Verification matrix](verification/verification_matrix.md)

Allow time for questions.
