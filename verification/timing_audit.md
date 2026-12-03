# Timing audit

The inter-trial timer is 1250 ms, about 75 frames at 60 Hz. I measure from fixation onset to expectation onset. The tolerance is one sampled refresh interval. A late callback interval exceeds 1.5 refresh periods.

| Run | Fixations measured | Refresh estimate | Median | IQR | Min–max | Outside tolerance | Late intervals |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline (pre-instrumentation export) | — | — | — | — | — | — | — |
| Timing smoke | 80 | 59.88 Hz | 1266.285 ms | 0.651 ms | 1249.300–1283.392 ms | 11 | 0 |
| Quiet | 80 | 60.24 Hz | 1266.323 ms | 16.612 ms | 1249.400–1267.800 ms | 25 | 1 |
| Muted video | 80 | 59.88 Hz | 1266.249 ms | 16.346 ms | 1249.202–1267.584 ms | 12 | 0 |
| Human quiet repeat | 80 | 119.05 Hz | 1259.164 ms | 8.775 ms | 1246.800–1273.900 ms | 44 | 1 |
| First tester (edited) (pre-instrumentation export) | — | — | — | — | — | — | — |
| DEMO pilot (aggregate) | 80 | — | 1250.343 ms | 16.874 ms | 1248.902–1267.634 ms | 17 | 0 |

- **Timing smoke.** Outside tolerance: trial 3 (1283.392 ms), trial 12 (1267.034 ms), trial 19 (1267.000 ms), trial 20 (1266.726 ms), trial 31 (1266.786 ms), trial 42 (1266.826 ms), trial 61 (1266.786 ms), trial 64 (1266.800 ms), trial 72 (1267.392 ms), trial 73 (1266.900 ms), trial 79 (1266.742 ms). Late-interval trials: none.
- **Quiet.** Outside tolerance: trial 3 (1266.902 ms), trial 7 (1267.346 ms), trial 10 (1266.646 ms), trial 11 (1266.600 ms), trial 15 (1266.946 ms), trial 18 (1266.946 ms), trial 19 (1266.700 ms), trial 21 (1267.388 ms), trial 22 (1266.646 ms), trial 23 (1266.600 ms), trial 30 (1266.946 ms), trial 33 (1266.746 ms), trial 42 (1267.300 ms), trial 46 (1266.600 ms), trial 49 (1266.600 ms), trial 51 (1266.652 ms), trial 52 (1266.700 ms), trial 58 (1266.600 ms), trial 59 (1266.700 ms), trial 62 (1267.234 ms), trial 65 (1267.800 ms), trial 69 (1266.646 ms), trial 71 (1266.998 ms), trial 75 (1266.700 ms), trial 77 (1266.700 ms). Late-interval trials: trial 80 (1).
  The checker flagged 5 duration estimates within 0.000001 ms of the tolerance boundary. The counts above retain the checker’s full-precision comparison.
- **Muted video.** Outside tolerance: trial 10 (1266.900 ms), trial 13 (1266.900 ms), trial 18 (1266.846 ms), trial 31 (1267.584 ms), trial 37 (1267.000 ms), trial 40 (1267.346 ms), trial 46 (1266.700 ms), trial 58 (1266.800 ms), trial 66 (1267.000 ms), trial 69 (1266.800 ms), trial 72 (1266.900 ms), trial 77 (1266.900 ms). Late-interval trials: none.
  The checker flagged 1 duration estimate within 0.000001 ms of the tolerance boundary. The counts above retain the checker’s full-precision comparison.
- **Human quiet repeat.** Outside tolerance: trial 1 (1273.900 ms), trial 5 (1266.300 ms), trial 6 (1264.400 ms), trial 8 (1264.400 ms), trial 11 (1264.300 ms), trial 14 (1258.400 ms), trial 15 (1265.800 ms), trial 19 (1264.700 ms), trial 21 (1263.900 ms), trial 22 (1264.310 ms), trial 23 (1262.018 ms), trial 26 (1263.800 ms), trial 27 (1264.800 ms), trial 28 (1258.700 ms), trial 29 (1266.300 ms), trial 31 (1273.300 ms), trial 35 (1266.500 ms), trial 36 (1264.100 ms), trial 37 (1264.300 ms), trial 38 (1258.500 ms), trial 39 (1264.600 ms), trial 41 (1263.900 ms), trial 42 (1265.900 ms), trial 45 (1266.500 ms), trial 46 (1264.400 ms), trial 47 (1265.000 ms), trial 49 (1264.600 ms), trial 52 (1259.294 ms), trial 53 (1266.900 ms), trial 54 (1265.300 ms), trial 55 (1265.700 ms), trial 58 (1259.842 ms), trial 61 (1259.034 ms), trial 62 (1266.854 ms), trial 64 (1264.800 ms), trial 66 (1264.100 ms), trial 67 (1264.400 ms), trial 68 (1266.200 ms), trial 69 (1266.200 ms), trial 72 (1265.900 ms), trial 73 (1264.800 ms), trial 75 (1266.400 ms), trial 76 (1264.800 ms), trial 77 (1265.100 ms). Late-interval trials: trial 40 (1).
  The checker flagged 1 duration estimate within 0.000001 ms of the tolerance boundary. The counts above retain the checker’s full-precision comparison.

