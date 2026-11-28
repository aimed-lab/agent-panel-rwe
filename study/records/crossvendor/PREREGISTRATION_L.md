# Pre-registration: cross-vendor judge replacement (arm L)

Drafted 2026-11-23, before any arm L run other than the one pilot below. Becomes binding when the author approves it in chat and
the file's SHA-256 is written into BENCHMARK_TRACKER.md. After that it is not edited; any change goes in a dated addendum.
Design advised by an internal reviewer ([internal review note], [internal review note]); decisions are the author's.

## 1. Question
Does the panel's gain over a single pass survive when the three judges run on a model from another vendor (OpenAI gpt-6-luna),
with every other role unchanged (Claude Sonnet 5.5)?

What this can show: the judging step is not tied to Claude. What it cannot show: Luna as a worker, an all-Luna panel, or
vendor independence of the whole method. The paper keeps the single-vendor limitation whatever the outcome.

## 2. Arm L (the only new arm)
Same engine as arm C (tag [code tag], commit 7992782), same flags (`--max-cycles 2 --no-closing`, runner ARM=N, MAXC=2).
Role map `roles_luna_j.json` (SHA-256 7fc820db9e9d36a840cac63d4cddcfecfee743a6f7a9fd92a542f9c1f08d558f): role "judges" = harness
codex, model gpt-6-luna, reasoning medium, timeout 3600 s, sandbox_type none. Worker, assessor, blind outside check, anchor writer,
resolver stay Claude Sonnet 5.5. Prompts, task folders, tool permissions and timeouts are frozen as in the Sonnet runs.
Run name: `TY-<task>-l<nn>@luna_j`. At most 10 jobs queued at once. Labels, keys and scorers stay on the authors' local computer.

## 3. Runs (37 more plus 1 pilot already done = 38)
| Benchmark | Task folder | Runs | Role |
|---|---|---|---|
| RWE-1 | rwe1 | 10 (pilot l02 is run 1; 9 to go) | confirmatory |
| HAB combined task | hab1 | 10 | confirmatory |
| EHRSQL, 100 fixed questions | ehrsql2 (has cyclecheck.py) | 10 | confirmatory |
| FAERS names visible | faers1 | 4 | exploratory |
| FAERS names masked | faers2 | 4 | exploratory |
No Luna single-pass arm, no Luna arm D, no Terra, no extra runs, no stopping decision after seeing any Luna result.

## 4. Counting rules (fixed now)
- The pilot l02 (job 41537513) counts as RWE-1 run 1. The first try l01 (job 41537472) died on a 401 from the Claude API key at the
  anchor step, before any model produced a draft; it does not count and is disclosed.
- A run slot is re-run only if it fails for infrastructure reasons before the worker produced any draft (auth error, job cancelled
  by someone else, node failure). Maximum 2 re-runs per slot; every attempt is logged.
- Any failure after a draft exists (judge not returning, gate halt, bad output, scorer-readable but poor) counts as a run as delivered.
  A run that ends with no deliverable is scored as the benchmark scores a missing deliverable (HAB recall 0; RWE-1 counted as the
  largest error; EHRSQL all "null"), and is reported.
- If the ChatGPT allowance runs out, the remaining runs are not launched and nothing is substituted. A benchmark with fewer than 8
  completed L runs is classed Inconclusive.

## 5. Comparators (existing, unchanged, not re-run)
Sonnet arms A, B, C and D from the earlier studies. They were run on earlier days, not side by side with L; this is stated in the paper.
Frozen values (mean per run):
| Benchmark, primary measure | A | C | C minus A (gain) | 50% retention bar for L |
|---|---|---|---|---|
| RWE-1 mean abs log-HR error (lower better) | 0.253 | 0.120 | 0.133 better | L <= 0.1865 |
| HAB mean recall (higher better) | 0.757 | 0.871 | 0.114 | L >= 0.814 |
| EHRSQL accuracy0 (higher better; A 8 runs, C-fixed 5 runs) | 54.2 | 89.4 | 35.2 | L >= 71.8 |
(For EHRSQL the earlier tables give C-fixed as 89.4 in the permutation tests and 90.0 in the runs csv, which holds a different five
runs; the 89.4 of the tracker is used and the bar is not moved by the other.)
Secondary: EHRSQL accuracy10; HAB precision; RWE-1 interval coverage and "known trap avoided"; cost and tokens.

## 6. Analysis
Per benchmark, exact permutation test on run-level primary values, L versus A. Retained-test is one-sided in the direction of the
panel's gain; Lost-test is the opposite direction, two-sided significance. Holm correction across the three confirmatory benchmarks.
Also reported (not used for classification): mean difference L-A and L-C with a percentile bootstrap 95% interval (10,000 draws,
seed 20261123), per-run values, and the pooled picture across benchmarks without averaging them into one score.

## 7. Reading rule, per benchmark
- Retained: L is better than A in the panel's direction (Holm-adjusted one-sided p < 0.05) AND L reaches the 50% retention bar in
  section 5.
- Lost: L's mean is on the wrong side of A's and the Holm-adjusted two-sided p < 0.05.
- Inconclusive: everything else, including a favourable but under-powered or below-bar result, or fewer than 8 completed runs.
For EHRSQL, accuracy0 and accuracy10 are reported separately; a gain in accuracy0 without one in accuracy10 is called a coverage
gain, not a reliability gain. FAERS (4 + 4 runs) is exploratory: effect sizes and uncertainty only, no class, no inference, never pooled
with the confirmatory set, visible and masked kept apart.
Benchmarks are reported separately and never averaged.

## 8. What the paper may say
- Retained: "Replacing the three judges with an OpenAI model kept the panel's gain on [benchmarks]." Robustness of the judging step only.
- Lost: "The observed gain depended on the judge model in this test." Not "the method fails".
- Inconclusive: "Cross-vendor robustness was not established."
Whatever happens: single-vendor worker, assessor and resolver remain a stated limitation; HAB is one of eight tasks; the comparator
runs were not concurrent; Luna cost is reported as tokens and allowance, not dollars.

## 9. Checks done before launch (2026-11-23)
- Judge on the map answered on a cluster compute node (job 41537455); pilot (job 41537513) ran two cycles, six Luna judge sessions
  returned, panel complete both cycles, valid verdict files written inside the sandbox.
- The cluster's Codex home holds only the sign-in file, no config or plugins (nothing can leak in).
- Not yet known: ChatGPT allowance used per run (to be logged for every run, with tokens, wall time, retries, failures).
- Transcripts, usage records and failures are kept for every run, including cancellations.
