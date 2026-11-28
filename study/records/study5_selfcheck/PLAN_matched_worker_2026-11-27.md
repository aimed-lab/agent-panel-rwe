# Plan: panel against one self-check turn, same worker (HAB data audit)

Status: LOCKED 2026-11-27, before the test run and before any study run. The author approved the experiment and the run count (20 study runs and 1 test run). Checksums of this plan, the prompt and the new files are in `PLAN_matched_worker_2026-11-27.sha256` beside this file. Section 15 lists every change from the draft.

## 1. Question
With the same worker, does a second turn guided by the review panel find more of the planted errors than a second turn guided only by a fixed self-check prompt?

## 2. Groups
All roles: Claude Sonnet 5.5 (`claude-sonnet-5-5`), claude-sdk harness, API key. Engine [code tag]. Task folder `test/types/hab1` (unchanged).

- **A, full panel (10 runs).** As study arm C: worker, 3 judges, assessor, outside check, resolver; 2 cycles, no closing turn (runner `dyn_arm.py`, ARM=N, MAXC=2; the unchanged study scripts).
- **B, self-check (10 runs).** The same engine worker, same first prompt and rulebook. After v1 is sealed, the same worker session is resumed for one more turn with the prompt in section 3. No judges, assessor, outside check or resolver: the runner refuses to call any agent but the worker, so the outside check's goal-anchor writer is not called either. (New runner mode ARM=B in new copies of the scripts; not the study's self-review arm, which uses a plain agent, new sessions and up to 8 rounds.)

Both groups have 2 nominal worker turns that can change the deliverable. The engine's own retry and nudge turns stay on in both and are counted per run. Group A also gets the engine's delivery-report turn after the version is chosen; that turn is told to change no files. Group B's run ends with the engine's own halt once v2 is sealed, so it has no delivery step.
Both groups are run fresh. No earlier run is pooled.

## 3. Fixed self-check prompt (group B, turn 2)
> Run CYCLE 2 only, then stop and report.
> No reviewer has looked at your work and there are no review files. Re-read ./task.md. Check your deliverable against every requirement, test it where you can, and fix anything wrong. Build on ./panel/versions/v1. Seal as v2. If nothing needs fixing, say so and seal the same outputs as v2.

The exact bytes are in `SELF_CHECK_PROMPT.txt` beside this plan (two lines, one line break, no line break at the end).

What the worker receives is this text with two engine notes around it, both sent to the worker in group A as well: before it, the engine's tool note that goes before every prompt of every agent; after it, the engine's usual note about the run's Python environment. The full expected text is in `EXPECTED_SENT_PROMPT.txt`. The second and third sentences of the second line follow the study's existing self-review prompt, without its words "in place" (a sealed v1 must not be edited in place). The text names no error type, column, table or earlier result. It is frozen before the first run.

The turn goes through the engine's own worker step, so v2 gets the same seal checks and program re-run as in group A. Where the engine repeats the cycle 2 instruction inside a nudge, this text is repeated, not the panel's text. The engine's told-why retry ("Your CYCLE 2 seal was refused by the runner: ...") does not repeat the instruction and is sent as the engine writes it. The runner refuses to send a cycle 2 prompt that still holds review words.

## 4. Main score
Cluster-level recall from the benchmark's own scorer (`supplemental/study2_HAB/scripts/score_hab.py <folder holding flagged_rows.csv>`, run on the authors' local computer; labels are never opened or copied by a person or an agent). Scored file: `flagged_rows.csv` of the delivered sealed version:

- A: `work/panel/versions/<selected_id>/`, with `selected_id` from `work/selection.json`.
- B: `work/panel/versions/v2/`, or `v1` if v2 was never sealed.

A version counts as sealed only if the engine kept its seal record, `work.observe/sealed/v<n>.json`. A v2 folder that the engine refused is not a sealed version.

### 4a. Secondary endpoint (preregistered)
Second version against second version: cluster recall of sealed v2 in group A against cluster recall of sealed v2 in group B, with the same test as in section 5. Reason: only group A chooses between v1 and v2; group B always delivers v2. A run with no sealed v2 enters this endpoint with its sealed v1, in either group, and the number of such runs is reported per group. The rules of section 7 apply as they do to the main score. The delivered version stays the primary endpoint; this endpoint is reported whatever it shows and is labeled secondary. No correction for two tests is made, and this is said with the result.

Descriptive only: precision, F1, rows flagged, per-family recall, official pass count, recall of v1 and its change to the delivered version, cost, minutes, tokens.

