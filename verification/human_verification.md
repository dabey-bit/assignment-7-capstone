# First tester verification

I asked this tester to complete the task for Assignment 7. The demographic answers were generic test answers. I first checked the original privately, then supplied an edited copy for the assignment. [Reviewed CSV](../data/tester_01_reviewed.csv)

| What I checked | What the export showed |
| --- | --- |
| Completion | 375 screen rows, starting with preload and ending with the debrief. The fullscreen and preload rows reported success. |
| Trial design | Four practice trials and 80 main trials across eight sections. There were 56 main help outcomes, seven in each section. The order checks passed for the trials, 16 main memory checks, four attention checks, seven breaks, and eight final ratings. |
| Responses | The checker found the required responses, valid slider values, Space responses, and survey objects. All 26 typing screens logged 20 entries. Rating copies, prediction errors, and memory and comprehension scoring passed. |
| Output structure | Trial indices and elapsed times passed. The 15 practice rows carried the main partner’s initials and help rate. That is the same export issue seen in the original DEMO. D14, O6, and O7 failed. The later DEMO export verified the fix. |
| Timing | The file contains 230 reaction times, 132 first-move times, 17 memory reaction times, and an elapsed time on every row. All 84 outcome reaction times met the 300 ms minimum. The export lacks onset and offset timestamps, frame logs, refresh calibration, and window dimensions. Fixation duration, response-clock agreement, and late frames are UNDETERMINED for this session. |

**Checker totals** — 91 PASS, 3 FAIL, 6 PILOT, and 15 UNDETERMINED. The FAIL properties are D14, O6, and O7. The PILOT properties are Q3, Q5, Q7, Q12, Q15, and Q21. The UNDETERMINED properties are D8, Q4, Q9, O64–O68, O70–O71, and I1–I5.

## Reviewed copy

The latest supplied revision removes `sona_id`, `run_id`, and `ip`. The review copy also blanks `referer` and `recorded_at`. All other supplied values are preserved, including Excel’s uppercase booleans. The checker now accepts either boolean case.

The reviewed copy gives **89 PASS, 5 FAIL, 6 PILOT, and 15 UNDETERMINED**. D14, O6, and O7 are the earlier practice metadata issue. D16 and O1 fail because the identifying column was removed for sharing. This is the same session as the original private check. [Reviewed-copy results](tester_01_checks.json)

The participant had not read the spec. I gave them the link and asked them to complete the task. They reported that the instructions made sense and the simple layout helped, although the task and instructions felt long. These comments support the naive pilot requirement. The specific control tests listed in the checker remain open. [Pilot notes](pilot_notes.md)

I checked the available private file for ID consistency. It has one ID and one run ID throughout. I only checked this one pilot file, so I can’t check for duplicate sessions across files yet.

I compared the current CSV with the copy in commit `7386d96`; they are identical. I found no ID or IP column, email address, or SONA reference, and the referrer and recorded-at fields are blank. The file still contains browser and device details, generic demographics, task responses, and an emotion label, so it should be treated as pilot data rather than as anonymous in an absolute sense.
