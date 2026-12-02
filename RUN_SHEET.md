# Assignment 7 test runs

I’ll use the DEMO’s Run links for the timing tests and human pilot. Each launch generates a new schedule. [DEMO dashboard](https://www.cognition.run/tasks/35614)

| Run | Setup | What it checks | Save as |
|---|---|---|---|
| Quiet | Close the other apps. [Feel/high Run link](https://opr4dhyhou.cognition.run/?condition=feel&help=high&run_label=quiet_01) | Fixation timing and frame intervals under light load. | `data/quiet_01.csv` |
| Muted video | Use the same computer, display, and browser. Play a muted video in another tab or window and keep the task visible. [Feel/high Run link](https://opr4dhyhou.cognition.run/?condition=feel&help=high&run_label=video_02) | Timing under browser load. | `data/video_02.csv` |
| Human pilot | Ask someone who hasn’t read the spec to finish without coaching. [Not Feel/low Run link](https://opr4dhyhou.cognition.run/?condition=notfeel&help=low&run_label=pilot_03) | Whether the instructions and controls make sense on first use. | `data/pilot_03.csv` |

For each run, note the browser version, OS, display refresh rate, and any differences from the lab setup. On Windows, see **Settings → System → Display → Advanced display**. Use generic test answers and leave the SONA ID empty.

After the debrief, download the **Finished** run using the filename above. The CSV includes the timing logs. For the pilot, note where the tester got confused, what they tried, and what happened. Add the property ID when it fits. [Pilot checklist](verification/README.md)

Run the checker from the project folder with the new CSV after each export. Once all three are saved, get a combined report with this command.

```sh
python -B -X utf8 check_a7.py data/quiet_01.csv data/video_02.csv data/pilot_03.csv --run-kind test --json verification/human_run_checks.json
```

Keep the first export from each attempt. Record late frames and any failed checks before deciding whether to repeat the run.
