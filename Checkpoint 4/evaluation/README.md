# Track B: recognition-policy evaluation

This benchmark evaluates matching and first-confirmation logic using **synthetic normalized vectors**. It is not a face recognition accuracy test, a user study, or an Android latency benchmark. The fixture distribution deliberately includes difficult and unsafe cases.

From the repository root:

```sh
python3 -m venv /tmp/namecheck-eval-env
/tmp/namecheck-eval-env/bin/pip install -r "Checkpoint 4/evaluation/requirements.txt"
/tmp/namecheck-eval-env/bin/python -m unittest discover -s "Checkpoint 4/evaluation" -p 'test_policy.py' -v
/tmp/namecheck-eval-env/bin/python "Checkpoint 4/evaluation/run.py"
/tmp/namecheck-eval-env/bin/python "Checkpoint 4/evaluation/plot.py"
```

The released fixtures are already included, so the normal evaluation does not regenerate the dataset. To regenerate it explicitly, run `generate.py --out /tmp/namecheck-fixtures`, then pass `--fixtures /tmp/namecheck-fixtures --out /tmp/namecheck-results` to `run.py`. Match the arrays' `logical_sha256` against the release manifest; an NPZ file's archive timestamp may change without changing its arrays. Fixed fixture predictions are deterministic. Measured CPU timings vary across runs and hosts.

- `generate.py`: fixed seeds, roster/templates, query construction, and trial labels.
- `policy.py`: portable reference for cosine matching and confirmation. `source` retains a candidate across invalid frames as in source commit `a9e6d2c`; `strict` resets it.
- `run.py`: eight ablations, one decision per episode, metrics, bootstrap intervals, and CPU lookup timing.
- `plot.py`: charts generated from saved results.
- `test_policy.py`: twelve boundary/behavior tests, including the old gap behavior and stricter reset.

The interpreter and plotting versions used for the recorded run are pinned in `requirements.txt`. The host and numerical library versions are recorded in `../docs/results/summary.json`.
