# Study 4 pilot, 2026-11-23 (incomplete: two of three jobs were cancelled from outside)
Jobs 41507653 (A), 41507654 (B), 41507655 (C) started 08:45. A finished (3:59 min, cost $0.11, 399 scores). Jobs B and C were cancelled at 09:11:04 after 26:01 min, both at the same second, by the cluster user id [user id removed] (another account, not ours; sacct: "CANCELLED by [user id removed]"). We did not cancel them and no cost cap ($30) was near. Reason unknown.
- A (single pass): AUC 0.9098, AP 0.8947, 399 of 399 pairs scored.
- B (analyst alone): killed in cycle 1 before writing scores.csv; no result. Needs a rerun.
- C (panel): killed in cycle 2; only the cycle-1 draft (scores.csv, written 08:50) exists: AUC 0.9280, AP 0.9061. This is NOT the panel's final answer; it is not a result of arm C and is shown only for information. Needs a rerun.
- Reference baselines on the same tables: PRR 0.655, ROR 0.653, random 0.545. The single pass already scores far above the counts-only baselines, which fits the declared risk that the model recalls known drug-event pairs (PROTOCOL section 8.1).
Per the protocol a run that does not complete is rerun and reported; the cancelled jobs stay documented here.

## Rerun of B and C (jobs 41507810, 41507811), same day
Both were cancelled again at 09:24:17 after 9:36 min, on different nodes ([node], [node]), both at the same second; sacct says "CANCELLED by 0" (root/system). The first pair (41507654/55) was cancelled at 09:11:04 by uid [user id removed] (another account on the cluster). Not by us; the job logs show only "CANCELLED AT ..." from slurmstepd; no memory, time or cost limit was reached (MaxRSS about 0.4 GB, cost far below $30). Earlier benchmark jobs with the same pattern (low CPU, long API waits; HAB 15 min, EHRSQL 10 to 13 min) were not cancelled; arm A of this study (4 min) finished. Cause unknown; do not resubmit until it is understood.
Cycle-1 drafts left behind (not results): first attempt C 0.928; rerun C 0.838; rerun B had no scores.csv yet. Folders on the cluster: TY-faers1-b01_cancelled_0911, TY-faers1-c01_cancelled_0911, and the rerun folders TY-faers1-b01, TY-faers1-c01.

## Third attempt of B and C (jobs 41508069 and 41508070): both completed
B: 6:52 min, $0.24, halted by design (first draft only); the deliverable is the sealed version (work/panel/versions/v1/scores.csv, sha 37d934d95921, copied as results/scores/b01.csv). C: 33:55 min, $3.09, 2 cycles, gate CONSISTENT_ONLY, resolver "stop", v2 shipped (root scores.csv identical to v2). Nothing was cancelled this time; the two probe jobs earlier (no API, 25 min) also completed. Cause of the two earlier cancellations remains unknown.
Pilot results (one run per arm, scorer self-tested; PRR 0.655, ROR 0.653, random 0.545):
| Arm | AUC | AP | cost | minutes |
|---|---|---|---|---|
| A single pass | 0.9098 | 0.8947 | $0.11 | 4.0 |
| B analyst alone | 0.9218 | 0.8881 | $0.24 | 6.9 |
| C panel | 0.9402 | 0.9065 | $3.09 | 33.9 |
All three are far above the counts-only baselines; the gap between arms is small (0.01 to 0.03 AUC) and is one run each. The model's memory of known drug-event pairs is a likely driver (PROTOCOL section 8.1). Cancelled partial folders kept: TY-faers1-{b01,c01}_cancelled_0911 and _0924.
