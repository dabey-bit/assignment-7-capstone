# Responses to the received review

These are working responses based on the current DEMO source. The final decisions go in the spec’s revision log after review. [Received review](received.md)

| Comment | What I found | Proposed response |
| --- | --- | --- |
| D7, shuffle constraints | The code shuffles help and no-help trials within each section. It doesn’t reject long runs. | I’ll say the shuffle has no run-length filter. The task can stay as it is. |
| Q4, cover-story wording | The code says the partner is an earlier participant and asks people to form an impression. The available Word file has a different SHA-256 from Q4. A normalized check found 40 exact matches among 66 long prose lines sampled from the code transcript. Some overview lines didn’t match exactly. | I’ll use the transcript to describe the exported code and leave the approved-wording comparison UNDETERMINED. |
| Q14, typing entries | The box clears after each accepted entry, so the participant has to type another `1`. The handler doesn’t explicitly check `event.repeat`. | I added the clearing step to Q14 and kept the current handler. |
| D3/D16, refresh and reassignment | The page makes new condition and partner draws when it loads. It doesn’t save them for a reload. A refresh can restart a session with different assignments. | I’d keep the build and privately check for repeated IDs and multiple files before deciding how to handle affected data. We don’t yet know whether this happened. |
| Q13/I4, held Space | The DEMO’s jsPsych 8.2.3 keyboard plugin uses a 300 ms minimum and `allow_held_key: false`. It tracks a key until release. The separate timing hook captures Space keydowns, including ineligible ones. | I’d keep the task behavior and test the held-key transition. Check the timing hook separately. The human quiet run had one missing response timestamp and five other clock disagreements, so those timing checks failed. |

The first checker found the practice-partner export error. The instrumented quiet repeat also has one missing response timestamp and five other clock mismatches. Those findings remain in the report while the timing hooks and test conditions are reviewed.

For I4, jsPsych’s slider plugin starts its `performance.now()` timer during setup and stops it on the button click triggered by Space. The task uses `performance.now()` for the first slider movement and memory click. The keyboard plugin uses its performance-clock listener. These origins differ slightly from the first animation-frame callback used for `onset_ms`, so the agreement check needs the recorded tolerance and any failures reported.

The plugin review describes the DEMO version. The jsPsych version in the original research project has not been confirmed. No existing participant data were changed during this review.

One private pilot export was checked. It has one ID and one run ID throughout. A cross-file duplicate check still needs the other private research exports.
