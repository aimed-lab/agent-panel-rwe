# Study plan, benchmark 2: does the panel help on a data-quality audit? (HealthAgentBench, EHR Data Quality Auditing)

Version 1, 2026-11-24, written before the first run. Stands alone, like study 1 (RWE-1, `../study/`). Pilot first (3 runs, one per arm); the full study is decided from the pilot's cost and is described here so the rules are fixed in advance.

## 1. Question
On a second, independent benchmark, does the panel (worker, three blind judges, assessor, blind outside check, resolver, 2 cycles) find more of the planted data errors than a single pass, and what does it cost?

## 2. Benchmark and task
HealthAgentBench (Microsoft Research; arXiv 2606.31179; repository `github.com/microsoft/HealthAgentBench`, commit `6f070d7`), category EHR Data Quality Auditing, task `ehr_data_quality_task_combined`: 8 gzipped tables from the open MIMIC-IV demo (v2.2) with a seeded error recipe applied by the benchmark's authors (impossible values, conflicting records, demographic contradictions); 69 required error clusters; the agent writes `flagged_rows.csv` (`table`, `_row_id`).
Agent-visible files: the 8 `data/csv/<table>.csv.gz` files from the repository (unchanged, hashes in `inputs/SHA256SUMS`) and `task.md`. Gold labels, the oracle solution and the authoring files are never copied to the cluster and never opened; the benchmark's own `tests/scoring.py` scores each run on the authors' local computer.
Data release: only the open MIMIC-IV demo (ODbL licence) is used and sent to the model API; no credentialed MIMIC data is involved. Nobody on the engineering side reads the data rows.

## 3. Arms (Claude Sonnet 5.5 in every role, claude-sdk harness, API key)
| Arm | What runs |
|---|---|
| A. Single pass | One plain agent, no rulebook, no review, told to do `task.md` in one pass |
| B. Analyst alone | The panel's worker once, no judges, no resolver, no second cycle (first-draft-only mode) |
| C. panel | Worker, 3 judges, assessor, outside check, resolver; `--max-cycles 2 --no-closing` |
Same definitions as study 1 (`../study/PROTOCOL.md` section 3). Engine: tag `[code tag]`, commit `7992782`, files not changed (md5s in `../study/engine_snapshot_MD5SUMS.txt`).

## 4. Runs
Pilot: 1 run per arm, run side by side on the cluster. Full study (if the pilot's cost is accepted): 5 runs per arm first, extended to 10 per arm if the cost allows, in waves with a check for rate-limit and sign-in errors between waves. A run is rerun only if it never reached a model.

## 5. What is measured
Per run, from the benchmark's own scorer: cluster-level recall, row-level precision, F1, number of rows flagged, per-error-family recall, and the official pass/fail (recall 1.0 and precision >= 0.1). From the engine: cost in dollars (total and by role), tokens, wall-clock minutes, cycles done, halts, stop reason.
**Primary endpoint: mean cluster-level recall** (the official pass rate is expected to be near zero for every arm, since Sonnet 5.5 passed 1 of 8 tasks in the paper, so it cannot separate the arms). Always reported beside it: precision, flagged rows, official pass count, cost and minutes.

## 6. Pre-registered rule (for the full study)
- **Claim 1 (C against A):** supported if C's median cluster recall is above A's median and at least 7 of 10 C runs (or the matching share with 5 runs) are above A's median, with C's median precision not below 0.1.
- **Claim 2 (C against B):** descriptive only.
- Cost is always reported beside the result. No arm is dropped for cost. No post-hoc change of prompts, roles or settings.

## 7. Failed and excluded runs
A run that halts counts as planned and its last completed cycle is its answer. A run that never reaches a model is rerun and reported.

## 8. Declared differences and disclosures
1. **Harness.** The benchmark's own agent harness (Docker, Harbor, Claude Code or Codex, tools preinstalled, no internet beyond the model API) is not used. Agents run on the cluster through the panel's runner on plain copies of the files. The instruction text is the official one with paths changed to `./data/` and `./flagged_rows.csv`, and a line that Python is ready and may be extended. The agent installs its own packages (the official image preinstalls pandas, DuckDB and others), and the cluster has internet access (the agent is told not to look anything up). The 1-hour limit is stated in the task text but is not enforced by a timer.
2. **Prior use of similar tasks.** The engine was developed and tuned partly on a self-built messy-records prediction task (`dirtypred`) that plants unit mix-ups and decimal slips in clinic records, which resembles this benchmark's "impossible value" errors. HealthAgentBench itself was not used in any development of the engine.
3. **One task.** Only the `combined` task of the 8 audit tasks (and of 75 in the suite) is used; it was chosen before any run because it carries all three error types.
4. **Public benchmark.** The data and tasks are public and may be in training data (the files carry a canary string asking that they not be); Sonnet 5.5 appears among the paper's baselines.
5. **Synthetic errors on a 100-patient demo.** The result measures detection of a seeded corruption recipe, not real-world EHR quality, and is not a claim about clinical deployment.
6. API key (not a subscription): every dollar is a real charge. Runs inside a wave run side by side.

## 9. Pilot decision rule
Cost is reported per arm after the pilot. A pilot job is cancelled if its meter passes $30. The pilot decides only whether to continue and at what size; it is not a result and its numbers are not pooled with a different protocol.

## 10. Addendum 2026-11-23: extension to 10 runs per arm
Section 4 allowed extending to 10 per arm. After seeing the first 5 per arm (C vs A mean recall p = 0.056), runs 06 to 10 of each arm were launched with identical settings, at most 10 jobs at a time. Final analysis uses all 10 per arm; the 5-run results are reported as the interim look. Cost of the extension is about $27.
