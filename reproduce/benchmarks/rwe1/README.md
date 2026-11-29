# RWE-1: treatment-effect estimation on one synthetic cohort

The task asks for a hazard ratio and its 95% interval from one synthetic cohort held in four tables. It was built by a co-author of the paper (the benchmark's author), who also wrote its scorer. The first author ran the runs and scored the answers with that scorer through ChatGPT, not blinded to arm; the benchmark's author later re-scored all 80 delivered answers from his own copy of the scorer and obtained identical values. See `study/records/study/CORRECTION_RWE1_SCORING_2026-11-28.md`.

## What is not available, and who holds it

| Item | Held by |
|---|---|
| The six agent-visible files: `task.md`, `data_dictionary.md`, `person.csv`, `observation_period.csv`, `drug_exposure.csv`, `condition_occurrence.csv` | the benchmark's author; the first author received them on 11 November 2026 to run the study |
| The generator of the cohort and the reference analysis | the benchmark's author |
| The evaluator (error, interval coverage, whether the planted exposure-date artifact was avoided) | the benchmark's author; the first author held the scoring files from 11 November 2026 |
| Checksums of the six files as used (the protocol says they were checked before every run) | not in the released records |

None of these is in this repository, and no fetch script exists because there is no public source. A reader cannot rerun this task, and can recompute only the error (below). Whether they are released is the benchmark author's decision; he offers the generator, reference analysis and scorer to editors and reviewers of the paper in confidence. The causal design of the task, written by the benchmark's author, is Table S15 of the paper's supplement.

## What a reader with the files could do

With the six files in a folder (from the benchmark's author), every arm runs as for the other tasks:

```sh
python reproduce/run.py --matrix reproduce/matrix.json --task rwe1=<folder> --runs-dir <runs> --only-task rwe1
```

A, B, C, D, L, M, H: 10 runs each, 70 runs. Arm D budget: 1.05 US dollars.

Scoring uses the benchmark author's evaluator. In the study the first author gave the scoring files and, for each answer, a shuffled answer id, the hazard ratio and its interval to ChatGPT (gpt-6.1-terra at medium reasoning effort); no arm or run name was entered there, but the first author held the files linking ids to arms and was not blinded. Without the evaluator a reader can compute one number from a delivered hazard ratio, the paper's primary measure against the configured value: `abs(log(HR / 0.70))`. The interval-coverage and artifact flags cannot be computed without the evaluator.

## What is released

The study's delivered answers, answer sheets and returned score sheets for this task are in `study/records/study/` and `study/records/armD/`, and the recomputation script reads them. The returned score sheet for the judges' model alone is not released.
