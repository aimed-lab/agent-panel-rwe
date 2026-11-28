# Models, settings, versions and dates, as recorded

Everything below is taken from the study records (`study/records/`): the protocols, the role-map files, the run logs and cost records, the scheduler listing and the plan of the later experiment. Where the records do not hold a value, this file says "not recorded" and does not guess.

A model id is the name the run asked the vendor for. The vendors serve a model behind that name and can change it; the records hold no snapshot identifier of the model actually served. A rerun today may reach a different model under the same name.

## Model per role, per arm

Roles: worker; three judges (correctness, completeness, groundedness); assessor; resolver; anchor writer; blind check. "Harness" is the vendor toolkit the agent runtime drives.

| Arm | Worker | Judges | Assessor, resolver, anchor writer, blind check | Where set |
|---|---|---|---|---|
| A, single pass | `claude-sonnet-5-5`, harness `claude-sdk` (one plain agent) | none | none | `engines/plain_single/config.yaml` |
| B, worker alone | `claude-sonnet-5-5`, `claude-sdk` | not called | anchor writer `claude-sonnet-5-5`; the others not called | the role files under `engines/panel/` |
| C, full panel | `claude-sonnet-5-5`, `claude-sdk` | `claude-sonnet-5-5`, `claude-sdk` | `claude-sonnet-5-5`, `claude-sdk` | the role files under `engines/panel/` |
| D, self-review loop | `claude-sonnet-5-5`, `claude-sdk` (the plain agent of arm A) | none | none | `engines/plain_single/config.yaml` |
| L, judges from another vendor | `claude-sonnet-5-5`, `claude-sdk` | `gpt-6-luna`, harness `codex`, provider `codex`, reasoning effort `medium`, step timeout 3600 s, runtime sandbox `none` | `claude-sonnet-5-5`, `claude-sdk` | `study_scripts/roles/roles_luna_j.json` |
| M, Haiku worker (RWE-1 only) | `claude-haiku-5-5`, `claude-sdk` | `claude-sonnet-5-5`, `claude-sdk` | `claude-sonnet-5-5`, `claude-sdk` | `study_scripts/roles/roles_haiku_w.json` |
| H, all Haiku (RWE-1 only) | `claude-haiku-5-5`, `claude-sdk` | `claude-haiku-5-5`, `claude-sdk` | `claude-haiku-5-5`, `claude-sdk` | `study_scripts/roles/roles_haiku_all.json` |
| Later experiment, panel (P2) | as C | as C | as C | the role files under `engines/panel/` |
| Later experiment, self-check (S2) | `claude-sonnet-5-5`, `claude-sdk` | not called | not called (the anchor writer too) | the role files under `engines/panel/` |
| Post hoc: judges' model alone | `gpt-6-luna`, one plain pass of the other vendor's command-line tool, reasoning effort `medium` | none | none | a script that is not released |

The three role-map files are byte copies of the files in the study folder; only the third can be checked from the released records. The SHA-256 of `study_scripts/roles/roles_luna_j.json` is `7fc820db9e9d36a840cac63d4cddcfecfee743a6f7a9fd92a542f9c1f08d558f`, the value written in the locally frozen arm-L file.

Access: the Claude roles used an API key (the protocols: "API key instead of a subscription login"). The arm-L judges ran through the `codex` harness with the provider entry named `codex` in the runtime's own configuration. Their first access route ran out during the campaign and the operator switched the judges to a second route with the same model and settings (the paper's Section 3.5); the records do not hold the configuration of either route. The plan of the judges' model alone names an API key of that vendor.

Prices in `study_scripts/roles/roles_luna_j.json` (0.1 / 0.01 / 0.5 US dollars per million input / cached input / output tokens) were placeholders. The arm-L dollar totals built on them are provisional.

## Settings