## Quiet and muted-video conditions

Both runs used Chromium 152.0.7977.169 in T3 on Windows 11 Home. The host reported a 60 Hz display setting, and both exports recorded a 1439 by 852 CSS-pixel window. The timing estimates use each run's measured refresh period. The lab machine setup was unavailable for comparison.

- **Quiet.** The earlier quiet_01 export stopped at trial 34. Run #8 finished without deliberate video playback in the task browser. Other application windows were open at launch. The strict quiet condition was not met.
- **Muted video.** Run #9 finished with a looping video in a separate browser tab. The video was muted and unpaused at the sampled start, middle, and end. The cumulative video frame counter advanced from 188 to 6004 to 9127. Playback reported zero pause or stall events and brief waiting events as it looped. [Video source](https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4)
- **Human quiet repeat.** Run #11, labeled quiet_02, finished in Edge 158.0.0.0 on Windows with other apps closed. The second tester had not read the spec. The original export is verified and approved for the repo. The browser measured an estimated 119.05 Hz. The installed Windows edition is unknown.

The human quiet repeat estimated 119.05 Hz from startup callbacks. I use that measured interval for its timing checks.

That run has one missing response timestamp and five further onset-to-response differences outside the sampled interval. The five differences range from about 8.4 to 11.3 ms, against an 8.4 ms refresh interval. The saved reaction times are present. The CSV doesn’t show why the separate timestamp was missed or whether any delay occurred before the event handler. The slider and keyboard plugins start their timers during setup, while `onset_ms` comes from the first animation-frame callback. That difference in origins can contribute to disagreements, but the file cannot prove the cause of each one. The checker’s FAIL reflects the specified tolerance, and I’ve kept the original values. The human quiet run used Edge, while the automated video run used T3’s Chromium browser, so a comparison also includes browser and response-method differences.

The observed median difference (muted video minus quiet) was -0.074 ms. Other apps were open during the quiet-labeled run, so this is a descriptive comparison. [Timing comparison](timing_comparison.html)

## Timing claims and evidence

| Evidence bin | Claims |
| --- | --- |
| Verified from software timestamps | Q9’s estimated fixation duration where both timestamps exist. Q13’s 300 ms minimum in the submitted outcome RTs. O13 screen-end time, O21/O22/O25/O26/O43 recorded response timing, O64–O67 browser event clocks and refresh estimate, and O68 late callback count where logged. |
| Bounded but not verified | Q3’s 400 ms instruction gate, rejection of early outcome keys in Q13, Q13’s 1000 ms continue-prompt request, Q14’s 250 ms lockout and 50 ms completion delay, and Q22’s wait for a valid response. The build configures these rules. The CSV lacks the rejected key events, prompt change, and typing entry timestamps needed for observed distributions. |
| Out of reach without hardware | Physical stimulus and prompt onset and offset, the number of frames actually displayed, and physical stimulus-to-key latency. A photodiode and input measurement would settle these. |

### Logged outcome responses

These distributions cover submitted responses. Early rejected keys and prompt timing need separate timestamps.

- **Baseline.** 84 rows, median 596.0 ms, IQR 1.0 ms, range 594.0–611.0 ms, 0 below 300 ms.
- **Timing smoke.** 84 rows, median 496.0 ms, IQR 1.0 ms, range 495.0–1195.0 ms, 0 below 300 ms.
- **Quiet.** 84 rows, median 342.0 ms, IQR 2.0 ms, range 340.0–356.0 ms, 0 below 300 ms.
- **Muted video.** 84 rows, median 342.0 ms, IQR 2.0 ms, range 340.0–353.0 ms, 0 below 300 ms.
- **Human quiet repeat.** 84 rows, median 590.5 ms, IQR 207.2 ms, range 347.0–21487.0 ms, 0 below 300 ms.
- **First tester (edited).** 84 rows, median 682.5 ms, IQR 456.2 ms, range 400.0–5166.0 ms, 0 below 300 ms.

The first tester’s export contains 84 valid outcome RTs and no values below 300 ms. It predates the frame logs, so its fixation and frame-clock claims are UNDETERMINED. [Human verification](human_verification.md)