## 5. Pass rule (fixed now)
Exact two-sided permutation test on the difference in mean recall, 10 against 10 (all 184,756 splits; p is the share of splits whose absolute difference is at least the observed one). If runs are excluded under section 7, the same test is run over all splits of the remaining group sizes.
- p < 0.05 and A mean higher: the panel found more than one self-check turn.
- p < 0.05 and B mean higher: the self-check turn found more than the panel.
- Otherwise: no clear difference was shown. This is not evidence that the two are equal.

Cost is reported beside the result. The groups are not cost-matched (expected about $4.3 against $1.1 per run), so a win for A cannot be separated from its extra computation.

## 6. Order and concurrency
Paired submission: two jobs at a time. Pair k = A(k) and B(k), submitted together, A first. The next pair starts only after both jobs end and the checks in section 8 pass. Run names TY-hab1-mwa01..10 and TY-hab1-mwb01..10. One job per run.

    cd [cluster folder]
    sbatch --job-name=mwA01 --partition=short --time=06:00:00 --export=ALL,ENTER=enter_job_api.sh,ARM=N,MAXC=2 run2.sbatch TY-hab1-mwa01
    sbatch --job-name=mwB01 --partition=short --time=06:00:00 --export=ALL,ENTER=enter_job_api.sh,ARM=B,MAXC=2 run2_mw.sbatch TY-hab1-mwb01

Before and after each pair: `squeue -u $USER`. Expected wall time per job: about 15 to 20 minutes for A (the study's arm C audit runs took 14 to 20 minutes), less for B. Whole experiment: about 3 to 3.5 hours for ten pairs one after another.

## 7. Stopped and failed runs
- Every submitted run counts. A halted run's answer is its last sealed version (section 4).
- A run that reached a model but left no sealed flagged_rows.csv scores recall 0.
- A run that never reached a model is excluded from the test, listed with its reason, and not rerun.
- No reruns, no replacements, no extension beyond 10 per group, including for a run that never reached a model.
- Pairs not yet submitted when the experiment is stopped are reported as not run; the test then uses the completed pairs and says so.

## 8. Stop conditions (checked between pairs)
Stop submitting if any of these occurs:
- a sign-in, billing, rate-limit or overload error;
- engine, plain bundle, runner, script or task-input checksums differ from the record in the `.sha256` file (the plain bundle is used by neither group; it is checked because every job copies it);
- any run's `runs/<run name>/work.observe/cost.json`, read after its pair ends, shows more than $10 (there is no live per-run meter);
- any group B run's second turn did not run as section 9 describes;
- total spend passes $75;
- two runs in a row fail for an infrastructure reason.

Stopping is never based on scores. Nothing is scored until all runs have ended.

## 9. Before launch
1. New copies only (originals unchanged):
   - `[cluster folder]/test/dyn_arm_mw.py` (copy of `test/dyn_arm.py` plus the ARM=B block);
   - `[cluster folder]/run_inside2_mw.sh` (copy of `run_inside2.sh`; it copies and calls `dyn_arm_mw.py` where the original copies and calls `dyn_arm.py`);
   - `[cluster folder]/run2_mw.sbatch` (copy of `run2.sbatch`; it calls `run_inside2_mw.sh`).
   Group A uses the three originals. `run_inside2.sh` copies `dyn_arm.py` from /data on every job and runs it; the new copy does the same with `dyn_arm_mw.py`.
2. The new group B mode: after v1 is sealed, in place of the judges, the engine's own worker step runs as cycle 2 on the same session, with the cycle 2 instruction (also inside a nudge) replaced by section 3; then the run ends with the engine's existing halt. Assessor, outside check and resolver are never reached, and the runner refuses any call to an agent other than the worker. The engine is imported unchanged; the change lives in this process only. A dry check without a model (the real engine files, a stand-in for the model call) showed: the cycle 2 step builds its prompt with no review files present; first send, nudge and told-why retry carry the texts section 3 describes; calls to the anchor writer, the judges, the assessor, the resolver and the blind check are refused.
3. One test run of this mode on the study's effect-estimation task (rwe1; it produces a program, as the audit task does). Not HAB, not part of any result.

       cd [cluster folder]
       sbatch --job-name=mwBtest --partition=express --time=02:00:00 --export=ALL,ENTER=enter_job_api.sh,ARM=B,MAXC=2 run2_mw.sbatch TY-rwe1-mwbtest

   It passes only if all four hold:
   - P1. engine.log shows the cycle 2 worker call with "(resume <id>)", and <id> is the start of the cycle 1 worker's session id in `work.observe/sessions.jsonl`.
   - P2. The first cycle 2 prompt logged as sent is byte-for-byte `EXPECTED_SENT_PROMPT.txt` (same sha256), and every later cycle 2 prompt that repeats the instruction holds the section 3 text unchanged and no review words.
   - P3. v2 was sealed by the engine's own worker step: engine.log shows the cycle 2 `adopt_outputs`, `sealed_hash` and `seal_replays` lines; `work.observe/sealed/v2.json` exists; `work.observe/adopted.json` and `work.observe/gate_seal.json` exist. (`gate_seal.json` is written once at the start and covers the checking program for the whole run; `adopted.json` holds a note for a version only when the program's outputs differed from what the worker wrote.)
   - P4. `work.observe/cost.json` is measured and lists the worker as the only agent: no judge, assessor, anchor-writer, blind-check or resolver cost.

   A failed test run is fixed and repeated only with the author's approval.