| Setting | Value | Applies to | Source |
|---|---|---|---|
| Cycle cap | 2 (`--max-cycles 2`) | C, L, M, H, P2 | protocols, arm-L file |
| Closing turn | off (`--no-closing`) | C, L, M, H, P2 | protocols, arm-L file |
| Time limit of a run | 180 minutes (`--max-minutes 180`) | every run started through the engine's cycle driver | the line "the whole run has 180 minutes" in the logs |
| Step timeout of the judges | 3600 s | L | role map |
| Per-turn timeout of the runtime | 3600 s (`OMNIGENT_PER_TURN_TIMEOUT_S`) | set by the launch script in its version dated 2026-11-24, during the arm-L campaign; in force for the later experiment. Which arm-L jobs ran with it is not recorded | plan of the later experiment, section 11; the paper's Section 3.5 |
| Judges running at once | at most 8 | panel arms | engine constant |
| Judge reading share | half of a 131,072-token window per judge session; larger task inputs are split into shares, each lens once per share | panel arms | engine constant (`JUDGE_SHARE` in `engines/panel/engine/graph.py`) |
| Self-review: rounds | at most 8, the first pass included | D | arm-D protocol |
| Self-review: budget | the mean cost of arm C on the same task: RWE-1 1.05, HAB 4.28, EHRSQL 1.81 US dollars, checked before each round | D | arm-D protocol |
| Self-review: unchanged stop | two rounds in a row in which no file of the run folder changed (environment, cache and engine folders left out; files over 50 MB compared by size) | D | arm-D protocol, build notes |
| Self-review: sessions | every round is a new session of the plain agent in the same folder | D | plan of the later experiment, section 2 |
| Self-check | one more turn of the same worker session after version 1, with the fixed prompt; version 2 gets the same seal, hash and replay checks | S2 | plan of the later experiment |
| Sampling (temperature, seed, token limits) | the role files and role maps set none; the values in force were not recorded | all | the paper's Table S19, item 6c |
| Question sample (text-to-SQL) | 100 of the 1,167 test questions, seed 20261123 | EHRSQL | protocol |
| Pair order and drug codes (pilot) | seed 20261123 | FAERS | protocol, build notes |

## Code and environment

| Item | Value as recorded |
|---|---|
| Engine | commit `7992782` of the authors' private repository. `engines/panel/` is that version with internal names and code comments removed (`ENGINE_SANITIZATION.md`) |
| Runner and launch scripts | `study_scripts/`: the versions on the cluster on 2026-11-27. The runner gained the self-review mode on 2026-11-23 and the launch script the per-turn limit on 2026-11-24 (`ENGINE_SANITIZATION.md`, section 1) |
| Gate program | `engines/lg-evidence/cyclecheck.py`; the protocols quote its MD5 (it begins `2322a36d`) for the original file |
| Python packages of the engine | langchain-core 1.7.3, langgraph 1.2.19, pydantic 2.14.2, zstandard 0.25.0 (`engines/panel/engine/requirements.txt`, the same file), plus PyYAML (version not recorded) |
| Python | not recorded as a version. A file path in one arm-L log names Python 3.12 |
| Packages the agents installed | per run, in the run's own `.venv`; listed in `environment.txt` of a run folder when the run wrote one. Run folders are not released |
| Agent runtime (Omnigent) version | not recorded |
| Vendor toolkit versions (`claude-sdk` harness, `codex` harness and command-line tool) | not recorded |
| Container image, operating system | not recorded in the study records |
| Machine | a university computing cluster with a job scheduler; one job per run; several jobs side by side within a wave |

## Dates, as written in the records

| What | Date |
|---|---|
| RWE-1, arms B and C run | 2026-11-22; scored 2026-11-23 |
| RWE-1, arm A | after B and C were scored (protocol version 3, 2026-11-23) |
| RWE-1, arms M and H | added 2026-11-24 (protocol version 4) |
| HAB, arms A, B, C | protocol header dated 2026-11-24; its own addendum on the extension to ten runs is dated 2026-11-23. Both dates are repeated here as written; the records do not resolve them |
| EHRSQL, arms A, B, C | protocol written 2026-11-23; extension and corrected panel runs, addenda of 2026-11-23 |
| FAERS pilot, names visible and masked | protocol and addendum of 2026-11-23 |
| Arm D | protocol written, built and tested 2026-11-23 |
| Arm L | scheduler jobs from 2026-11-23 to 2026-11-24 (`study/records/crossvendor/scheduler_records_arm_L_2026-11-25.txt`) |
| Judges' model alone | plan written 2026-11-24, runs into 2026-11-25 |
| Later experiment (P2, S2) | plan locked 2026-11-27; jobs between 05:57 and 08:48 on 2026-11-27 by the scheduler's clock |

The engine logs stamp lines with a clock time and no date. Only arm L and the later experiment have scheduler records that date each job.

## What a rerun cannot hold fixed

- The model served behind each model id.
- The versions of the agent runtime and the vendor toolkits, which the study did not record.
- The internal name inside prompts, which is replaced in this release.
- The sampling of the models: no seed was set.

For these reasons a rerun is a new sample of the same procedure. Its numbers can differ from the paper's, and a difference does not by itself show an error on either side.
