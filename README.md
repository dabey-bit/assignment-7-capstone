# Assignment 7: Feel vs. Not Feel Value-Learning Task

For Assignment 7, I’m checking one session of my Feel vs. Not Feel task using a separate Cognition.run DEMO. The test exports are in `data/`. [Spec](spec.md) · [DEMO setup](experiment/README.md) · [Run notes](data/README.md)

## Run the checks

From this folder, run these commands with Python 3.10 or newer. The checker uses the standard library.

```sh
python -B -X utf8 check_a7.py data/demo_baseline_02.csv --run-kind test --json checker_results.json
python -B -X utf8 -m unittest -v
python -B -X utf8 generate_faults.py
```

The baseline check returns `1` for the three practice-partner failures in the original export. The unit tests and fault replay should pass. Exit `0` means no failures, and `2` means a file or CSV error. Data rows are numbered from 1 after the header. [First-run results](verification/README.md) · [Fault files](faults/README.md)

Use one complete Cognition.run CSV per session. Test mode allows URL overrides. Research mode requires random assignment. Keep research participant exports outside this repository.

## What’s left

I still need to check the practice fix in Cognition.run, add timing logs, and do the quiet run, muted-video run, and human pilot. [Build log](build_log.md)
