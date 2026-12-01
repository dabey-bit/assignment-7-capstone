# DEMO test runs

The DEMO runs use the Cognition.run classroom build in `f5b526b`. Predictions were committed in `bdbea98` before testing. These are assignment test records with scripted or preliminary browser activity. The export fields for IP address, SONA ID, and referrer are empty.

| File | Cognition.run status | What it contains |
|---|---|---|
| [demo_baseline_02.csv](demo_baseline_02.csv) | Run #2, Finished | Scripted Feel / high-help Run-mode test. The export has 375 rows, 80 main trials, and a final debrief row. Each section has seven help outcomes. |
| [incomplete/demo_baseline_01.csv](incomplete/demo_baseline_01.csv) | Run #1, In progress | Initial start of the Run link. The attempt stopped during the instructions and exported seven rows. |

Both CSVs are byte-for-byte Cognition.run exports. For run #2, the browser driver used the task's controls to advance screens and submit test answers, including 20 typing entries where required. The responses are scripted and carry no evidence about how a person understood the task. The recorded browser was Chromium 152.0.7977.169 in T3 on Windows. The display refresh rate was unmeasured.

The DEMO served jsPsych 8.2.3. The export reports version 2.1.0 for Fullscreen, HTML Keyboard Response, HTML Slider Response, and Preload, and version 2.2.1 for Survey Multi Choice. The baseline build lacks the onset and frame interval logs needed for the quiet and muted-video timing runs.
