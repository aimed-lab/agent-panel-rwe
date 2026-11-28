# Arm L, confirmatory result per PREREGISTRATION_L.md (sections 5-7), 2026-11-24

**CORRECTION (2026-11-24, later):** the RWE-1 arm L scores first returned by the author (ids W01-W10) were identical, value for value, to the sheet returned for arm D, and do not fit the arm L answers (hazard ratios 0.58 to 0.632). They are INVALID and no arm L RWE-1 number exists yet. A fresh blind file (ids R01-R10) was prepared and must be re-scored by the author. Anything below that quotes an arm L RWE-1 error (0.2545), a reading of Inconclusive for it, 6/10 wrong or trap avoided 4/10 is void until the re-score. The old files are renamed INVALID_duplicate_of_armD_*. HAB and EHRSQL results are unaffected.


Judge model: the 3 judges ran on `gpt-6-luna` (OpenAI via Codex). Configured in every judge config and confirmed by the user on the OpenAI account whose key was used for these runs. A usage page seen on 2026-11-24 that listed `gpt-6.1-terra` belonged to a different OpenAI account and does not describe these runs (retracted, same day).
Exact permutation tests, L versus A, difference in means; Holm over the three benchmarks. Comparators were not run side by side with L.

| Benchmark | L runs | L mean | A mean | L minus A | Retained-test p (one-sided), Holm (recomputed by the writer; earlier values 0.0004 and 0.00006 were unrounded/mixed conventions) | Two-sided p, Holm | Bar | Reading |
|---|---|---|---|---|---|---|---|---|
| RWE-1 mean abs log-HR error (lower better) | 10 | 0.1259 (range 0.102 to 0.188) | 0.2534 (10) | -0.128 | 0.0014 (raw, one-sided; Holm 0.0014 as the largest of three) | see file scores_author_L_v2_rwe1_raw.csv | L <= 0.1865: met | Retained |
| HAB mean recall | 10 | 0.9058 | 0.7565 (10) | +0.149 | 0.0002 (raw 0.000119) | 0.0007 | L >= 0.814: met | Retained |
| EHRSQL accuracy0 | 10 | 86.8 | 54.2 (8) | +32.6 | 0.00007 (raw 0.0000229) | 0.00006 | L >= 71.8: met | Retained |

RWE-1 detail: re-score of ten answers under fresh ids (R01-R10) returned 2026-11-24 (scores_author_L_v2_rwe1_raw.csv). Not a copy of any earlier sheet. Mean abs log-HR error 0.1259; all 10 CIs contain the true value (implied true HR 0.70); trap avoided 10/10; max error 0.188 (R07). Exact permutation L vs A one-sided p=0.00144. Author-scored, one synthetic cohort.
Other: HAB precision 0.654, no run reached recall 1.0. FAERS visible l01: AUC 0.874, AP 0.833 (exploratory, 1 of 4 runs, not confirmatory).
Allowed paper sentence for Retained benchmarks (section 8): "Replacing the three judges with an OpenAI model kept the panel's gain on HAB and EHRSQL." Robustness of the judging step only. RWE-1: all three Retained; see Manuscript_V2 for the added RWE-1 caveats (arm L vs worker alone p=0.38; 8 of 10 delivered first draft; 5 distinct answers).
Files: scores_author_L_v2_rwe1_raw.csv, scores_L_interim_2026-11-24.txt; the first RWE-1 sheet is INVALID_duplicate_of_armD_*, scores_L_interim_2026-11-24.txt.