4. Checksums of the new files, this plan and the prompt are recorded in the `.sha256` file before the test run.

## 10. Records and cost
Per run: job id, group, pair, start, end, scheduler state, engine.log, run output, selection.json (group A), cost.json (total and by role, tokens), worker turns including retries and nudges, halts and reasons, delivered version, whether v2 was sealed, flagged_rows.csv.

| Item | Runs | Expected cost |
|---|---|---|
| A | 10 | about $43 (study range $3.9 to $4.7 per run) |
| B | 10 | about $11 (estimate, $0.8 to $1.6 per run; not yet measured) |
| Test run (rwe1) | 1 | under $1 |
| **Total** | **21 (20 study + 1 test)** | **about $55; stop at $75** |

## 11. Declared differences from the study's arm C runs
- `run_inside2.sh` now sets a per-turn time limit of 3600 s (file dated 2026-11-24).
- `dyn_arm.py` has since gained the self-review mode. `run2.sbatch` now passes two more settings (D_TARGET, D_ROUNDS) that only that mode reads.
- Old against current shell scripts. This comparison is NOT a launch condition; it stays declared. What was compared on 2026-11-27: each current script against its saved earlier copy on the cluster (`run2.sbatch.before_armR`, `run_inside2.sh.before_turn_timeout`, `test/dyn_arm.py.before_armR`). The only differences are the three named above. Not shown: that those saved copies are byte-equal to the scripts as they were at the study runs. Engine files are unchanged.
- The scored versions differ in kind: A delivers the engine's pick of v1 or v2, informed by the review; B delivers v2 whenever it is sealed. Section 4a addresses this.
- Group B's turn 2 prompt does not carry the engine's note that is added in group A when the runner re-made v1's outputs and they differed from what the worker wrote. Section 3 is sent exactly.
- Group B writes no goal anchor (it feeds only the outside check). Every job of both groups starts with the same one-word sign-in check outside the run.
- Group A uses the original scripts and group B the new copies; the copies differ from the originals only in the lines section 9 names.
- Partition and date differ; the model behind the same name may have changed.

## 12. Reporting
The result is reported whatever it shows, with every run listed, including failed, halted and not-run ones. The test run is reported as a test and enters no result.

## 13. Where the result goes in version 15
Nothing in the paper is edited now. This section fixes where the result would go and what makes room for it.

**Names.** The paper already uses the arm letters A, B, C, D, L, M and H with other meanings. In the paper the two groups are therefore named in words: "the panel, new runs" and "the worker with one self-check turn". No arm letter is added. The paper names no other engine and no other paper.

**Supplement: one table.** Supplementary Table S16 (S1 to S15 are in use): one row per submitted run (group, pair, job id, scheduler state, delivered version, whether v2 was sealed, recall of the delivered version, recall of v1 and of v2, precision, F1, rows flagged, worker turns with retries and nudges, cost, minutes), then group means, both p-values (primary and secondary), exclusions with reasons, and the differences declared in section 11. No main-text figure or table is added (the main text is at 8 of 8).

**Body: at most four places, at most 100 new words in all.**
1. Section 3.2, after the sentence on the two further arms: one sentence that defines the comparison (audit task only; ten new panel runs against ten runs of the worker with one fixed self-check turn; plan written before the runs; added after all other arms).
2. Section 4.1, HAB paragraph: one or two sentences with both group means, the primary p-value and the reading under section 5, pointing to Table S16.
3. Section 5.1, first paragraph: the clause "but no arm gave the same worker a second turn without judges, so neither the judges' nor the version checks' effect is isolated." (23 words) is reworded, not deleted, because it would no longer be true as written. The new wording says what the comparison did and did not separate: the review step against one self-check turn, on the audit task only, not cost-matched; the version checks ran in both groups, so their effect is still not isolated.
4. Section 5.5: the bullet "Compute is unequal" gains a clause that this comparison is not cost-matched, and the bullet "Comparators were not concurrent" gains a clause that these 20 runs were added last, on a later date. Limitations are added; none is removed.

