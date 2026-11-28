# Arm D: cost-matched self-review baseline (v1 written 2026-11-23; approved; built and tested the same day; no benchmark run yet)
Reason (an internal reviewer, 2026-11-23): the panel (arm C) costs 4 to 44 times a single pass, so a gain over arm A could come from more computation and not from the panel structure. Arm D gives ONE Claude Sonnet 5.5 agent about the panel's budget and no separate judges.

## Definition (same for every benchmark, nothing task-specific)
- Model and harness: Claude Sonnet 5.5, claude-sdk, API key; the same plain single-pass bundle as arm A (no engine rulebook, no judges, no resolver).
- Round 1: the arm A prompt ("Do the task in ./task.md in one pass, then stop and report").
- Rounds 2 to 8: one fixed prompt, identical for all tasks: "Re-read ./task.md. Check your deliverable against every requirement, test it where you can, and fix anything wrong in place. If nothing needs fixing, say so and stop." The agent keeps the same working folder, so it sees its own earlier work.
- Stop rule, fixed in advance: stop when the cumulative cost of the run reaches the target below, or after two consecutive rounds in which the deliverable file is byte-identical, or after round 8, whichever is first.
- Target cost per run = the mean cost of arm C on the same benchmark (from existing runs): HAB $4.28; EHRSQL (gate fixed, ehrsql2) $1.81; RWE-1 $1.05.
- Deliverable = the file in the work folder after the last round. Scored by the same scorer as the other arms, blind.

## Benchmarks and run counts (fixed now, no extension)
| Benchmark | Runs of arm D | Reason | Rough cost |
|---|---|---|---|
| HAB data audit (strongest evidence, C vs A p = 0.003) | 10 | tests the attack where it matters most | about $43 |
| RWE-1 effect estimation (C error 0.12 vs 0.25) | 10 | cheap and where C wins biggest | about $10 |
| EHRSQL (task folder ehrsql2) | 5 | penalised score is noisy; cheap | about $9 |
| FAERS | none | memory confound, panel not better when masked | $0 |
Total about $62. Jobs named `TY-<task>-d<nn>`; at most 10 jobs at once.

## Pre-registered rule
- Primary comparison per benchmark: arm D against arm C, same primary measure as the original protocol (HAB mean recall; RWE-1 mean absolute error; EHRSQL accuracy0 and accuracy10), exact permutation test; also D against A.
- Reading: if D is clearly worse than C (C better, p < 0.05), the panel structure adds value beyond spending. If D is as good as C (no significant difference and D mean >= C mean on the primary measure), the gain is explained by spending, and the paper must say so.
- A run that halts counts as planned; a run that never reaches a model is rerun and reported. Cost, minutes and rounds used are reported for every run, because D may not reach the target.
- No change to the prompts or the stop rule after any D run has started.

## Disclosures
Arm D is one specific way to spend the same budget (a self-review loop). Another (best of N samples with a picker) was not tested. The panel's judges are separate model calls with fixed lenses; arm D has none, which is the point. The comparison cost is matched on average, not per run.

## Build notes (2026-11-23)
- Runner letter: `ARM=R` (the letter D was already taken by an older arm). Code: `test/dyn_arm.py` on the cluster, a 40-line addition to the existing single-pass arm S (S is unchanged: backup `dyn_arm.py.before_armR`); `run2.sbatch` now also passes `D_TARGET` (dollars) and `D_ROUNDS` (default 8) (backup `run2.sbatch.before_armR`).
- "Unchanged" test: a hash of every file in the run folder except `.venv`, `.git`, `panel`, `runtmp`, caches and `engine.log` (files over 50 MB are compared by size only). This is stricter than "the deliverable is byte-identical": a scratch file the agent writes counts as a change, so the loop may run closer to the budget. Declared.
- The cost check happens before each new round, so a run can overshoot its target by at most one round.
- Tests on the small essay task (cost about $0.4 in total): test 1 (target $0.40, 4 rounds max): 4 rounds, meter $0.05 / $0.10 / $0.17 / $0.23, stopped at the round cap; the meter total equals the engine's reported cost ($0.2309). Test 2 (target $0.12): round 3 ended at $0.15, stopped by the cost target. The "two unchanged rounds" stop was not triggered by either test (the essay changed every round); it uses the same fingerprint check and was not separately exercised.
- Test run folders on the cluster: TY-essay-rtest01, TY-essay-rtest02 (not part of any result).
- Targets to use: HAB D_TARGET=4.28, RWE-1 D_TARGET=1.05, EHRSQL (ehrsql2) D_TARGET=1.81, all with D_ROUNDS=8.
