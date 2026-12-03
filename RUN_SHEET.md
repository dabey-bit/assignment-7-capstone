# Assignment 7 test runs

These are the saved test runs and the links used for them. Each launch generates a new schedule. [DEMO dashboard](https://www.cognition.run/tasks/35614)

| Run | Setup | What it checks | Save as |
|---|---|---|---|
| Quiet | Close the other apps. [Feel/high Run link](https://opr4dhyhou.cognition.run/?condition=feel&help=high&run_label=quiet_01) | Fixation timing and frame intervals under light load. | `data/quiet_01_quiet.csv` |
| Human quiet repeat | Second tester used Edge on Windows with other apps closed. The browser measured an estimated 119.05 Hz. [Repeat link](https://opr4dhyhou.cognition.run/?condition=feel&help=high&run_label=quiet_02) | Human responses and browser timing. | `data/quiet_02.csv` |
| Muted video | Use the same computer, display, and browser. Play a muted video in another tab or window and keep the task visible. [Feel/high Run link](https://opr4dhyhou.cognition.run/?condition=feel&help=high&run_label=video_02) | Timing under browser load. | `data/video_02_muted.csv` |
| First human pilot | Tester hadn’t read the spec. Completed high help and tried low help without finishing. | Instructions made sense and the layout was simple. The task felt long and low-help typing felt effortful. | [Reviewed export](data/tester_01_reviewed.csv) and [pilot notes](verification/pilot_notes.md) |

For each run, note the browser version, OS, display refresh rate, and any differences from the lab setup. On Windows, see **Settings → System → Display → Advanced display**. Use generic test answers and leave the SONA ID empty.

After each timing run, download the **Finished** CSV using the filename above. The first tester’s review copy has privacy edits, and its original stays outside the repo. [Control checks still to observe](verification/README.md)

Run the checker with the new CSV after each export. Once both timing runs are saved, use these commands from the project folder.

```sh
python -B -X utf8 check_a7.py data/quiet_01_quiet.csv data/video_02_muted.csv --run-kind test --json verification/timing_checks.json
python -B -X utf8 check_a7.py data/quiet_02.csv --run-kind test --json verification/quiet_repeat_checks.json
python -B -X utf8 analyze_a7.py
```

Keep each original timing export and note any failed checks. Check the first tester’s edited copy in research mode because that session used random assignment.
