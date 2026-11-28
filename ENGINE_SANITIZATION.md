# The engine and run scripts: what was used, what was changed, how it was checked

This file covers `engines/` and `study_scripts/`. The run records under `study/` have their own list, `study/SANITIZATION.md`.

The originals stay with the authors. A reader of this repository cannot verify the original hashes below; they are listed so that a holder of the originals can check each copy.

## 1. Which code each set of runs used

Source of the engine: commit `7992782` of the authors' private repository, the commit the study protocols name. It was exported from the tagged commit; no history is included.

Two records tie the runs to that commit:

- `study/records/study/engine_snapshot_MD5SUMS.txt` lists the MD5 of the engine files as run for the first benchmark. All 25 values equal the files of the export (two files carry another name in that list, because the list is a released copy with the internal name replaced).
- Before the later self-check test (2026-11-27) the authors locked a checksum of the engine folder on the cluster (48 files, 45 hashed). The same checksum computed on the export gives the same value. The lock file is not in this release.

The protocols of the other benchmarks and of arm L state the same commit and "files unchanged". The run records of the earlier runs hold no per-run hash of the engine, so for the days between those two records the statement rests on the protocols.

| Runs | Engine | Runner and settings | What else differed |
|---|---|---|---|
| Treatment-effect task, arms A, B, C, M, H | commit `7992782`, unchanged | `dyn_arm.py`, letters S (A), F (B), N with MAXC=2 (C, M, H); role maps `roles_haiku_w.json` (M), `roles_haiku_all.json` (H) | Arms B and C ran on 2026-11-22, before the self-review mode (letter R) was added to `dyn_arm.py` on 2026-11-23. The study's saved copy of that earlier runner differs from the released one only by the lines of mode R |
| Data-quality audit, text-to-SQL, drug-safety pilot: arms A, B, C | the same | the same letters | The first seven text-to-SQL panel runs were made in a task folder without the gate program (a setup error reported in the paper); the panel arm was rerun in a corrected folder |
| Arm D, self-review loop (three benchmarks) | engine modules for dispatch and cost only; no role of the panel is called | `dyn_arm.py`, letter R, with D_TARGET and D_ROUNDS | Mode R was added to `dyn_arm.py` and two settings to `run2.sbatch` for this arm |
| Arm L, judges from another vendor (all four tasks) | the same commit | `dyn_arm.py`, letter N, MAXC=2, role map `roles_luna_j.json` | During this arm (2026-11-24) the launch script began to set a per-turn time limit of 3600 s, after the authors made the fixed 120 s wait of the agent runtime adjustable on the cluster. Which arm-L jobs ran with it is not recorded. The judges' access route also changed during the arm |
| Single pass of the judges' model (30 runs) | not the engine | a separate script calling the other vendor's command-line tool | That script is not in the study folder and is not released |
| Later self-check test, panel group (10 runs) | the same commit; folder checksum verified before every pair of runs | `dyn_arm.py`, letter N, MAXC=2, `run_inside2.sh`, `run2.sbatch` | none |
| Later self-check test, self-check group (10 runs) | the same | `dyn_arm_mw.py`, letter B, `run_inside2_mw.sh`, `run2_mw.sbatch` | `dyn_arm_mw.py` is `dyn_arm.py` plus mode B |

So every run that used the engine used commit `7992782`. The runner script and the launch scripts changed during the study in the three ways named above; the released copies are the versions on the cluster on 2026-11-27.

How the released run scripts were obtained: `dyn_arm_mw.py`, `run_inside2_mw.sh` and `run2_mw.sbatch` are the files of the self-check test; their SHA-256 equal the values locked before that test. `dyn_arm.py`, `run_inside2.sh` and `run2.sbatch` were rebuilt from those three files by reversing the recorded difference (`study/records/study5_selfcheck/new_scripts/DIFF_against_originals.txt`); the SHA-256 of each rebuilt file equals the value the lock file records for the file on the cluster. The gate program has the MD5 the protocols quote (it begins `2322a36d`). The plain agent's folder has the checksum the lock file records. The role map of arm L has the SHA-256 written in the arm-L plan (it begins `7fc820db`).

## 2. What was changed

