# Prompts

What an agent received in the study, where that text is in this repository, and what is not here.

Every call of an agent sends: a short tool note that depends on the harness (in `engines/panel/engine/dispatch.py`), then the prompt of the step. The agent's standing instructions are the `prompt:` field of its role file.

## Task-level prompts: word for word

These files are the recorded text. They are input data: no engine code holds any of it.

| File | What it is | Sent in | SHA-256 |
|---|---|---|---|
| `benchmarks/hab/task.md` | Task text of the data-quality audit: the benchmark's official instruction with the paths changed to `./data/` and `./flagged_rows.csv`, and a closing line on resources. Third-party text, from a repository under the MIT licence | every HAB run | `2d2b49101f6ecfc819dae283cef861dd865776273a18ed5d3b3f6a433dcae608` |
| `benchmarks/ehrsql/task.md` | Task text of the text-to-SQL task, written by the study's authors from the shared-task description (the shared task has no official prompt) | every EHRSQL run | `5ca07d06a259087d905b8d60774f5c1c0c2950d8732d3f580db309a4cb3c4926` |
| `benchmarks/faers/task.md` | Task text of the drug-safety pilot, names visible; written by the study's authors | FAERS runs, names visible | `75dfddec40c0c67f335f0487caf5acf3d5d64f4df2850480bcc04edafe319f35` |
| `benchmarks/faers/task_masked.md` | The same with drug names replaced by codes | FAERS runs, names masked | `c000fadb76c1fccfea3f22dd891f1eb6280f56a0ddd667364b740f447ffd885b` |
| `../engines/plain_single/config.yaml` | The plain agent of arms A and D: its standing instruction, model and harness. Byte copy apart from removed comments (it had none) | arms A and D | `d497b94d06d249288c32d29035c2dbd0119fb0dc16aa4289d0d4e63c81872315` |

The four task-text hashes equal the hashes of `task.md` in the study's input checksum lists.

## Comparator prompts: strings in the study's runner scripts

| Prompt | Where | Sent in |
|---|---|---|
| "Begin now. Do the task in ./task.md in one pass, then stop and report.", followed by the note on the run's Python environment | `../study_scripts/dyn_arm.py`, mode S | arm A; round 1 of arm D |
| The fixed review prompt ("Re-read ./task.md. Check your deliverable against every requirement, ..."), the same for every task, with the same note | `../study_scripts/dyn_arm.py`, mode R, `REVIEW` | rounds 2 to 8 of arm D |
| The fixed self-check prompt: the whole instruction of the second worker turn | `../study_scripts/dyn_arm_mw.py`, mode B, `SELF_CHECK` | later experiment, self-check group |

In the self-check prompt the name of the run-state folder is `agentloop` in this release. The text sent in the study held the internal name of that folder and has SHA-256 `08b451f3f6795caf0438a5b2bc8568993696cc69c5901e32b4d8082ddc339c93`, as listed with the study records; the released copy of it under `study/records/study5_selfcheck/` writes that folder as `panel`.

What the self-check worker received in full: the tool note, then the self-check prompt, then the engine's note on the run's Python environment (`study/records/study5_selfcheck/EXPECTED_SENT_PROMPT.txt`).

Not here:

- **The task text and data dictionary of the treatment-effect task (RWE-1).** They belong to the benchmark's author.
- **The prompt of the post hoc single pass of the judges' model.** It is not in the study records; that check was run by a script that is not released.
- **What the models wrote back**: judge findings, worker replies, assessor and resolver output. Not in the study folder and not released.

## Step prompts built by the engine

The cycle driver builds each step's prompt in code: the worker's cycle instructions (`engines/panel/engine/graph.py`, `worker_node`), the judges' packets (`judge_packet`), the assessor's, the resolver's and the delivery report's messages, the anchor writer's question (`engines/panel/engine/observe.py`, `goal_prompt`) and the blind check's. They are the study's strings with the internal name replaced: every string of the released Python files equals the original string after the name replacement (`../ENGINE_SANITIZATION.md`, section 4).

## Role instructions

The role files are the study's, with the internal name replaced and comments removed. "Words" counts the instruction text (the `prompt:` field).

| Role | File | Words | SHA-256 of the released file |
|---|---|---|---|
| Worker | `../engines/panel/config.yaml` | 1054 | `74007368c33d237dec28849ec1bd9cd24a2629edb3c01414e611213a88a117f8` |
| Assessor | `../engines/panel/agents/assessor/config.yaml` | 773 | `3acf9e258cf33a7dac2930a2b35d7e866549992480cca0f5696853e85c9439e5` |
| Judge, correctness | `../engines/panel/agents/assessor/agents/judge_correctness/config.yaml` | 589 | `fc1e3ed2d60efb85c61adb43799a529b59d1c5422247cb709fd05d8b95db8028` |
| Judge, completeness | `../engines/panel/agents/assessor/agents/judge_completeness/config.yaml` | 553 | `62b8c471c1ba0e08f04dca1951ce73c1af876d3c5515f741911b3793099fb491` |
| Judge, groundedness | `../engines/panel/agents/assessor/agents/judge_groundedness/config.yaml` | 568 | `9d9f10f1e14541d55d1eb7ec2b9ac84658d3315608fb65e074ed07ada49cce99` |
| Resolver | `../engines/panel/agents/resolver/config.yaml` | 774 | `3ff528d513c2b581bcc16f23b62ac19b7527ac831c4620f8199bf694db3253a4` |
| Anchor writer | `../engines/panel/observe/anchor_writer/config.yaml` | 67 | `1103f8e10bf598c7d07727df53aac22a0f25f56f3dfedcd2ee96818af8051e61` |
| Blind check | `../engines/panel/observe/blind_check/config.yaml` | 360 | `6f13e05a5f8855b10a444217592dc42cb65bb10111b878ef95d227b55b9461a9` |

### How they differ from the study's role files

| Kind of difference | Where | Places |
|---|---|---|
| The internal name replaced by `agentloop`, inside the instruction text. Almost all are the name of the run-state folder in a path the agent is told to read or write | worker 14, assessor 3, resolver 3, each judge 1 | 23 |
| The same replacement outside the instruction text (name and description fields) | worker, anchor writer | |
| Description lines that referred to other software, shortened. The description field is not part of the instruction text | worker, resolver, anchor writer | 3 files |
| YAML comments removed | all | |
| No difference in parsed content | blind check; the three judges apart from the name | |

After the name replacement the instruction text of each of the eight files is the same as the study's, character for character: the parsed files were compared (`../ENGINE_SANITIZATION.md`). A reader cannot repeat that comparison, because the original files hold the internal name and are not public.
