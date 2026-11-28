# FAERS: drug-safety signal ranking (exploratory pilot)

Rank 399 drug-outcome pairs of the OMOP reference set (165 positive and 234 negative controls, 182 drugs, four outcomes) using six quarters of public FAERS reports: 2013 Q1 to Q3 and 2014 Q2 to Q4. The agent writes `scores.csv` (`pair_id`, `score`, `reason`). A second condition replaces the drug names by codes. One run per arm was made; the paper draws no comparative conclusion from this pilot.

## Source and terms

| | |
|---|---|
| Reports | FDA Adverse Event Reporting System, quarterly ASCII files, from the FDA's FAERS quarterly data page (https://fis.fda.gov/extensions/FPD-QDE-FAERS/FPD-QDE-FAERS.html). Public data of a US federal agency; read the FDA's notes on what the data can and cannot show. The file addresses in `prepare.json` follow the page's naming and were not fetched for this release |
| Reference set | File `data/omopReferenceSet.rda` of the OHDSI MethodEvaluation package, https://github.com/OHDSI/MethodEvaluation. The package's `DESCRIPTION` states Apache License 2.0 (checked 2026-11-28). The study did not record the package version it took the file from |
| Quarters | 2013 Q4 and 2014 Q1 are missing because their downloads failed on the study's cluster; the gap was fixed before any run. A rerun should use the same six quarters |

Neither the reports nor the reference set is redistributed here. The pair list is not included either, because it is derived from the reference set: the plan builds it.

## Task inputs given to the agents

Names visible: `task.md` (in this folder, written by the study's authors, word for word as used), `pairs.csv` (pair id, drug, outcome; no labels; order shuffled with seed 20261123), and three tab-separated tables cut from the quarterly files (`drug.tsv`, `reac.tsv`, `case.tsv`; columns in `extract_spec.json`).

Names masked: `task_masked.md` (as `task.md`), `pairs.csv` with each of the 182 drug names replaced by a code `D001` to `D182` (seeded shuffle), `exposure.tsv` (every drug row whose name or active-ingredient text contains one of the 182 names, with the code in place of the text), and the same `reac.tsv` and `case.tsv`. `drug.tsv` is not given.

`prepare.json` and `prepare_masked.json` build both folders (`../../README.md`, step 3). One step needs R, to read the reference set. The labels (`key.csv`), the exported reference set and the code-to-name map are written to the `keys` folder you name, which must stay outside every task and run folder. The last step of each plan checks the files against `INPUT_SHA256SUMS` and `INPUT_SHA256SUMS_masked`.

The plans were tested on made-up stand-in files only. If the FDA has re-issued a quarterly file, or the reference set file has changed, the checksum step will say that your tables differ from the study's; the rerun is then on slightly different data and should say so.

## Arms and runs

Names visible: A, B, C, L, one run each (four L runs were planned; one finished). Names masked: A, B, C, one run each. No arm D.

## Scoring

The study's own scorer: the area under the ROC curve of the scores against the reference labels over all 399 pairs, ties sharing the average rank, a missing or non-numeric score ranked last; average precision as a second number. There is no official scorer for this pilot task.

```sh
python reproduce/tools/datatools.py auc <the run's scores.csv> --key <keys>/key.csv \
    --id-column pair_id --score-column score --label-column groundTruth
```

The study also computed counts-only baselines (PRR, ROR) with a hand-written term list. That script and its term list are not released; the baseline values are in the study's protocol.

## What a reader cannot do

Get the study's per-pair score files (not released). Check that a rebuilt `pairs.csv` has the study's pair order without building it and comparing its checksum.
