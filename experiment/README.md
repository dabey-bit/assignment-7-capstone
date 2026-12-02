# Cognition.run classroom source

This is the editable export for my Feel vs. Not Feel task. `experiment.js` runs the task and generates the schedule. The folder also has the stylesheet and six preloaded images.

I use a separate DEMO for Assignment 7. The debrief keeps the original wording and its embedded survey QR. The live SONA credit redirect is disabled.

To recreate the DEMO, choose jsPsych 8.2 in Cognition.run, paste in `experiment.js`, and add `libraries/feel_vs_notfeel_styles.css` as the stylesheet. Upload the six files in `stimuli/` with their existing names. The DEMO served jsPsych 8.2.3 in both scripted runs. [Plugin versions and exports](../data/README.md)

## Browser timing

The task samples 60 animation-frame intervals at startup. It leaves the refresh estimate empty if sampling takes more than five seconds. Keep the task tab visible during the run.

The first animation-frame callback gives `onset_ms`. The submitting key or click gives `response_ms`. Each main expectation row carries the preceding fixation’s offset and frame intervals. The checker joins the rows by trial number. These are browser estimates. Physical display timing would need hardware.
