# Plan: gpt-6-luna single pass, repeated runs. Written 2026-11-24 23:53 CST, before any run of this plan.
Status: NOT part of the frozen preregistration. Post hoc, written after the arm L results and after one earlier Luna single run per task were seen. Report as exploratory.
Runs: 1 pilot (hab1, s100; checks that the job works; not counted), then 10 runs each of rwe1, hab1, ehrsql2 (s101-s110), 3 jobs at a time. FAERS not included.
Setup: one plain Codex pass, model gpt-6-luna, medium reasoning effort, OpenAI API key, same task folders as before, no judges, no loop (codex_single_n.sh).
Counting: every launched run that produced the deliverable counts. A run that fails before writing any deliverable may be rerun once under the same number; both are logged. A run that fails after writing a deliverable counts as delivered. A missing deliverable after the rerun counts as failed and is reported.
Measures and scorers: as for the other arms (HAB recall, precision; EHRSQL accuracy0, accuracy10; RWE-1 absolute log hazard-ratio error, author-scored blind).
Comparison: arm L (both the preregistered-counting set and the finished-only set) against these runs, exact two-sided permutation test, Holm over the three primary measures.
Caveat stated in advance: arm L's writer is Claude, only its judges are Luna, so a difference does not isolate the effect of review. Runs are not concurrent with arm L.

Note 2026-11-25 00:10 CST: 30 runs (10 per task) confirmed by the author after launch. 4 runs (rwe1 s101-s102, hab1 s101, ehrsql2 s101) had finished; the waiting jobs were cancelled when the count was questioned and the 26 missing runs were resubmitted. No run was scored before this note.
