# Agent panel

This repository holds the engine used in the study, with internal names and code comments removed. It also holds the study protocols, per-run records, and a script that recomputes the reported summaries.

## What you can do

- Rerun the procedure for the data-audit, text-to-SQL and drug-safety tasks with your own model access. A rerun may give different results.
- Recompute the reported summaries from the released records.

## What you cannot do

- Rerun the treatment-effect task: its inputs are not released.
- Re-score the study's outputs: benchmark labels, scorers and delivered files are not released.

## What the engine does

One worker answers a task. Three judges criticize the answer, and program code decides which version is delivered.

1. A separate agent writes success criteria (the goal anchor) from the task text alone, before the worker starts.
2. **Worker:** one agent in one resumed session builds the deliverable, and where the task allows it the program that makes it, then seals it as a version. Code records file hashes and replays the program.
3. **Judges:** three separate sessions critique the sealed version, one lens each: correctness, completeness, groundedness. They do not edit it.
4. **Assessor:** combines the findings (a union, not a vote) and scores the rubric that the worker locked in the first cycle.
5. **Gate:** `cyclecheck.py` compares the new version with its parent: did any decision change, and does the declared rule or program reproduce the decisions?
6. **Blind check:** from the second cycle, an agent compares the new version with the best so far, in both orders, without being told which is newer.
7. **Resolver:** a model agent decides the next step (continue, raise the bar, rewind, stop); code checks that the decision is allowed.
8. **Delivery:** code delivers one sealed version after checking its hash. It can be the first draft.

The judges are not given the rubric, any score or the goal anchor.

## Repository layout

The three folders under `engines/` have the layout the study's run scripts expect: the scripts look for the plain agent and the gate program beside the engine folder.

| Path | Contents |
|---|---|
| `engines/panel/config.yaml` | Worker role instructions |
| `engines/panel/agents/` | Assessor, the three judges, resolver |
| `engines/panel/observe/` | Goal-anchor writer and blind check |
| `engines/panel/engine/graph.py` | The cycle driver |
| `engines/panel/engine/validate.py` | The checks on files a cycle leaves on disk |
| `engines/panel/engine/` (other files) | Agent dispatch, cost meter, sandbox, look-up door, executor profiles, history ledger, tests |
| `engines/panel/tools/` | Data-server declaration (the address is a placeholder) |
| `engines/lg-evidence/cyclecheck.py` | The gate program. The study copied it into every task folder |
| `engines/plain_single/` | The plain one-pass agent of the single-pass and self-review arms |
| `study_scripts/` | The study's run scripts: the runner that starts each arm (`dyn_arm.py`; `dyn_arm_mw.py` for the later self-check test), the role maps, and the cluster launch scripts |
| `ENGINE_SANITIZATION.md` | Which code each set of runs used, what was changed in the released copies, what was left out, the checks made, and the SHA-256 of every original and released file |
| `study/` | Study protocols and per-run records, and the script that recomputes the reported summaries (see `study/README.md`) |
| `reproduce/`, `REPRODUCIBILITY.md` | What is needed to rerun the procedure, and what cannot be done, per benchmark |

## How to run it

Set up Python (3.10 or later) from the repository root:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r engines/panel/engine/requirements.txt PyYAML
```

Run the tests. They use stand-in agents and make no model call:

```sh
python reproduce/offline_check.py
```

Run a task with real agents. This needs the Omnigent agent runtime on your machine (`omnigent` on the `PATH`, or `OMNIGENT_BIN` set) and your own model access:

```sh
mkdir -p my_run/work
cp my_task.md my_run/work/task.md
cp engines/lg-evidence/cyclecheck.py my_run/work/
ENGINE=$PWD/engines/panel MAXC=2 python study_scripts/dyn_arm.py N my_run/work
```

`N` is the letter the study gave the full panel (two judged cycles at most, no closing turn). The delivered file and `selection.json` are written to the run folder; the versions and the records of every cycle are under `my_run/work/agentloop/`. `reproduce/README.md` has the commands for every arm and the full run matrix.

## How the released copy differs from the files used in the study

`ENGINE_SANITIZATION.md` has the full list. In short:

- **Names.** The internal working name of the software was replaced by `agentloop` in code, prompts, folder names (the run-state folder is `agentloop/`) and environment variables (`AGENTLOOP_*`). Internal folder names were replaced by `panel`. The released run records in `study/` use `panel` for the run-state folder; it is the same folder.
- **Comments.** Code comments, and docstrings that no code reads, were removed from Python, shell and YAML files.
- **Three description lines.** The description fields of the worker, resolver and anchor-writer role files referred to other software and were shortened. These fields are not part of the instruction text.
- **Addresses and paths.** The data-server address is a placeholder. Account names and folder paths of the authors' computers were replaced.
- **Files left out.** Development notes, a design document, a code-graph cache and the instructions for the authors' own test environment. None is read when the engine runs.

No logic, threshold or prompt wording was changed apart from the names. Each Python file has the same syntax tree as its original after the name replacement, each YAML file parses to the same content, and the tests of the engine give the same results on the original and on the released copy.

## What is not in this repository

- Benchmark inputs (no row of benchmark data), reference labels, scoring keys and the benchmarks' scorers. `reproduce/benchmarks/` holds task texts, question ids, checksums of the inputs as used, and plans that fetch the public sources.
- The inputs, generator, reference analysis and evaluator of the treatment-effect task; they are the benchmark author's and are not public. The first author held the task files and the scoring files during the study and scored the answers (`study/records/study/CORRECTION_RWE1_SCORING_2026-11-28.md`).
- Delivered row files, SQL predictions and per-pair pilot scores.
- The text of the judges' findings and of the workers' replies, and the model-written parts of logs and selection records.
- The container image and the container entry script of the cluster runs, and the script of the single pass of the judges' model.
- The authors' longer script that also checks the manuscript text.

## Limits for readers

- Some behaviour is an instruction to a model, not a guarantee enforced by code.
- Running it needs your own model access; model outputs vary between runs.
- The versions of the agent runtime and of the vendors' toolkits used in the study were not recorded.
- The tests exercise the engine's mechanics with stand-in agents. They say nothing about the quality of answers with real models.
- In the released records internal names and paths were replaced, so a hash printed in the paper is that of the original file and does not verify the released copy; `study/SANITIZATION.md` and `ENGINE_SANITIZATION.md` list both hashes.
