# Assignment 7: Feel vs. Not Feel Value-Learning Task

For Assignment 7, I’m checking one session of my Feel vs. Not Feel task using a separate Cognition.run DEMO. The test exports are in `data/`. [Spec](spec.md) · [DEMO setup](experiment/README.md) · [Run notes](data/README.md)

## Run the checks

From this folder, run these commands with Python 3.10 or newer. The checker uses the standard library.

```sh
python -B -X utf8 check_a7.py data/demo_instrumented_03.csv --run-kind test --json checker_results.json
python -B -X utf8 -m unittest -v
python -B -X utf8 generate_faults.py
```

The check returns `1` because 11 fixation estimates missed the Q9 timing tolerance. The practice-partner and instrumentation checks passed. The unit tests and fault replay should pass. Exit `0` means no failures, and `2` means a file or CSV error. Data rows are numbered from 1 after the header. [Verification notes](verification/README.md) · [Fault files](faults/README.md)

Use one complete Cognition.run CSV per session. Test mode allows URL overrides. Research mode requires random assignment. Keep research participant exports outside this repository.

## What’s left

I still need the quiet run, muted-video run, and human pilot. Then I can finish the timing report. [Run sheet](RUN_SHEET.md) · [Build log](build_log.md)
