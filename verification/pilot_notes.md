# Human pilot notes

## First tester

I gave the participant the link and asked them to run through it. They hadn’t read the spec. I supplied an edited copy of their completed run for the assignment. Their completed session is high help. [Verification summary](human_verification.md)

These are my summaries of their comments after the run.

| Feedback | Relevant properties | What I take from it |
| --- | --- | --- |
| They had little confusion about the task. The instructions were long but made sense. | Q2, Q5, Q7 | The instructions were understandable to this tester. Their length contributed to the sense that the task dragged on. |
| The task felt drawn out. | D5, Q18 | Session length is a usability concern to mention in the report. |
| The simple layout made it easier to work through. | Q10, Q11, Q14 | The tester found the presentation manageable. Specific labels, timings, and input rules still need their own checks. |

I also took the same participant through the low-help condition. They said repeatedly typing into the box felt like a lot of work (D6, Q14). They did not complete that session. The completed export is high help, and the low-help comment comes from their partial walkthrough.

The CSV verifies completion. It can’t show early keys, held Space, pasting or blank answers. I tested held Space myself during development; the other inputs still need their listed tests.

## Second tester

I asked another person to run through the task. They said they didn’t really understand its point, liked the simple layout, and sometimes found it hard to remember what happened two trials back.

| Feedback | Relevant properties | What I take from it |
| --- | --- | --- |
| The point of the task was unclear. | Q2, Q4–Q6 | The goal explanation needs a closer look. This is feedback about the task’s purpose. We haven’t established which instruction page caused the confusion. |
| They liked the simple layout. | Q10, Q11 | The layout worked for this tester. The detailed display checks still apply. |
| Remembering two trials back was sometimes difficult. | D10, Q15 | The memory questions felt demanding. The comment alone doesn’t establish an error in the question or its scoring. |

The second tester hadn’t read the spec. They used Edge 158.0.0.0 on Windows with other apps closed. Their original `quiet_02` CSV has all 80 trials and ends at the debrief. The browser measured an estimated 119.05 Hz. The installed Windows edition is unknown. [Run checks](quiet_repeat_checks.json)

The demographic and free-text answers were generic test responses, approved for the repo. [Original test export](../data/quiet_02.csv)
