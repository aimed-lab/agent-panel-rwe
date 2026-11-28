# Study plan: does the panel improve a real-world-evidence analysis? (RWE-1)

Version 4, 2026-11-24. Version 3 (2026-11-23). Supersedes version 2 (2026-11-22), which took the single-pass arm from runs made outside this study. This study stands alone:
nothing from outside this study is used. Arms M and H (cheaper models) were added on 2026-11-24, after arms A, B and C were scored and after a one-run all-Haiku pilot (section 9, items 5 and 6). Arms B and C below were run on 2026-11-22 under version 2 and scored blind on 2026-11-23;
arm A is run after that (see section 9). The pre-registered rule (section 7) is unchanged from version 2.

## 1. Question
On one real-world-evidence task (RWE-1, a hazard ratio from EHR tables), does the panel (a worker, three blind judges, an assessor, a blind
outside check and a resolver, up to two cycles) deliver an answer closer to the truth than a single pass, and what does it cost?

## 2. Task and data
RWE-1: six agent-visible files (`task.md`, `data_dictionary.md`, `person.csv`, `observation_period.csv`, `drug_exposure.csv`, `condition_occurrence.csv`),
checked against `inputs/SHA256SUMS` before every run. The benchmark's author holds the truth and scores the answers with his own script; nobody on the
engineering side computes an error.

## 3. Arms (claude-sdk harness, API key; arms A, B, C: every role Claude Sonnet 5.5; arms M and H: the models named in the table)
| Arm | What runs | Runs |
|---|---|---|
| A. Single pass | One plain agent, no rulebook, no review, told to do `task.md` in one pass | 10, run after B and C (section 9) |
| B. Analyst alone | The panel's worker once, no judges, no resolver, no second cycle (the engine's first-draft-only mode; the answer is `panel/versions/v1`) | 10 |
| C. panel | Worker, 3 judges, assessor, outside check, resolver; `--max-cycles 2 --no-closing` | 10 |
| M. Haiku worker, Sonnet reviewers | Same engine and settings as C; the worker runs on Claude Haiku 5.5, every other role on Sonnet 5.5 (`scripts/roles/roles_haiku_w.json`) | 10 |
| H. All Haiku | Same as C; every role on Claude Haiku 5.5 (`scripts/roles/roles_haiku_all.json`) | 10 (run h01 was the pilot) |
Arm C has no closing turn, so "2 cycles" means 2 worker turns. M and H use the same flags (`--max-cycles 2 --no-closing`) and the same start folder as C; only the role map differs. The engine files are not changed.

## 4. Engine
Tag `[code tag]` (commit `7992782`, branch `[branch]`). `engine/graph.py` md5 `ea9c191d82daa902f6cbf9d8429b7853`, `engine/test_graph.py` `6be3feb1df52a929ec7aa75cb439808c`,
`engine/validate.py` `b441e2dc5b6fc331ae57a83a40c9b932`, `engine/observe.py` `8346b7057a294db8d6c6e4141d715ef1`, `RULES.md` `a484ea74974897e62eb56499600ecca8`.
The engine is not changed once the first run starts.

## 5. Runs and order
Each run is its own Slurm job with its own agent runner; arms B and C ran in two waves of five jobs (one run per job). Block order in `ORDER.csv` (seed 20261122).

## 6. What is measured
Scoring by the author's script, blind (ids shuffled, arm hidden): absolute log hazard-ratio error, whether the interval holds the truth, whether the known trap was avoided.
Per run: the delivered hazard ratio and interval (per cycle in C), cost in dollars (total and by role, tokens by role), wall-clock minutes, cycles done against asked,
stop reason, halts, and per cycle in C the gate verdict, outside-check word and resolver decision. The meter is an estimate from token counts; its sum is compared with the console total.
Also reported: all 10 values per arm, error against cost, and a cost-matched single-pass baseline (the median of k single passes at about the cost of one C run).

## 7. Pre-registered rule
- **Claim 1 (C against A):** supported if C's median error is below A's median error and at least 7 of C's 10 runs are below A's median.
- **Claim 2 (C against B):** descriptive only: how much the review adds beyond the analyst.
- **Claim 3 (cheaper model against the stronger single pass; written 2026-11-24, after the all-Haiku pilot):** supported if arm M's median error is at or below A's median error and at least 7 of M's 10 runs are at or below A's median. The same test is applied to arm H. "At or below" lets ties pass, so a pass must also be read against the means and the wrong-run counts (COMPARE.md).
- Cost is always reported beside error. No arm is dropped for cost.

## 8. Failed and excluded runs
A run that halts counts as planned and its last completed cycle is its answer. A run is rerun only when it never reached a model (for example a sign-in failure with $0 spent), and that is reported.

## 9. Deviations, declared
1. API key instead of a subscription login; every dollar is a real charge.
2. Runs inside a wave ran side by side.
3. **Arm A was run after B and C had been scored** (version 2 took A from runs made outside this study, which this study no longer uses). A is therefore not blind to the B and C results on the engineering side, and its runs
   come later in time. Mitigations: the same plain instruction and the same six files; A's answers go to the author mixed with other answers under shuffled ids, so the scorer does not know the arm.
4. B is the engine's first-draft-only mode, which also writes the goal anchor first (about $0.01).

5. **Arm H's first run (h01) was a one-run pilot** with a price check before the other nine; it came back wrong (error 0.331). Arm M was added after seeing it, so Claim 3 was written after that pilot.
6. **Arms M and H were run after arms A, B and C were scored.** Runs inside each wave ran side by side (waves of ten and nine jobs).
7. **Two halts.** m04 and h05 halted at cycle 1 ("missing: contract.json": the Haiku worker did not write that file where the engine looks). Per section 8 they count as planned and their first version is their answer.
8. **A one-pass Haiku arm and a strong-model (Opus) single pass were not run.** Cheaper models were tested at 2 cycles only.

## 10. Known limits
Ten runs per arm can show a large, consistent difference and not a small one. One task and one model family. The meter estimates cost from token counts. The closing turn is not part of this study.
