# Rerunning the study's procedure

This folder holds what is needed to run the study's arms again on the public benchmarks: the task texts, the run matrix, plans that build each task folder from its public source, and the scoring commands.

Read this first:

- **This reruns the procedure. A rerun may give different results.** Model output is not deterministic and hosted models change behind a fixed name. The engine and the runner scripts are the study's, with internal names and code comments removed (`../ENGINE_SANITIZATION.md`).
- **Nothing here contains benchmark data, labels or scorers.** Each task folder is built on your machine from the original source, under that source's terms.
- **One benchmark cannot be rebuilt by a reader at all**: the treatment-effect task (RWE-1). See `benchmarks/rwe1/README.md`.
- `../REPRODUCIBILITY.md` has the table of what can and cannot be done per benchmark.

## What is here

| Path | Contents |
|---|---|
| `matrix.json` | Every arm (the study's runner script, the letter it was given, cycle cap, role map) and the number of runs per task: 182 runs |
| `run.py` | Starts the runs a matrix lists, one run folder each. It knows no task and no arm |
| `offline_check.py` | A free check with a stand-in agent runtime and a made-up task |
| `benchmarks/<name>/` | Per benchmark: source and terms, the task text given to the agents, the plan that builds the task folder, checksums of the inputs as used, how to score |
| `tools/datatools.py` | Task-neutral tools the plans use (sample, extract, item list, mask, subset, AUC) |
| `tools/standin_agent.py` | The stand-in agent runtime of the offline check |
| `MODELS_AND_SETTINGS.md` | Model ids per role and arm, settings, versions and dates as recorded, and what was not recorded |
| `PROMPTS.md` | Every prompt an agent received, where it is, and how the role instructions differ from the study's |

The arms are started by the study's runner script, `../study_scripts/dyn_arm.py`: letter S is the single pass (arm A), F the worker alone (B), N the full panel (C, L, M, H), R the self-review loop (D). `../study_scripts/dyn_arm_mw.py` adds letter B, the worker with one self-check turn. The plain agent of arms A and D is `../engines/plain_single/`, the role maps of arms M, H and L are in `../study_scripts/roles/`, and the comparator prompts are strings in the runner scripts (`PROMPTS.md`).

## 1. Set up

Python 3.10 or later, from the repository root:

```sh
python3 -m venv .venv && . .venv/bin/activate
python -m pip install -r engines/panel/engine/requirements.txt PyYAML
```

`engines/panel/engine/requirements.txt` holds the pinned versions the study's code used (langchain-core 1.7.3, langgraph 1.2.19, pydantic 2.14.2, zstandard 0.25.0).

## 2. Check the wiring for free

```sh
python reproduce/offline_check.py
```

It calls no model and uses no benchmark data. It runs the self-tests of the engine and of the gate program, then one made-up task through every arm with a stand-in agent runtime, and ends with `PASS: 18 of 18 checks passed`. A pass shows that commands, folders and records fit together on your machine. It shows nothing about answer quality.

## 3. Build a task folder

Each plan downloads from the original source, so it first prints the licence and stops; read the terms, then add `--accept-terms`. The last step compares every file with the checksum of the file the study used and says so if one differs.

To rebuild a task folder, delete its output folder (the `out` folder) first.

```sh
python reproduce/tools/datatools.py plan reproduce/benchmarks/hab/prepare.json \
    --var src=$HOME/rerun/src --var out=$HOME/rerun/tasks/hab --accept-terms
python reproduce/tools/datatools.py plan reproduce/benchmarks/ehrsql/prepare.json \
    --var src=$HOME/rerun/src --var out=$HOME/rerun/tasks/ehrsql --accept-terms
mkdir -p $HOME/rerun/keys
python reproduce/tools/datatools.py plan reproduce/benchmarks/faers/prepare.json \
    --var src=$HOME/rerun/src --var out=$HOME/rerun/tasks/faers --var keys=$HOME/rerun/keys --accept-terms
python reproduce/tools/datatools.py plan reproduce/benchmarks/faers/prepare_masked.json \
    --var src=$HOME/rerun/src --var visible=$HOME/rerun/tasks/faers \
    --var out=$HOME/rerun/tasks/faers_masked --var keys=$HOME/rerun/keys
```

Keep the `keys` folder and the benchmark clones outside every task folder: agents can read the whole run folder. The plans were tested on made-up stand-in sources only. They were not run against the real sources for this release, so a path or an address in a plan may need a correction; the checksum step is what tells you whether the folder you built is the one the study used.

## 4. Start the agent runtime

Runs with real agents need the Omnigent agent runtime (`omnigent` on the `PATH`, or `OMNIGENT_BIN`) with your own model access configured in it: an Anthropic API key for the Claude roles, and for arm L a provider named `codex` that serves the judges' model. In the study each job started its own server and host.

Omnigent is public at https://github.com/omnigent-ai/omnigent; its README gives the installers and prerequisites (Python 3.12 or later, installed apart from the environment of step 1 if need be). The authors' computer has version 0.20.0.dev0, commit `8b46a8a3`, installed with `uv` from that repository:

```sh
uv tool install --python 3.12 git+https://github.com/omnigent-ai/omnigent.git@8b46a8a37961616e3e78d7f96c37ed8ccf08f07e
```

The commands in this folder were tested with a stand-in runtime, not with this or any other Omnigent version; the install command above was not run for this release, and the version used in the study was not recorded.


```sh
omnigent server --port 6767 --no-open &
omnigent host --server http://127.0.0.1:6767 --background --no-open --non-interactive
omnigent host status          # must show host=online
export OMNIGENT_PER_TURN_TIMEOUT_S=3600
```

## 5. One run

```sh
python reproduce/run.py --matrix reproduce/matrix.json --list          # every command, and the count; starts nothing
python reproduce/run.py --matrix reproduce/matrix.json \
    --task hab=$HOME/rerun/tasks/hab --runs-dir $HOME/rerun/runs \
    --only-task hab --only-arm C --only-run 1
```

This copies the task folder to `$HOME/rerun/runs/hab-C01/work`, puts the gate program `engines/lg-evidence/cyclecheck.py` into it before any agent runs, and starts `study_scripts/dyn_arm.py N` with `MAXC=2`, which runs the full panel with `--max-cycles 2 --no-closing --max-minutes 180`. The runner does not pass a server address; the engine uses the runtime's default, as in the study. `command.json` and `console.out` beside `work/` record what was started. A run that halts exits with 2 and still counts as a run, as in the study's protocols.

## 6. The runnable part of the matrix

The treatment-effect task (`rwe1`) cannot be run by readers: its inputs are not released. Run the other tasks one at a time:

```sh
for task in hab ehrsql faers faers_masked; do
    python reproduce/run.py --matrix reproduce/matrix.json --runs-dir $HOME/rerun/runs \
        --task $task=$HOME/rerun/tasks/$task --only-task $task
done
```

The loop starts 112 runs. The matrix lists 182, of which 70 are `rwe1`. Runs start one after another; a run folder that exists is skipped, so the command can be repeated. The study ran each run as its own scheduler job on a computing cluster, several side by side; `run.py` does not do that.

| Task | Arms and runs | Runs |
|---|---|---|
| `rwe1` (not runnable by readers) | A, B, C, D, L, M, H: 10 each | 70 |
| `hab` | A, B, C, D, L: 10 each; later experiment P2 (panel) and S2 (self-check): 10 each | 70 |
| `ehrsql` | A 8, B 7, C 5, D 5, L 10 | 35 |
| `faers` | A, B, C, L: 1 each | 4 |
| `faers_masked` | A, B, C: 1 each | 3 |
| | | **182** |

These are the runs that enter the paper's tables, not the jobs the study started. Arm L needed 73 scheduler jobs for its 31 finished runs; the counts above ask for the finished number. The text-to-SQL counts are unequal because the study's were (the paper's Section 3.5). The post hoc single pass of the judges' model (30 runs) is not in the matrix: it was run with the other vendor's command-line tool directly, by a script that is not released (`MODELS_AND_SETTINGS.md`).

### Cost and time, from the study's records

Mean metered cost per run in US dollars and, where a per-run table records it, mean minutes. Sources: the paper's Table S5, the per-run tables under `study/records/`, and the two pilot notes.

| Task | A | B | C | D | L | Other |
|---|---|---|---|---|---|---|
| RWE-1 | 0.05 (1.5 min) | 0.20 (4.4 min) | 1.05 (12.1 min) | 0.37 | 0.74 | M 0.80 (14.3 min); H 0.22 (20.9 min) |
| HAB | 0.40 | 0.71 | 4.28 | 3.18 | 2.34 | later experiment: panel 4.42 (16.5 min), self-check 0.87 (7.0 min) |
| EHRSQL | 0.13 (2.3 min) | 0.44 (4.3 min) | 1.81 (minutes not recorded for the corrected runs; 10.2 min in the first set) | 0.49 | 1.56 | |
| FAERS, names visible | 0.11 (4.0 min) | 0.24 (6.9 min) | 3.09 (33.9 min) | not run | 2.30 | |
| FAERS, names masked | 0.05 (2.2 min) | 0.20 (4.9 min) | 2.22 (12.6 min) | not run | not run | |

Multiplying these means by the matrix counts gives about USD 236 for the 182 runs. This is arithmetic on the study's means, not a quote: the meter multiplies token counts by list prices of that date, the arm L judge prices were placeholders (so its totals are provisional), failed or repeated attempts cost extra (the study's arm L spent more than its finished runs show; the paper's Table S10), and prices and models change.

## 7. Score

Scoring uses the benchmark's own scorer and labels, on your machine, outside every run folder. The commands are in each `benchmarks/<name>/README.md`. For the treatment-effect task the evaluator is the benchmark author's and is not released; a reader can recompute only the error, as `abs(log(HR / 0.70))`.

Which file to score, as in the study:

| Mode | File |
|---|---|
| single pass, self-review loop (A, D) | the deliverable in `work/` after the last round |
| worker alone (B) | the deliverable in `work/agentloop/versions/v1/` |
| full panel (C, L, M, H, P2) | the deliverable in `work/agentloop/versions/<selected_id>/`, with `selected_id` from `work/selection.json`; no `selection.json` means nothing was delivered |
| self-check (S2) | `work/agentloop/versions/v2/`, or `v1` if no second version was sealed (`work.observe/sealed/v2.json` absent) |

Summary statistics and exact permutation tests on your own per-run scores can follow `study/analysis/recompute_study.py`, which holds the study's test code.

## Known differences from the study's runs

- The internal name of the software is replaced by `agentloop`, also where a prompt names the run-state folder (`./agentloop/...`). `../ENGINE_SANITIZATION.md` counts these places.
- The data-server address in `engines/panel/tools/` is a placeholder, so the look-up tools declared there do not answer.
- The study ran on a computing cluster inside a container, one scheduler job per run, started by `study_scripts/run2.sbatch` and `run_inside2.sh`. Here `run.py` starts the same runner script directly, one run after another. The container image and its entry script are not released.
- From 2026-11-24 the study's launch script set `OMNIGENT_PER_TURN_TIMEOUT_S=3600`, after the authors made the fixed 120-second wait of the agent runtime adjustable in their copy. A runtime without that setting keeps its own wait.
- Versions of the agent runtime and of the vendors' agent toolkits were not recorded in the study records (`MODELS_AND_SETTINGS.md`).
- Agents had internet access in the study; the task texts tell them not to use it. Nothing enforces it here either.
