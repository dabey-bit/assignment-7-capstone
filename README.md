# Assignment 7: Feel vs. Not Feel Value-Learning Task

For Assignment 7, I’m checking one session of my Feel vs. Not Feel task using a separate Cognition.run DEMO. The test exports are in `data/`. [Spec](spec.md) · [DEMO setup](experiment/README.md) · [Run notes](data/README.md)

## Run the checks

From this folder, run these commands with Python 3.10 or newer. The checker uses the standard library.

```sh
python -B -X utf8 check_a7.py data/demo_instrumented_03.csv --run-kind test --json checker_results.json
python -B -X utf8 -m unittest -v
python -B -X utf8 generate_faults.py
python -B -X utf8 analyze_a7.py
```

The check returns `1` because 11 fixation estimates missed the Q9 timing tolerance. The practice-partner and instrumentation checks passed. The unit tests and fault replay should pass. Exit `0` means no failures, and `2` means a file or CSV error. Data rows are numbered from 1 after the header. [Verification notes](verification/README.md) · [Fault files](faults/README.md)

Use one complete Cognition.run CSV per session. Test mode allows URL overrides. Research mode requires random assignment. Keep research participant exports outside this repository.

The first tester’s reviewed copy is in `data/tester_01_reviewed.csv`. It was approved for sharing after privacy edits. Check it with `python -B -X utf8 check_a7.py data/tester_01_reviewed.csv --run-kind research --json verification/tester_01_checks.json`. Two schema failures reflect the removed ID column. The checker accepts both `true`/`false` and Excel’s `TRUE`/`FALSE`.

## Report

The report includes both testers’ comments and checks, the reviewed first-tester CSV, and the original DEMO exports. [Pilot notes](verification/pilot_notes.md) · [Assignment report](a7_report.md) · [Build log](build_log.md) · [Submission audit](SUBMISSION_AUDIT.md)