Nothing but the following. No logic, threshold, rule or prompt wording was changed apart from the names.

| What was replaced | Replacement |
|---|---|
| the internal working name of the software, in every spelling: in code, prompts, file names, the run-state folder name and environment variables | `agentloop`, `Agentloop`, `AGENTLOOP` |
| the internal names of the engine folder and of the scheduler job | `panel`, `panel-run` |
| the account name and folders on the cluster | `/data/user/user/panel`, `/scratch/user/panel` |
| the default engine folder on the authors' computer, in the runner scripts | `~/panel/engines/panel` |
| two fallback paths to the gate program on the authors' computer, in the engine's test file | `~/artifacts/...`, `/tmp/scratch/...` |
| the address of the authors' data server | `https://data-server.invalid/mcp` |
| every code comment in Python, shell and YAML files (a first line starting with `#!` and scheduler lines starting with `#SBATCH` are not comments and stay) | removed |
| every docstring that no code reads (the module text of `executor_profile.py` is printed by the program and stays) | removed; a function left empty gets `pass` |

The replacement word is `agentloop` and not `panel` for a reason of behaviour: the runner of the self-check test refuses to send a prompt that contains the word `panel`, and the self-check prompt names the run-state folder. With `panel` as the folder name that run would stop. The released run records in `study/` use `panel` for the same folder.

Consequence for prompts: where a prompt names the run-state folder or the software, a rerun sends `agentloop` where the study sent the internal name. Counts of such places in the instruction text of the role files: worker 14, assessor 3, resolver 3, each judge 1, anchor writer 0, blind check 0. The fixed self-check prompt names the folder once.

Hand edits, made before the name replacement:

| File | Edit |
|---|---|
| `engines/panel/config.yaml` | description field: the clause comparing the worker with other software was removed |
| `engines/panel/agents/resolver/config.yaml` | description field: the two clauses comparing the resolver with other software were removed |
| `engines/panel/observe/anchor_writer/config.yaml` | description field: the sentence naming other software as the source of the prompt was removed |
| `engines/panel/engine/test_graph.py` | one fallback path to the gate program on the authors' computer (three adjacent string pieces) written as one placeholder path |

The three description fields are not part of the instruction text (the `prompt:` field) of a role.

## 3. What was left out, and why

| Left out | Why |
|---|---|
| `graphify-out/` (23 files) | a code-graph cache of a development tool; not read when the engine runs |
| `REMOVED-task-specific.md` | a development note; not read when the engine runs |
| `RULES.md` | an internal design document with the development history; no code reads it. Its MD5 is in the study's list of engine files |
| `engine/README-running.md` | instructions for the authors' own test environment, with paths on their computer |
| `.gitignore` of the engine folder | this repository has its own |
| the container image and the container entry script of the cluster jobs | bound to the authors' cluster account |
| the script of the single pass of the judges' model | not in the study folder |

## 4. Checks made

- **Python (13 files).** The syntax tree of the original, with docstrings removed and the name replacements applied to every identifier and string, was compared with the syntax tree of the released file with docstrings removed. Result: equal for all 13. For `test_graph.py` the comparison includes the one path edit above, because the replacement list covers it.
- **YAML (11 files).** The original and the released file were parsed and compared after the name replacements. Result: equal for 8 files; for the 3 files with a shortened description every other key is equal.
- **Prompts.** The instruction text of every role is a YAML value and the step prompts are Python strings, so both checks above cover them: they are the same text apart from the names.
- **Name collisions.** No replaced identifier or string becomes equal to another identifier or string of the same file.
- **Shell (4 files).** Syntax checked with `bash -n`; the difference to the originals was read line by line and consists of removed comments and the replaced names.
- **Tests.** Every self-test of the engine and of the gate program was run on the original and on the released copy with the same Python environment (Python 3.14, langgraph 1.2.19). No model was called.

| Test | Original | Released |
|---|---|---|
| `box.py` | 6/6 | 6/6 |
| `dispatch.py` | 15/15 | 15/15 |
| `validate.py` | 125/125 | 125/125 |
| `lookups.py` | 19/19 (exit status 1) | 19/19 (exit status 1) |
| `observe.py` | 9/9 | 9/9 |
| `meter.py --selfcheck` | 12/12 | 12/12 |
| `executor_profile.py selfcheck` | 18/18 | 18/18 |
| `test_graph.py` | 66/66 | 66/66 |
| `cyclecheck.py --selfcheck` | 57/57 | 57/57 |

