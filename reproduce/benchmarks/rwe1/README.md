# RWE-1: treatment-effect estimation on one synthetic cohort

The task asks for a hazard ratio and its 95% interval from one synthetic cohort held in four tables. It was built by a co-author of the paper, who also scored every answer with his own script.

## What is not available, and who holds it

| Item | Held by |
|---|---|
| The six agent-visible files: `task.md`, `data_dictionary.md`, `person.csv`, `observation_period.csv`, `drug_exposure.csv`, `condition_occurrence.csv` | the benchmark's author |
| The generator of the cohort, the causal specification and the reference analysis | the benchmark's author |
| The evaluator (error, interval coverage, whether the planted exposure-date artifact was avoided) | the benchmark's author |
| Checksums of the six files as used (the protocol says they were checked before every run) | not in the released records |

None of these is in this repository, and no fetch script exists because there is no public source. A reader cannot rerun or score this task. Whether they are released is the benchmark author's decision.

## What a reader with the files could do

With the six files in a folder (from the benchmark's author), every arm runs as for the other tasks:

```sh
python reproduce/run.py --matrix reproduce/matrix.json --task rwe1=<folder> --runs-dir <runs> --only-task rwe1
```

A, B, C, D, L, M, H: 10 runs each, 70 runs. Arm D budget: 1.05 US dollars.

Scoring is by the benchmark's author: in the study he received shuffled answer ids with the arm hidden. Without his evaluator a reader can compute one number from a delivered hazard ratio, the paper's primary measure against the configured value: `abs(log(HR / 0.70))`. The interval-coverage and artifact flags cannot be computed without the evaluator.

## What is released

The study's delivered answers, answer sheets and returned score sheets for this task are in `study/records/study/` and `study/records/armD/`, and the recomputation script reads them. The returned score sheet for the judges' model alone is not released.
