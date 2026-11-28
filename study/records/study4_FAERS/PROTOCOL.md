# Study plan, benchmark 4: does the panel help on drug-safety signal detection? (FAERS against the OMOP reference set)
Version 1, written 2026-11-23 before any run. Folder layout as in studies 2 and 3 (see README.md). Engine: tag `[code tag]`, commit `7992782`, files unchanged.

## 1. Question
Same as studies 1 to 3: with the same model in every role, does the full panel (worker, blind judges, assessor, outside check, resolver) answer better than a single pass, and at what cost? This benchmark covers post-market treatment-safety surveillance, a lifecycle step the other three do not cover.

## 2. Benchmark and task
- Reference set: the OMOP reference set (Ryan et al. 2013, Drug Safety 36 suppl 1), file `omopReferenceSet.rda` from the OHDSI MethodEvaluation package: 399 drug-outcome pairs, 165 positive and 234 negative controls, 182 drugs, 4 outcomes (acute liver injury/failure, acute kidney injury/renal failure, acute myocardial infarction, upper GI bleeding). The EU-ADR set (93 pairs) is not used in this study.
- Data: FDA FAERS quarterly ASCII files (public, CC0), six quarters: 2013 Q1, Q2, Q3 and 2014 Q2, Q3, Q4. (2013 Q4 and 2014 Q1 failed to download repeatedly from the cluster and were dropped; this is a known gap, decided before any run.) The quarters were chosen after seeing how many of the 182 drugs have reports in 2013 Q1+Q2 (a drug-name count only; labels were not used).
- Agent input (`task_faers1/work`): `task.md`, `pairs.csv` (pair_id, drug, outcome description; labels withheld, order shuffled with a fixed seed), and three compact FAERS tables (`drug.tsv`, `reac.tsv`, `case.tsv`) holding all reports of the six quarters. Deliverable: `scores.csv` with one score per pair (higher = stronger evidence that the drug causes the outcome) and a one-line reason.
- Scorer (our own, about 20 lines, on the authors' local computer): AUC (ROC area, ties averaged) of the scores against the ground truth, on all 399 pairs; average precision as a second metric. A missing or non-numeric score is ranked last. The labels are on the authors' local computer only; never on the cluster, and not opened by the authors except for the totals.
- Reference baselines, computed once on the same tables with a fixed hand-written drug/outcome matching rule and not tuned: PRR, ROR, and a random ranking (AUC about 0.5). They show what the counts alone can do.

## 3. Arms (Claude Sonnet 5.5 in every role, claude-sdk harness, API key)
Same three arms as studies 2 and 3: A single pass (plain agent); B analyst alone (first draft only); C full panel (`--max-cycles 2 --no-closing`), run in a task folder that contains `cyclecheck.py` (standard copy, md5 2322a36d). Definitions identical to studies 1 and 2.

## 4. Runs
Pilot: 1 run per arm, side by side on the cluster. Full study if the pilot cost is accepted: 5 runs per arm. Jobs `TY-faers1-<arm><nn>`. A run is rerun only if it never reached a model.

## 5. What is measured
Per run: AUC (primary), average precision, number of pairs scored, cost (total and by role), tokens, minutes, cycles, halts, stop reason, which version shipped.

## 6. Pre-registered rule (full study)
- **Claim 1 (C against A):** supported if C's median AUC is above A's median and at least 4 of 5 C runs are above A's median.
- **Claim 2 (C against B):** descriptive only. Exact permutation tests for the three pairs. No post-hoc changes to prompts, roles or settings. Cost is always reported beside the result.

## 7. Failed and excluded runs
A halted run counts as planned; its last completed cycle is its answer. A missing or unreadable `scores.csv` scores as 0.5 (all ties) and is flagged. A run that never reaches a model is rerun and reported.

## 8. Declared differences and disclosures
1. **Model knowledge.** The model may already know which drug-event pairs are real from its training data (the reference set is public and old). A high AUC may reflect memory, not use of the counts. The counts-only baselines (PRR, ROR) show the ceiling of the data alone. The task text asks that scores be based on the FAERS tables.
2. **Reference-set quality.** The OMOP labels contain known errors, which cap the achievable AUC.
3. **Spontaneous-reporting limits.** FAERS has no denominators, duplicate reports, reporting bias and competition bias. This tests signal prioritisation, not causality or clinical effectiveness.
4. **Quarter gap.** Six of eight planned consecutive quarters; two failed to download (network errors on the cluster).
5. **Mapping.** The agent must map generic drug names to FAERS drug strings and outcome descriptions to MedDRA preferred terms. The baseline mapping rule is simple and not optimised.
6. **One reference set**, four outcomes, 399 pairs; no second task in this study. Small number of runs.
7. **Harness differences, API key cost, one model family**, as in studies 2 and 3; internet access is allowed on the cluster but the task text forbids it.
8. **Prior tuning.** The engine was developed on other tasks; none of these data or labels was used in its development.

## 9. Pilot decision rule
Cost is reported per arm after the pilot. A pilot job is cancelled if its meter passes $30. The pilot decides only whether to continue and at what size; it is not a result.

## 10. Addendum 2026-11-23: masked-drug check (study 4b), written before any masked run
Why: in the first pilot all three arms scored AUC 0.91 to 0.94 against 0.655 for counts-only PRR, which suggests the model recalls known drug-event pairs. The check removes drug identity so memory cannot be used, and asks what the agents add on the report counts alone.
Design: same 399 pairs, same pair_ids and same key. In the agent folder (`test/types/faers2/work`) each of the 182 drug names is replaced by an anonymous code (`D001`..`D182`, assigned by a seeded shuffle, not alphabetical). `pairs.csv` has pair_id, drug (code), outcome. `drug.tsv` is not given; instead `exposure.tsv` (quarter, primaryid, caseid, role_cod, drug_code) lists every drug row whose drugname/prod_ai text contains one of the 182 generic names (substring, case-insensitive; all role codes kept so agents may choose). `reac.tsv` and `case.tsv` are unchanged. Outcome words stay visible (there are only four). The code-to-name map is kept on the authors' local computer only, never on the cluster.
Same arms, engine, cyclecheck.py, scorer and primary metric (AUC); pilot of 1 run per arm. Checks before the pilot: (a) no drug name appears in any agent file other than inside free-text MedDRA terms (counted); (b) the PRR baseline recomputed from the masked files gives exactly the same AUC as before (0.6550), proving the exposure table is complete. A run on masked data is a different benchmark condition: it is reported separately and never pooled with the unmasked runs.
Limits: this removes the drug name only. Outcome terms, report text patterns and co-reported reactions remain; a model could still infer a drug class from them. The check shows what is left when direct recall is blocked, not a clean zero-knowledge test.