The printed test logs of the two copies have the same lines once names, temporary paths, hashes and numbers are masked (the order of some lines differs between any two runs, because judges run side by side). `lookups.py` prints that all 19 checks pass and then exits with status 1 in both copies.

- **Stand-in run.** `python reproduce/offline_check.py` runs a made-up task through every arm with the released runner scripts and a stand-in agent runtime: 18 of 18 checks pass.

Not tested: any run with a real model, and the launch scripts on a cluster.

## 5. Files

| Released file | Kind | Lines, original to released | Name replacements | SHA-256 of the original | SHA-256 of the released file | Check |
|---|---|---|---|---|---|---|
| `engines/panel/config.yaml` | YAML | 142 to 141 | 15 | `d06a8041ea1bd3ad0f49653a3c2742aef4d724996a44af4eeb495d358e8a1715` | `74007368c33d237dec28849ec1bd9cd24a2629edb3c01414e611213a88a117f8` | key `description` edited by hand before the name map (listed below); parsed YAML equal after name map (other keys): yes |
| `engines/panel/tools/mcp/agentloop.yaml` | YAML | 15 to 7 | 7 | `70a25d7a52006aafad9f28fb9f9726153c45379d146e8d3d6e61584430a8e8be` | `1bf3b48d7eee0294d1505177effaa163f9a5716b06984b67f8a2876bd91796e9` | parsed YAML equal after name map: yes |
| `engines/panel/agents/assessor/config.yaml` | YAML | 131 to 127 | 3 | `9b1a1a8cb9de4257a033e4a226515c0fc864701df086a3c9c7453520acd788fa` | `3acf9e258cf33a7dac2930a2b35d7e866549992480cca0f5696853e85c9439e5` | parsed YAML equal after name map: yes |
| `engines/panel/agents/assessor/agents/judge_correctness/config.yaml` | YAML | 98 to 98 | 1 | `2ba35278a2e1a0fe06d357ed031fe6eaf95946af771cebe68c431a72848765dc` | `fc1e3ed2d60efb85c61adb43799a529b59d1c5422247cb709fd05d8b95db8028` | parsed YAML equal after name map: yes |
| `engines/panel/agents/assessor/agents/judge_correctness/tools/mcp/agentloop.yaml` | YAML | 14 to 7 | 7 | `20cd55c51f5642a679fcb116c201379cd893685bfb7eae11837ed75b15d8f4ab` | `bdcb68d86ef84ef068e6219263277fc6e5dd631b2b4320884e42e299fb9a3508` | parsed YAML equal after name map: yes |
| `engines/panel/agents/assessor/agents/judge_groundedness/config.yaml` | YAML | 95 to 95 | 1 | `1054e5a8635c232d8652b7f0ff959f0ce77775c09c13d2541086d2abe205913a` | `9d9f10f1e14541d55d1eb7ec2b9ac84658d3315608fb65e074ed07ada49cce99` | parsed YAML equal after name map: yes |
| `engines/panel/agents/assessor/agents/judge_completeness/config.yaml` | YAML | 92 to 92 | 1 | `42a3d38d1003189a16d787e7aac903406a0ea93938772dd67e5896e9e12ef0d5` | `62b8c471c1ba0e08f04dca1951ce73c1af876d3c5515f741911b3793099fb491` | parsed YAML equal after name map: yes |
| `engines/panel/agents/resolver/config.yaml` | YAML | 120 to 119 | 3 | `54dae0631161e8d41b16cfcf045d63ac46cd117b402d460949c5e01440d6333f` | `3ff528d513c2b581bcc16f23b62ac19b7527ac831c4620f8199bf694db3253a4` | key `description` edited by hand before the name map (listed below); parsed YAML equal after name map (other keys): yes |
| `engines/panel/observe/anchor_writer/config.yaml` | YAML | 25 to 24 | 0 | `cad13e40c5a99ceacfe8d20acc7abd1fc0df31620204cba85babae9c85065720` | `1103f8e10bf598c7d07727df53aac22a0f25f56f3dfedcd2ee96818af8051e61` | key `description` edited by hand before the name map (listed below); parsed YAML equal after name map (other keys): yes |
| `engines/panel/observe/blind_check/config.yaml` | YAML | 70 to 70 | 0 | `6f13e05a5f8855b10a444217592dc42cb65bb10111b878ef95d227b55b9461a9` | `6f13e05a5f8855b10a444217592dc42cb65bb10111b878ef95d227b55b9461a9` | parsed YAML equal after name map: yes |
| `engines/panel/engine/box.py` | Python | 166 to 139 | 0 | `ec8c0fc0e929c0a60c5894693b933c0c92b47b226adc266bc9306b3f56e57979` | `130768cc31ae0c805afa90e995ebaed35cb69a47b1e9646635184232b17940e9` | AST equal after docstring removal and name map: yes |
| `engines/panel/engine/dispatch.py` | Python | 508 to 374 | 7 | `d1e1a44004b2f75f62db6242093291d8b052d7a9ab834192137bfba84cab8222` | `d1704f6d003084cdf1c4d76932a75abb10ff19eb7d29a1e4b71948df95eddfef` | AST equal after docstring removal and name map: yes |
| `engines/panel/engine/executor_profile.py` | Python | 558 to 488 | 1 | `447a6125245c59cc623c647757d7e511ea5fe4e645da98af99ac80228655284d` | `58d936fa36ecaa589a06de062174c19b6198ab18db6125eadf875a47c60a2588` | AST equal after docstring removal and name map: yes |
| `engines/panel/engine/graph.py` | Python | 2068 to 1570 | 81 | `56de1d3275a25c8fb45dfad40f52f965d4cb52aff7d4f32b99938be422c608d0` | `e25d2a10db2347d0e59fc56db275ade7742b625d9f238ae121706947f1eac139` | AST equal after docstring removal and name map: yes |
| `engines/panel/engine/ledger.py` | Python | 127 to 105 | 6 | `06560d96489ca51e61d439f59cfb16ecedaa46add79203b054d130f7e22eaf89` | `8a41f93dea5e6f35e57618fb02f29ad720371c03b3138c93e43342dbbe1d72f5` | AST equal after docstring removal and name map: yes |
| `engines/panel/engine/lookups.py` | Python | 385 to 344 | 0 | `7cf71684facbdc2b1d9315cdea2ed5cd9c5bd305e9c89df5e361c7eb5799f4c4` | `9f2215912030e5c4721b4c0b5614201504d3f1f35fcd7365e52a3474a9035458` | AST equal after docstring removal and name map: yes |
| `engines/panel/engine/meter.py` | Python | 467 to 374 | 6 | `6770a0218506d492d5e07eb207dbab6d502269b18b9b7041843f2b7f9be17e2b` | `a82271348b1f7349ac651b8c4654a4a7ceb8ecfec5ff2a2c35bd678cc9c8ba75` | AST equal after docstring removal and name map: yes |
| `engines/panel/engine/observe.py` | Python | 458 to 341 | 6 | `8cf6eb388013a2f3975e5bfba3c2f91bfc8d27f8f3539da600b64ad783bdb9ee` | `9ba7e7f91c0848d760487c13049cf776fd99a4407b275435e2ec78daa3adfa2b` | AST equal after docstring removal and name map: yes |
| `engines/panel/engine/requirements.txt` | copied | 4 to 4 | 0 | `2e834ee1e662aa4e4ee20fbf276b20d7a09d79a425fa8f4e912a23c5f4788edc` | `2e834ee1e662aa4e4ee20fbf276b20d7a09d79a425fa8f4e912a23c5f4788edc` | byte copy |
| `engines/panel/engine/test_graph.py` | Python | 2031 to 1726 | 95 | `8ba2a10a6605393cc83edf4709efed678ef88fb9ed242e37c847d39129a2533c` | `014606de704d5c961ba6f71bb7464bb697b63689a4b011b44a7b8edf071f5a7b` | AST equal after docstring removal and name map: yes |
| `engines/panel/engine/validate.py` | Python | 1952 to 1440 | 91 | `c9af0792283c141e8df2597b36bf8b64bfd8a1c0609c00fc00b08af49b13f004` | `ba7daba0219a757146525dab29d03aaf7a559f7470e896097810f5868a211f39` | AST equal after docstring removal and name map: yes |
| `engines/lg-evidence/cyclecheck.py` | Python | 991 to 764 | 12 | `887bba7f40cacefa94246060ad2e86910896b2f8a62f8c1053e3a7708f4edee1` | `dceb3663e2643d6f59aed8c03a67c45f40d595ef1a2c55236f6a20eef64f768d` | AST equal after docstring removal and name map: yes |
| `engines/plain_single/config.yaml` | YAML | 25 to 25 | 0 | `d497b94d06d249288c32d29035c2dbd0119fb0dc16aa4289d0d4e63c81872315` | `d497b94d06d249288c32d29035c2dbd0119fb0dc16aa4289d0d4e63c81872315` | parsed YAML equal after name map: yes |
| `study_scripts/dyn_arm.py` | Python | 227 to 219 | 13 | `fddc8a6c5653e084703477ee3db3c0ce5abf096bc56012cfd6410bbec0f8749c` | `d374a5d83c7dcff4df812eccb1f64eae035909898ca5ce567fb7683a6305586a` | AST equal after docstring removal and name map: yes |
| `study_scripts/dyn_arm_mw.py` | Python | 256 to 246 | 15 | `de460549f6f3333b37eba5b51914e5076baac46c83c199b78d55de7445cb858e` | `918a19c025def11b2bce17ed1292dc557a4956d25db3dce834b4163d9d5fe402` | AST equal after docstring removal and name map: yes |
| `study_scripts/run_inside2.sh` | shell | 39 to 37 | 9 | `827109b5f7e8d103039c44ba51d0bbb6a09cb28f53484dff6309acd95aba4ae5` | `2eae55e8f16691db957b0aec0fe00a6977dcf76b06535db3f3315f487be0a453` | comments removed, names replaced |
| `study_scripts/run_inside2_mw.sh` | shell | 39 to 37 | 9 | `bd65047f5bf351c42c5aa1485de84a89f7b97e4f890fcb66e748af7405bae782` | `8f87ec9f59501b8bacbfd1f0018c08c829bba5fd80cd52fa8085a66670d03fea` | comments removed, names replaced |
| `study_scripts/run2.sbatch` | shell | 11 to 10 | 5 | `f30ec0044ca3e035acf0ae8fb57ec713d874d03f38c8469e45f7cdbcd9df58fa` | `f94c8c41756174340759ef7a46d746f74fb3b32d9028e378a499ad7a2ff3f126` | comments removed, names replaced |
| `study_scripts/run2_mw.sbatch` | shell | 11 to 10 | 5 | `438f3fadc5cc122281953f436054739648d90eb0492deb2fd535d4f0898693b5` | `0ae3e33826f6040e5e01cba25f7e690256d1a9e4ff4734e74bda433fcf787b38` | comments removed, names replaced |
| `study_scripts/roles/roles_haiku_w.json` | copied | 1 to 1 | 0 | `58b6539d6352b2a0affac4ee558d8c25df85758514849e835de0e9c02f1db086` | `58b6539d6352b2a0affac4ee558d8c25df85758514849e835de0e9c02f1db086` | byte copy |
| `study_scripts/roles/roles_haiku_all.json` | copied | 1 to 1 | 0 | `999c26384509872d9e0614b5563dc411f0097c315674de02effa837b53f4e222` | `999c26384509872d9e0614b5563dc411f0097c315674de02effa837b53f4e222` | byte copy |
| `study_scripts/roles/roles_luna_j.json` | copied | 2 to 2 | 0 | `7fc820db9e9d36a840cac63d4cddcfecfee743a6f7a9fd92a542f9c1f08d558f` | `7fc820db9e9d36a840cac63d4cddcfecfee743a6f7a9fd92a542f9c1f08d558f` | byte copy |

The original of each file under `engines/panel/` is the file of the same path in the export (the two data-server declarations had the internal name as file name). The originals of `engines/lg-evidence/cyclecheck.py`, `engines/plain_single/config.yaml`, the runner scripts and the role maps are the files named in section 1.
