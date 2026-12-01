# Cognition.run classroom source

This directory contains the editable export for the Feel vs. Not Feel Value-Learning Task. `experiment.js` defines the jsPsych timeline, assigns conditions, and generates each session's outcome schedule. The export includes the custom stylesheet and the six images the timeline preloads.

The source was copied from the research project export. The classroom copy omits the SONA credit redirect and its token. The debriefing still contains the original research wording about credit. Keep classroom tests out of the live SONA recruitment flow. The HRPP survey QR used by the debriefing is already embedded in the script.

To set up a separate classroom project on Cognition.run, use `experiment.js` as the experiment code, add `libraries/feel_vs_notfeel_styles.css` as the custom stylesheet, and upload each file in `stimuli/` under its existing filename. The experiment references files by basename. Match the research project's jsPsych and plugin versions before collecting classroom runs. The export references the core `initJsPsych` API and the Fullscreen, HTML Keyboard Response, HTML Slider Response, Preload, and Survey Multi Choice plugins. The export does not identify the configured versions, which still need to be recorded from the project settings.

The DEMO was set up with Cognition.run's jsPsych 8.2 option, which served jsPsych 8.2.3. A scripted Run-mode baseline reached the debrief and exported all 80 main trials. See [the run notes](../data/README.md) for the export, plugin versions, and what still needs a human or timing run.
