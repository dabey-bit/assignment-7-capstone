# Assignment 7 · Feel vs. Not Feel Value-Learning Task

The [specification](spec.md) describes one session of the experiment. [Experiment setup](experiment/README.md) covers loading the editable source and stimuli into Cognition.run. The [run notes](data/README.md) describe the saved test exports.

## Run the checker

Use Python 3.10 or newer. The checker uses the standard library. Run these commands from the repository root.

```sh
python -B -X utf8 check_a7.py data/demo_baseline_02.csv --run-kind test --json checker_results.json
python -B -X utf8 -m unittest -v
```

Supply one complete Cognition.run CSV per session. The checker accepts multiple CSV paths. Test mode allows the task's URL overrides. Research mode requires random assignment and is for private, locally authorized audits. The console reports failing data row numbers, counted from 1 after the header. Use a separate output filename so the saved first-run results are easy to reproduce.

The checker exits with `0` when no checks fail, `1` when at least one fails, and `2` for a CSV or file error. The baseline command exits with `1` because it reproduces the discrepancies in the [first-run notes](verification/README.md). The unit tests should pass.

## Check the deliberate faults

Run `python -B -X utf8 generate_faults.py` to regenerate and verify the [fault files](faults/README.md). The generator starts from a labeled synthetic copy of the baseline, then checks that each planned mutation fails the intended property. The original baseline export is separate in `data/`.
