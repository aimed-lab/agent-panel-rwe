# Study materials

This folder holds the study protocols, the per-run records and one script for the companion manuscript on an agent panel for real-world evidence tasks. The script recomputes the numbers of the paper from the records.

The rest of this repository holds the engine and the run scripts used in the study, with internal names and code comments removed (`../ENGINE_SANITIZATION.md`). Nothing in this folder re-runs a model.

Licence: not yet set by the authors for this folder. Until it is set, no licence is granted. Third-party benchmarks keep their own terms (see "Third-party material").

## What a reader can and cannot do

| | |
|---|---|
| Recompute the paper's summary numbers (means, medians, differences, permutation p-values, counts of attempts, deliveries and costs) from the per-run records | Yes. Run the script below. |
| Check that a released protocol is the file whose hash the paper prints | Only through the authors' statement in `SANITIZATION.md`. Internal names were replaced in the released copies, so their hashes differ from the hashes of the originals. Both hashes are listed. Files copied byte for byte can be checked directly. |
| Re-score a run (recall, precision, text-to-SQL score, error of a hazard ratio as scored) | No. The scorers need the benchmark data and the reference labels, and for the treatment-effect task the benchmark author's evaluator. None of these is here. The one exception is the error of a hazard ratio, which can be recomputed from the released hazard ratios as \|ln(HR / 0.70)\|. |
| Re-run the model experiments and get the same runs | No. The runs used commercial models and a computing cluster, and model output is not deterministic. The procedure of three of the four benchmarks can be rerun with `reproduce/` in this repository (`REPRODUCIBILITY.md`); a rerun may give different results. |
| Check that the code in this repository is the code used in the study | Only through the authors' statement in `../ENGINE_SANITIZATION.md`. Internal names and comments were removed, so the hashes of the released files differ from the hashes recorded for the originals (`records/study/engine_snapshot_MD5SUMS.txt`). Both hashes are listed. |

## How to run the check

Python 3 is enough; no package is needed. From this folder:

    python3 -B analysis/recompute_study.py

The last line reads `PASS: 405 checks, every value recomputed from the released files matches the value quoted in the paper`. The lines before it print the recomputed values, so they can be compared with the tables of the paper. To check the files first: `shasum -a 256 -c SHA256SUMS`.

The script reads only files under `records/`, and the loaders in `analysis/make_figures.py`. That figure script is included for its loaders. Drawing the figures with it needs matplotlib and was not tested in this folder.

### What the script is

The authors keep a longer script with 792 checks. It also reads the manuscript text, the scoring note of 27 November 2026 for the judges' model alone (drafted with ChatGPT in the first author's scoring session, not written by the benchmark author), internal notes and the private source code. The script here was made from it by one mechanical rule: a statement was removed when it reads a file that is not in this folder, or uses a value that came from such a file. 403 checks went out this way and 389 stayed. Seven numeric checks were added by hand, each the numeric half of a removed check; the three hand edits are described at the top of the script. That gives 396. Nine checks of the run records of the later self-check test (seal hashes, session identifiers, job states, costs and retries against the per-run table and the logs) were then added; the longer script does not have them. That gives 405.

The 403 removed checks, by the file they need:

- 389 need the manuscript or cover-letter text. Most compare a sentence or a table cell with a value the script has already computed, or check wording. The values are still computed and printed here; the comparison with the printed paper is left to the reader.
- 10 need the scoring note of 27 November 2026 about the ten runs of the judges' model alone on the treatment-effect task (see below).
- 2 need the engine's source code with its original names (how the code picks the delivered version).
- 1 needs an internal note on the scheduler records. Related counts are recomputed here from the scheduler listing and the logs.
- 1 is a wording check on the drawing script of Figure 1.

### What the script cannot recompute

- **Scores as such.** Audit recall and precision, text-to-SQL scores and the pilot's AUC are read from the scorers' output files. The script computes means, medians and tests from them.
- **Treatment-effect task (RWE-1), as scored.** Errors, interval coverage and the "known artifact avoided" flags are read from the returned score sheets. The first author produced them with the benchmark author's scorer through ChatGPT, not blinded to arm; the benchmark author later re-scored all 80 delivered answers and obtained identical values (`records/study/CORRECTION_RWE1_SCORING_2026-11-28.md`). Where the answer is released, the script also computes the error as |ln(HR / 0.70)|.
- **RWE-1, the ten runs of the judges' model alone.** Their returned score sheet is part of a private reply and is not here. The errors are computed from the released answers. The count "0 of 10 avoided the known artifact" for these runs cannot be recomputed from this folder.
- **Costs and times.** They are read from records written during the runs, and summed. Stage-1 costs are read from the per-run tables; the cost records, logs and selection records of stage 1 are included but not read by the script.
- **The drug-safety pilot.** Its numbers are in the two pilot notes. The per-pair score files are not here.
- **The later self-check test (Supplementary Table S16).** Its per-run table is here and the script reads it. Reduced logs, selection records, seal, session, cost and job records and the run scripts of all 20 runs are here too (`records/study5_selfcheck/run_logs/`, `run_scripts/`, `new_scripts/`); the script checks the seal hashes, session identifiers, job states and costs in them against the table and the logs. The delivered row files are not here, so the scores in the table cannot be recomputed from this folder, and the seal hashes cannot be checked against the files they seal.
- **Six statements the script names itself** under "not recomputed from a record" at the end of its output.
- **Any sentence of the paper.** The script holds the expected values in its own lines. It does not read the paper.

