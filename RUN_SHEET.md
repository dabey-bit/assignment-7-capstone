# Assignment 7 test runs

Use the DEMO's data-collection link in a regular browser. Open it fresh for each run. The task makes a new schedule on each launch, with seven help outcomes per section in high help and three in low help. [DEMO dashboard](https://www.cognition.run/tasks/35614)

| Run | Setup | What it checks | Save as |
|---|---|---|---|
| Quiet | Close other apps and use the Feel/high link. | Fixation timing and frame intervals under light load. | `data/quiet_01.csv` |
| Muted video | Use the same computer, display, browser, and Feel/high link. Keep a muted video playing in a separate browser tab or window. Keep the experiment tab visible. | Timing under browser load. | `data/video_02.csv` |
| Human pilot | Ask someone who hasn't read the spec to use the Not Feel/low link. Let them read the instructions and finish without coaching. | Whether the instructions and controls make sense on first use. | `data/pilot_03.csv` |

- [Feel/high Run link](https://opr4dhyhou.cognition.run/?condition=feel&help=high)
- [Not Feel/low Run link](https://opr4dhyhou.cognition.run/?condition=notfeel&help=low)

For each run, record the browser and version, OS, display refresh rate, and how the setup differs from the intended lab hardware. On Windows, the refresh setting is under **Settings → System → Display → Advanced display**. Use generic test answers for demographics and free text. Leave the SONA ID empty.

After the debrief, find the run marked **Finished** in the dashboard. Download its CSV under the name above. The CSV includes the startup refresh samples, screen and response times, and frame intervals. In the pilot notes, record which instruction or control caused confusion, what the tester tried, and what happened next. Use the property IDs from the verification checklist where possible. [Pilot checklist](verification/README.md)

Run the checker from the project folder with the new CSV after each export. Once all three are saved, get a combined report with this command.

```sh
python -B -X utf8 check_a7.py data/quiet_01.csv data/video_02.csv data/pilot_03.csv --run-kind test --json verification/human_run_checks.json
```

Keep the first export from each attempt. Record late frames and any failed checks before deciding whether to repeat the run.
