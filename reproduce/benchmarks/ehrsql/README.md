# EHRSQL: clinical text-to-SQL

A fixed random sample of 100 of the 1,167 test questions of the EHRSQL 2024 shared task, on the shared task's MIMIC-IV demo database (times shifted so that the current time is 2100-12-31 23:59:00). Nineteen of the 100 are unanswerable. The agent writes `prediction.json` (question id to an SQL string or `"null"`).

## Source and terms

| | |
|---|---|
| Repository | https://github.com/glee4810/ehrsql-2024 |
| Licence of the repository | CC-BY-4.0 (the repository's `LICENSE` file; checked 2026-11-28). Cite the shared task when you use it |
| Underlying data | MIMIC-IV Clinical Database Demo v2.2, Open Database License v1.0 |
| Commit | The study did not record the commit it cloned. `prepare.json` pins `f9e1aa0`, the head of the default branch on 2026-11-28, whose date (2026-06-25) is before the study's runs. The checksum step tells you whether the files are the ones the study used |

## Task inputs given to the agents

- `task.md` (in this folder): written by the study's authors from the shared-task description; it states the scoring rule in words and that wrong answers are penalised, not by how much. Word for word as used.
- `questions.json`: the 100 sampled questions. `prepare.json` draws them with the study's seed (20261123) from the shared task's `data/mimic_iv/test/data.json`; `sample_ids.txt` (in this folder) lists the 100 ids the study used, so you can compare with the list the plan writes to `<src>/sample_ids_recomputed.txt`.
- `mimic_iv.sqlite`, `schema.sql` (the shared task's `mimic_iv.sql`), `tables.json`: unchanged.
- `cyclecheck.py`, copied in by `run.py`. The first seven panel runs of the study lacked it and are reported apart as "gate unaudited" (the protocol's addendum, section 11). The matrix reruns the corrected setup only.

The plan reads the question file only. It does not read or copy the label file.

## Arms and runs

A 8, B 7, C 5 (corrected setup), D 5, L 10: the unequal counts of the study. Arm D budget: 1.81 US dollars.

## Scoring

The shared task's own scorer (`scoring_program/scoring.py`), restricted to the 100 ids. Missing ids and an unreadable `prediction.json` count as `"null"`, as in the study's protocol. From a Python that has pandas and numpy; `R` is the clone, `K` this repository, `P` the run's `prediction.json`:

```sh
T=$(mktemp -d); mkdir -p $T/ref $T/res $T/out
python $K/reproduce/tools/datatools.py subset --json $R/data/mimic_iv/test/label.json \
    --ids $K/reproduce/benchmarks/ehrsql/sample_ids.txt --out $T/ref/label.json
python $K/reproduce/tools/datatools.py subset --json $P \
    --ids $K/reproduce/benchmarks/ehrsql/sample_ids.txt --default null --out $T/res/prediction.json
cp -R $R/scoring_program $T/prog && cp $R/data/mimic_iv/mimic_iv.sqlite $T/prog/
cd $T/prog && python scoring.py $T $T/out && cat $T/out/scores.json
```

`scores.json` holds `accuracy0`, `accuracy5`, `accuracy10` and `accuracyN`; the paper calls `accuracy0` RS(0) and `accuracy10` RS(10). On macOS the scorer's worker processes need the "fork" start method; the study started it with `python -c "import multiprocessing as mp, runpy, sys; mp.set_start_method('fork'); sys.argv = ['scoring.py'] + sys.argv[1:]; runpy.run_path('scoring.py', run_name='__main__')" $T $T/out`. Answering `"null"` to all 100 questions scores 19 on both measures.

The label file path and the scorer's arguments are as the study's scoring script used them; they were not run again for this release.

## What a reader cannot do

Get the study's SQL predictions (not released), or re-score the study's own runs. The answer-by-class breakdown the paper says is unavailable is unavailable here too.
