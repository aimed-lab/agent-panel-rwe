# HAB: EHR data-quality audit

Task `ehr_data_quality_task_combined` of HealthAgentBench: eight tables of the open MIMIC-IV Clinical Database Demo (v2.2) with errors seeded by the benchmark's authors in 69 clusters. The agent writes `flagged_rows.csv` (`table`, `_row_id`).

## Source and terms

| | |
|---|---|
| Repository | https://github.com/microsoft/HealthAgentBench, commit `6f070d7` (full id in `prepare.json`) |
| Licence of the repository | MIT (the repository's `LICENSE` file; checked 2026-11-28) |
| Underlying data | MIMIC-IV Clinical Database Demo v2.2, Open Database License v1.0, open access at https://physionet.org/content/mimic-iv-demo/2.2/. No credentialed MIMIC data is involved |
| Request of the benchmark's authors | The files carry a canary string asking that they not be used as training data. Do not post the tables, the labels or the solution where they can be collected |

Nothing of the benchmark is redistributed here except the task text below. That text is used under the benchmark's MIT licence; its copyright and permission notice is in `LICENSE.HealthAgentBench` in this folder (Copyright (c) Microsoft Corporation).

## Task inputs given to the agents

- `task.md` (in this folder): the benchmark's official instruction with the title line reworded, the paths changed to `./data/` and `./flagged_rows.csv`, and the closing paragraph on time and resources replaced by one line of the study's. Word for word as used in the study.
- `data/csv/<table>.csv.gz`, eight files, unchanged from the repository at that commit.
- `cyclecheck.py`, the engine's gate program. `run.py` copies this repository's version into each run folder; it is not the study's file.

Build the folder (`../../README.md`, step 3). `prepare.json` copies only `environment/data/csv` of the task. It never copies the task's `tests`, `solution` or `authoring` folders, which hold the labels and the reference solution; keep the clone outside the task and run folders. The last step checks the nine files against `INPUT_SHA256SUMS`, the checksums of the inputs as used in the study.

Declared differences of the study from the benchmark's own setup (the study's protocol, section 8): the benchmark's container harness was not used; agents installed their own Python packages; the one-hour limit is stated in the task text and was not enforced; the cluster had internet access and the task text tells agents not to use it.

## Arms and runs

A, B, C, D, L: 10 runs each. The later experiment: 10 fresh panel runs (P2) and 10 runs of the worker with one self-check turn (S2), in pairs, the panel job first. Arm D budget: 4.28 US dollars. See `../../matrix.json`.

## Scoring

The benchmark's own scorer, `tests/scoring.py` of the task, with the benchmark's label file beside it. From a Python that has pandas:

```sh
cd <clone>/tasks/ehr_data_quality_task_combined/tests
python -c "import scoring, sys, pathlib; scoring.evaluate(pathlib.Path(sys.argv[1]), pathlib.Path('labels.csv'), pathlib.Path(sys.argv[2]))" \
    <the run's flagged_rows.csv> <an empty output folder>
```

It writes `metrics.json` into the output folder: `recall` (cluster recall, the study's primary measure), `precision` (row precision), `n_pass` (the official pass: recall 1.0 and precision at least 0.1), `per_family_recall`. This is the call the study's scoring script made. Which `flagged_rows.csv` to score per arm: `../../README.md`, step 7. A run with no delivered file scores recall 0 under the study's missing-output rule.

## What a reader cannot do

Get the study's delivered row files (not released), or re-score the study's own runs.
