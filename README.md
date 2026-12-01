# Assignment 7: Feel vs. Not Feel Value-Learning Task

For Assignment 7, I’m checking one session of my Feel vs. Not Feel task. I set up a separate DEMO in Cognition.run and saved the test exports here. [Spec](spec.md) · [DEMO setup](experiment/README.md) · [Run notes](data/README.md)

## Run the checks

From this folder, run these commands with Python 3.10 or newer. The checker uses the standard library.

```sh
python -B -X utf8 check_a7.py data/demo_baseline_02.csv --run-kind test --json checker_results.json
python -B -X utf8 -m unittest -v
python -B -X utf8 generate_faults.py
```

The first command exits with `1` because the original DEMO export has five failed checks. The unit tests and fault replay should pass. Exit `0` means no failures and `2` means a file or CSV error. Row numbers start at 1 after the header. [First-run results](verification/README.md) · [Fault files](faults/README.md)

Use one complete Cognition.run CSV per session. Test mode allows URL overrides. Research mode requires random assignment. Keep research participant exports outside this repository.

## What’s left

I still need to resolve the export discrepancies, add browser timing logs, and test the updated DEMO with the quiet run, muted-video run, and human pilot. [Build log](build_log.md)
