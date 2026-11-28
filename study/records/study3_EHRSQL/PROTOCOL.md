# Study plan, benchmark 3: does the panel help on clinical text-to-SQL? (EHRSQL 2024, MIMIC-IV demo)
Version 1, written 2026-11-23 before any run. Folder layout: `PROTOCOL.md` (this file) | `inputs/` (task.md, SHA256SUMS, sample_ids.txt) | `scripts/` (make_task.py, score_ehrsql.py) | `results/` | `run_logs/` | `engine_snapshot/` (engine is tag `[code tag]`, commit `7992782`, files unchanged; md5s in `../study/engine_snapshot_MD5SUMS.txt`). Same layout as `../study2_HAB/`.

## 1. Question
Same as studies 1 and 2: with the same model in every role, does the full panel (worker, blind judges, assessor, outside check, resolver) answer better than a single pass, and at what cost? This benchmark covers the cohort and data-extraction step of a real-world-evidence study: turning a clinical question into a database query.

## 2. Benchmark and task
EHRSQL 2024 shared task (Lee et al., NAACL Clinical NLP 2024; repo `github.com/glee4810/ehrsql-2024`). Open MIMIC-IV demo v2.2 (ODbL licence), time-shifted so the current time is 2100-12-31 23:59:00; questions can be answerable or unanswerable. The official scorer (`scoring_program/scoring.py`) runs each query and compares result rows with the reference's; an unanswerable question must be answered `null`.
Task used: a fixed random sample of 100 questions from the 1,167-question test set (seed 20261123, ids in `inputs/sample_ids.txt`), chosen before any run. Agents get `task.md`, `questions.json`, `mimic_iv.sqlite`, `schema.sql`, `tables.json` and must write `prediction.json` (id to SQL string or "null"). Hashes: `inputs/SHA256SUMS`.

## 3. Arms (Claude Sonnet 5.5 in every role, claude-sdk harness, API key)
| Arm | What runs |
|---|---|
| A. Single pass | One plain agent, no rulebook, no review, told to do `task.md` in one pass |
| B. Analyst alone | The panel's worker once, no judges, no resolver, no second cycle (first-draft-only mode) |
| C. panel | Worker, 3 judges, assessor, outside check, resolver; `--max-cycles 2 --no-closing` |
Definitions identical to studies 1 and 2.

## 4. Runs
Pilot: 1 run per arm on the cluster, side by side. Full study (if the pilot's cost is accepted): 5 runs per arm. Jobs are named `TY-ehrsql1-<arm><nn>`. A run is rerun only if it never reached a model.

## 5. What is measured
Per run, from the official scorer: accuracy0, accuracy5, accuracy10 and accuracyN (percent; a wrong answer costs 0, 5, 10 or N times a correct one's gain; abstaining on an answerable question scores 0; correctly abstaining on an unanswerable one scores 1), plus the number of `null` answers. From the engine: cost (total and by role), tokens, minutes, cycles, halts.
**Primary endpoint: accuracy10** (reliability with penalty 10; chosen by us before any run, because a clinical query that is wrong is worse than none). Always reported beside it: the other three accuracies, number of nulls, cost and minutes.

## 6. Pre-registered rule (for the full study)
- **Claim 1 (C against A):** supported if C's median accuracy10 is above A's median and at least 4 of 5 C runs are above A's median.
- **Claim 2 (C against B):** descriptive only.
- Exact permutation tests are reported for the three arm pairs. Cost is always reported beside the result. No arm is dropped for cost. No post-hoc change of prompts, roles or settings.

## 7. Failed and excluded runs
A run that halts counts as planned and its last completed cycle is its answer. An unreadable or missing `prediction.json` is scored as all `null` and flagged. A missing id counts as `null`. A run that never reaches a model is rerun and reported.

## 8. Declared differences and disclosures
1. **Harness.** Agents run on the cluster through the panel's runner on plain copies of the files, not through the shared task's submission system. Unlike the shared task, where executing queries was optional, the agent is told it may run queries on the database to check them.
2. **Sample.** 100 of 1,167 test questions, not the full set. The scoring script filters the public test labels to these ids in a temporary folder and never prints them; the label files are not on the cluster and were not read by the authors.
3. **Prior use of similar tasks.** The engine was developed and tuned partly on self-built tasks; the EHRSQL data was not used in any development of the engine.
4. **Public benchmark.** Data and labels are public (the test set was released in April 2024) and may be in the model's training data.
5. **Open data.** The database is the open MIMIC-IV demo, so its rows are sent to the model API without a data-use problem. No credentialed MIMIC data is used.
6. **Task text.** Written by us from the shared-task description (not the official prompt, which has none); it states the scoring rule in words and the time convention.
7. API key (not a subscription): every dollar is a real charge. Runs inside a wave run side by side.

## 9. Pilot decision rule
Cost is reported per arm after the pilot. A pilot job is cancelled if its meter passes $30. The pilot decides only whether to continue and at what size; it is not a result and its numbers are not pooled with a different protocol.

## 10. Addendum 2026-11-23: extension to 10 runs per arm (not in the original plan)
After seeing the first 5 per arm (accuracy10 C vs A p = 0.30, high spread from a few runs with many wrong queries), runs 06 to 10 of each arm were launched with identical settings, on the same 100 questions, at most 10 jobs at a time. This extension was decided after looking at the first 5 results, so it is a data-dependent extension and is declared as such. Final analysis uses all 10 per arm; the 5-run results are reported as the interim look. Cost of the extension is about $12.

## 11. Addendum 2026-11-23: setup error found in the panel arm, and a rerun of arm C
The first 5 panel runs (c01 to c05) and runs c06, c07 were made with a task folder that lacked `cyclecheck.py`, the helper file every other task folder carries (same hash, md5 2322a36d...). Without it the engine's gate returned UNAUDITABLE, the outside check counted the second attempt as "counted same", and the resolver rewound to the first draft in all 5 runs (delivered v1). So those runs are not a full test of the panel; they are reported separately as "arm C, gate unaudited" (`results/predictions/c01..c05`, and c06/c07 when done). Arms A and B do not use the gate and are unaffected.
The setup was fixed in a new folder `ehrsql2` (the same files plus `cyclecheck.py`, unchanged) and arm C was rerun 5 times as `TY-ehrsql2-c01..c05`. In the first rerun the gate returned CONSISTENT_ONLY and v2 was delivered. The primary comparison is arm C (rerun) against arms A and B; the gate-unaudited runs are shown beside it. Cost of the rerun is about $9.