## What is here

`records/` keeps the folder names of the study.

| Folder | Contents |
|---|---|
| `records/study/` | Treatment-effect task (RWE-1): protocol, deviations, run order, per-run tables of arms A, B, C, M and H and of the one pilot run, answers per run and cycle, answer sheets and returned score sheets by blind answer id (sheets v2 to v5), 50 cost records, 28 selection records, 50 reduced logs, checksums of the code files as run |
| `records/study2_HAB/` | Data-quality audit: protocol, checksums of the inputs, per-run tables, scorer output, 15 cost records, 5 selection records |
| `records/study3_EHRSQL/` | Text-to-SQL: protocol, setup audit, the authors' task text, the 100 question ids, checksums of the inputs, per-run table, scorer output, 20 cost records, 10 selection records, 5 reduced logs |
| `records/study4_FAERS/` | Drug-safety pilot: protocol, checksums of the inputs, two pilot notes (they also record the pilot jobs that were canceled from outside and rerun) |
| `records/armD/` and `records/ARM_D_PROTOCOL.md` | Self-review loop: protocol, costs, scorer output, the ten RWE-1 answers |
| `records/crossvendor/` | Arm L (judges from another vendor): the frozen plan and its two addenda, the role map, the scheduler listing of all 73 jobs, a reduced log for each of the 71 attempts, 53 cost records, 33 selection records, score sheets, scores of the first drafts of unfinished attempts, first draft against delivered version, and the plan, answers and scores of the single-pass check of the judges' model |
| `records/study5_selfcheck/` | The later self-check test: plan, the two prompts, per-run table; `run_logs/` (per run: reduced execution log and selection record, seal, lineage, session and cost records, scheduler job log; the job table and the driver log), `run_scripts/` and `new_scripts/` |
| `analysis/` | `recompute_study.py` and `make_figures.py` |
| `SANITIZATION.md` | What was replaced in the copies, and the SHA-256 of every original and every copy |
| `SHA256SUMS` | SHA-256 of every file in this folder |

Failed, unfinished and canceled runs are included. For arm L every job and every attempt is here, whether it finished or not: 40 of the 71 attempts did not finish. A record that was never written (for example a cost record of an attempt that stopped early) is absent here because it does not exist. Runs that halted in arms M (Haiku worker) and H (all roles Haiku) are in their tables (column `halted`). The setup error of the first text-to-SQL panel runs and their scores are in the protocol, the setup audit, the table and the scorer output.

A run has a cost record, a selection record or a log here when that file is in the study folder. The audit and the first text-to-SQL arms have no logs in the study folder.

## Model-written text that is still here

The RWE-1 answer files and answer sheets keep free text written by a model (the fields `method` and `assumptions_and_checks`). This text describes the benchmark's hidden artifact and quotes counts from the synthetic cohort. It was kept because it is part of the delivered answer that was scored. The returned score sheets are beside them.

## What was changed in the copies

Internal names, account names and a user id, the name of the cluster, folder paths on the cluster and on a laptop, node names and one code tag were replaced by neutral words. Logs and selection records were reduced: text written by a model was removed by line type or field, because it can quote task text or data and cannot be reviewed reliably. Status lines, counts, verdicts, hashes and costs stay. No number, date or rule was changed. `SANITIZATION.md` lists every replacement and both hashes of every changed file.

## What is not here

- Benchmark inputs, including every row of MIMIC-IV demo data and of FAERS. Get them from the sources cited in the paper. Checksums of the inputs as used are in the `inputs/SHA256SUMS` files.
- Reference labels, scoring keys and the benchmarks' scorers.
- The inputs, generator, reference analysis and evaluator of RWE-1. They are the benchmark author's and are not public; the first author held the task files and the scoring files during the study.
- The task texts of the audit benchmark and of the pilot. They are not in `study/`; they are in `reproduce/benchmarks/` of this repository (the audit text is the benchmark's instruction, used under its MIT licence, with the changes listed there).
- Delivered row files, SQL predictions and per-pair pilot scores.
- The text of the judges' findings and of the workers' replies, and the model-written parts of logs and selection records.
- The superseded first answer sheet of RWE-1 (30 answers) and its returned scores. Protocol version 3 replaced that round before analysis (deviation 1 in `records/study/DEVIATIONS.md`); the paper does not use it.
- The delivered row files and the remaining run-folder contents of the later self-check test (its reduced logs, records and run scripts are here).
- The engine's source code and role files. They are in `../engines/`, with internal names and code comments removed.
- The authors' intermediate result notes and their correspondence.

## Third-party material

The audit task comes from HealthAgentBench and the text-to-SQL task from EHRSQL 2024; both use the open MIMIC-IV Clinical Database Demo. The pilot uses public FAERS files and a published reference set. None of their data, labels or scorers is redistributed here. The only item taken from a benchmark is the list of 100 question ids in `records/study3_EHRSQL/inputs/sample_ids.txt`. The RWE-1 scores in this folder were produced with the benchmark author's evaluator, which the first author ran through ChatGPT.
