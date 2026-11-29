# Reproducibility

What a reader can and cannot do with this repository, per benchmark of the companion manuscript.

Three statements hold for everything below.

1. **No result of the paper has been reproduced with this repository.** What was tested is that the commands wire up, with a stand-in agent runtime and a made-up task (`python reproduce/offline_check.py`).
2. **A rerun repeats the procedure; it may give different results.** Model output is not deterministic, no seed was set, and a hosted model can change behind a fixed name. The versions of the agent runtime and of the vendors' toolkits were not recorded.
3. **The engine here is the code version used in the study (commit `7992782`), with internal names and code comments removed.** `ENGINE_SANITIZATION.md` says which code each set of runs used, lists every change and gives the checks made. Where a prompt names the software or its run-state folder, a rerun sends the replacement name.

## Per benchmark

| Benchmark | Public data obtainable | Task inputs given to the agents | Arms runnable with this repository | Scorable by a reader (rerun and scoring commands not tested on the real sources) | How a rerun differs from the study |
|---|---|---|---|---|---|
| **HAB**, EHR data-quality audit | Yes. Public repository at a fixed commit (MIT licence; tables derived from the open MIMIC-IV demo, ODbL). A plan fetches it after you accept the terms | Yes. The task text is here word for word; the plan copies the eight tables and checks them against the checksums of the files used | Yes: A, B, C, D, L, and the later panel-against-self-check experiment. Needs the agent runtime and your own model access | Yes, with the benchmark's own scorer and labels from the same repository | Models as served today; the replaced internal name in prompts; no container image (the cluster launch scripts are in `study_scripts/` and are not needed for a rerun) |
| **EHRSQL**, text-to-SQL | Yes. Public repository (CC-BY-4.0; database derived from the open MIMIC-IV demo). The study did not record the commit; the plan pins the current head, which predates the runs | Yes. The task text and the 100 sampled ids are here; the plan redraws the sample with the study's seed and checks every file against the checksums of the files used | Yes: A, B, C (corrected setup), D, L | Yes, with the shared task's own scorer and labels, restricted to the 100 ids | As for HAB. The first seven panel runs of the study, made without the gate program, are not part of the rerun |
| **FAERS**, drug-safety pilot, names visible and masked | Yes. FDA quarterly files (public) and the OMOP reference set (Apache-2.0 package). The plan's file addresses were not fetched for this release | Partly. Both task texts are here word for word. The pair list and the three tables are rebuilt by the plan and checked against the checksums of the files used; a re-issued source file would make them differ | Yes: A, B, C, L (visible); A, B, C (masked) | Yes, with the study's AUC rule, which is in `reproduce/tools/datatools.py`. There is no official scorer for this task | As for HAB. The study has one run per arm and the paper draws no comparative conclusion; the counts-only baselines are not released |
| **RWE-1**, treatment-effect estimation | **No.** The synthetic cohort, its generator and its reference analysis are held by the benchmark's author (a co-author) | **No.** Task text, data dictionary and the four tables are not released | Only by someone who has the six files from the benchmark's author: A, B, C, D, L, M, H | **No.** The evaluator is the benchmark author's and is not released. With a delivered hazard ratio a reader can compute only the primary error against the configured value 0.70 | Cannot be rerun by a reader at all |

For every benchmark, a reader can also recompute the paper's summary numbers from the released per-run records (`study/README.md`). That checks the arithmetic of the paper, not the runs.

## What was tested for this release, and what was not

| Tested (no model, no benchmark data) | Result |
|---|---|
| The self-tests of the engine files and of the gate program, on the original files and on the released copies | the same counts pass on both (`ENGINE_SANITIZATION.md`, section 4) |
| `python reproduce/tools/datatools.py selfcheck`: the data tools on made-up data | 17 checks pass |
| `python reproduce/offline_check.py`: the tests above, then one made-up task through every arm, started by `reproduce/run.py` and the study's runner scripts with a stand-in agent runtime; the study's matrix lists 182 runs | 18 checks pass |
| The three preparation plans on made-up stand-in sources (download and R steps left out) | every later step ran; the checksum step refused the made-up files, as it should |

| Not tested | Why |
|---|---|
| The plans against the real public sources | no benchmark data was downloaded for this release; a file address or a path may need a correction, and the checksum step will show whether the built folder matches the study's |
| The scoring commands against the real scorers | the same reason; they follow the calls of the study's scoring scripts |
| The cluster launch scripts in `study_scripts/` | they need the authors' cluster account and container; `bash -n` only |

No model was called for this release. The tests ran with Python 3.14 and langgraph 1.2.19 on one machine.

## What only the authors can supply

| Item | Who | What a reader cannot do without it |
|---|---|---|
| RWE-1 task text, data dictionary and four tables | the benchmark's author | rerun any RWE-1 arm |
| RWE-1 generator, reference analysis (the causal design is Table S15 of the paper's supplement) | the benchmark's author | verify the configured value 0.70 or the planted artifact |
| RWE-1 evaluator | the benchmark's author (in the study the first author also held the scoring files and did the original scoring; see `study/records/study/CORRECTION_RWE1_SCORING_2026-11-28.md`) | score interval coverage and the artifact flag; confirm the error as scored |
| Checksums of the RWE-1 inputs as used | the authors | confirm that a copy of the files is the one the agents saw |
| The original engine files and role files, with the internal names | the authors | check the hashes and the comparison in `ENGINE_SANITIZATION.md` |
| Delivered row files, SQL predictions, per-pair pilot scores | the authors | re-score the study's own runs |
| Judge findings and worker replies | not in the authors' study folder | see how review changed an answer |
| The container image and the container entry script of the cluster runs; the earlier versions of the two launch scripts (before 2026-11-24) | the authors | repeat the study's environment |
| Versions of the agent runtime and of the vendors' toolkits at run time; the configuration of the two access routes of the arm-L judges | not recorded | pin the software the models were reached through |
| The script and prompt of the post hoc single pass of the judges' model; its returned RWE-1 score sheet | the authors; the score sheet is part of a private reply | rerun or check that diagnostic |
| The term list and script of the counts-only FAERS baselines | the authors | recompute the PRR and ROR baselines |
| The commit of the EHRSQL repository and the version of the reference-set package the study used | not recorded | know the source version without the checksum comparison |

## Where things are

`reproduce/README.md` has the commands for one run and for the full matrix, with run counts and the study's recorded cost and time. `reproduce/MODELS_AND_SETTINGS.md` has model ids per role and arm, settings, versions and dates as recorded. `reproduce/PROMPTS.md` lists every prompt. Each `reproduce/benchmarks/<name>/README.md` has the source, its terms, the task inputs and the scoring command.