The abstract (300 of 300 words) and the conclusion are not changed by this plan. If the result makes a sentence there untrue, the author rewords it; nothing is dropped.

**Cuts for length.** The body is 5,998 of 6,000 words (`manuscript_source/wordcount.py` on `Manuscript_V15.md`). The exact words to delete, 75 in all:

| # | Where | Words | Exact text to delete | Why nothing is lost |
|---|---|---|---|---|
| C1 | Section 2, RWE paragraph | 14 | "Governance and observability are thus not new here; we study selection among sealed versions." | Positioning remark; no number, no citation. |
| C2 | Section 1, contribution 3 | 14 | "The unsuccessful comparisons, unfinished attempts and departures from the plan are reported with them." | Says that they are reported; the reports themselves stay (Sections 3.5, 4, 5.5). |
| C3 | Section 3.1, step 5 | 14 | "Code combines the two answers by a fixed rule (Figure 1; Supplementary Table S14)." | The Figure 1 caption gives the rule and cites Table S14. |
| C4 | Section 5.4 | 10 | "The system coordinates eight model roles and three coded checks." | A count of what Section 3.1 and Figure 1 list. |
| C5 | Section 1, fourth paragraph | 23 | "Program code, not a model, seals each version, tries to replay it and selects the one delivered, which may be an earlier one." | Contribution 1 and Section 3.1 say the same. |

Arithmetic: 5,998 minus 75 (cuts) minus 23 (the reworded clause) leaves 5,900, so up to 100 new words fit. No cut removes a result, a limitation or a deviation, and no cut removes a citation, so reference numbers do not change. The count is re-run with `wordcount.py` after the edit.

If the experiment is stopped under section 14, version 15 is not changed for it.

## 14. Go or no-go
If the test run of section 9 item 3 has not passed all four criteria by the end of 2026-11-28 (23:59 US Central), the experiment stops: no study run is submitted, and version 15 keeps its present text. The author gives the go for the 20 study runs after reading the test result; a pass alone does not start them.

## 15. Changes from the draft
Requested by the author:
1. Secondary endpoint added: v2 against v2, same test (section 4a). Delivered version stays primary.
2. Paired submission of A and B kept and said plainly (section 6).
3. Section 13 added: where the result goes in version 15, and the exact words that would be cut.
4. Go or no-go rule added (section 14).
5. The old-against-current shell script comparison is not a launch condition and stays declared (section 11).

Fixes after checking the plan against the real scripts:
6. Scorer path: `study2_HAB/scripts/score_hab.py` is at `supplemental/study2_HAB/scripts/score_hab.py`; its argument is a folder that holds flagged_rows.csv.
7. The sbatch command needed `cd [cluster folder]` (the script name is relative). Flags checked: partition `short` exists (limit 12 h); `--time=06:00:00` and `--export=ALL,ENTER=enter_job_api.sh,ARM=N,MAXC=2` match what `run2.sbatch` and `run_inside2.sh` read. The group B command is now written out; it uses `run2_mw.sbatch` and ARM=B.
8. Wall time: "3 to 3.5 hours" is the whole experiment, not one job. One arm C audit run took 14 to 20 minutes in the study.
9. "The runner sets a per-turn time limit": it is `run_inside2.sh` that sets it.
10. `run2.sbatch` also changed since the study (it passes D_TARGET and D_ROUNDS); now declared. The saved earlier copies were compared (section 11).
11. Test-run criterion "adopted.json and gate_seal.json covering v2" was not checkable as written: `gate_seal.json` is per run, and `adopted.json` has an entry only when outputs differed. Criterion P3 now names the engine.log lines and `work.observe/sealed/v2.json`.
12. "v2, or v1 if v2 was never sealed": "sealed" is now defined by the engine's seal record, because a refused v2 folder can stay on disk.
13. Section 3: the engine puts its tool note before every prompt; the sent text is therefore tool note, section 3, environment note. Now stated, with the full expected text in a file.
14. Section 3: the study's self-review prompt says "fix anything wrong in place"; section 3 leaves out "in place". Now stated.
15. Section 3: the engine's told-why retry does not repeat the cycle 2 instruction; only the nudge does. Wording corrected.
16. Section 2: group A also has a delivery-report turn; group B's goal-anchor writer is not called. Now stated.
17. Section 11: group B's prompt drops the engine's "outputs were re-made" note; now declared.
18. Section 5: the exact test is spelled out, also for unequal group sizes.
19. "Smoke run" is called "test run" throughout; its run name and command are fixed (TY-rwe1-mwbtest, partition express, 2 h).
20. Section 8: the cost.json path is given; "script" checksums added to the checksum stop condition.
