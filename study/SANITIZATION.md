# Copies that differ from the study's original files

The study's original files stay with the authors. Copies here were edited before release by the fixed list of replacements below and nothing else. No number, score, count, date, time, cost or rule was changed. **The hash of a changed copy does not equal the hash of its original**, so a hash of an original that is quoted in the paper, in a protocol or in a log cannot be verified on the changed copy. Both hashes are listed here so that a holder of the originals can check each copy. The listing is the authors' own statement; a reader of this folder alone cannot verify it.

## Replacements

| What was replaced | Replacement |
|---|---|
| the home folder and the local study folder of the person who ran the study | `[home]`, `[study folder]/` |
| folders on the computing cluster (they hold an account name and an internal project name) | `[run root]`, `[job folder <job number>]`, `job-<job number>`, `[cluster folder]` |
| the account name and numeric user id of an unrelated cluster user named in a pilot note, and the words naming that account's kind | `(another account on the cluster)`, `(another account, not ours;`, `[user id removed]` |
| names of compute nodes | `[node]` |
| the address and identifier of a local session, in log lines | `http://127.0.0.1/[local session]` |
| the numeric user id of the study's cluster account, in the scheduler listing (`CANCELLED by ...`) and in a folder name inside log lines (`CANCELLED by 0`, the system, is unchanged) | `[user id]` |
| the name of the computing cluster, and the words naming the authors' laptop | `the cluster` (`a cluster`, `The cluster's`), `the authors' local computer`, `the local scorer` |
| the address of an unrelated connector service, in tool error lines of two logs | `https://[connector host]` |
| in `analysis/make_figures.py`, the default folder of an optional figure-audit helper on the authors' computer (the helper is not in this release; the script already skips it when it is absent) | `figure_audit_scripts` |
| in `analysis/make_figures.py`, the one line that sets the folder of the records | the folder `records/` of this release |
| the internal name of the code tag and of the code branch (the commit number beside it is unchanged) | `[code tag]`, `[branch]` |
| the internal working name of the project and of the software, in every spelling, also where it is part of a folder or agent name | `panel`, `Panel`, `PANEL` |
| the name of an internal review assistant and the file names of its notes | `an internal reviewer`, `[internal review note]` |
| in `records/study/PROTOCOL.md` and `records/study/DEVIATIONS.md`, the words saying where the first single-pass arm of protocol version 2 came from | `runs made outside this study`, `nothing from outside this study is used`, `anything from outside this study` |
| in execution logs: free text written by a model, and tool output that is not a status line (see "Reduced logs") | `[text removed: written by a model]`, `[line removed: tool output]` |
| network addresses of the run's local server, in job logs | `http://[address]` |
| in the driver log of the later self-check test, the listing of the account's other queued jobs (unrelated job names) | `[queue listing removed]` |
| in the selection records of the later self-check test: the text describing each integrity check, written by a model | `[text removed: written by a model]` |
| in the plan, the two prompts and the per-run table of the later self-check test: folder names and internal names, replaced in the study folder's copy before this build (the original listed below is the file as used in the runs) | as in the rows above |
| in selection records: the text of closing concerns and of integrity notes, written by a model (their ids, lenses, kinds and outcomes stay) | `[text removed: written by a model]` |

The row about the first single-pass arm rewords a reference only. The deviation it belongs to (the single-pass arm was run fresh after two other arms had been scored) is stated unchanged in both files.

## Reduced logs and selection records

An execution log (`engine.log`) is a list of time-stamped status lines written by the runner's code, mixed with some text written by a model (a restatement of the task, a list of things the judges could not check, a description of the alternatives tried, examples quoted from the task or the data) and with a few lines of tool output. Model text can quote task text or data values, and it cannot be reviewed line by line reliably. It was therefore removed by line type, not by searching for words: for the line types listed in the build rule, the part after the fixed words is replaced by `[text removed: written by a model]`; a line without a time stamp is kept only if it is one of four known runner messages and is otherwise replaced by `[line removed: tool output]`. Every status line, time stamp, count, verdict, hash and cost stays. In a selection record (`selection.json`) the text of each closing concern and of each integrity note is replaced in the same way; all other fields are unchanged.

## Records of the later self-check test

The records under `records/study5_selfcheck/run_logs/`, `run_scripts/` and `new_scripts/` come from the authors' run folder of that test, for all 20 runs. Execution logs and selection records were reduced as above; in these selection records the text describing each integrity check was removed as well. After the reduction every line of an execution log, a job log, the driver log and the job table must match an allowlist of line shapes (the line with every number, hash and program file name masked); a line of any other shape stops the build. Seal, lineage, cost and session records hold hashes, counts and role names only. The delivered row files are not released; their SHA-256 hashes are in the seal records (`work.observe/sealed/v1.json`, `v2.json`, entry `flagged_rows.csv`). The plan, the two prompts and the per-run table of this test had folder names and internal names replaced once before this build; for these four files the original hash listed below is that of the file as used in the runs. The hash of the cycle-2 prompt printed in the self-check execution logs is the hash of the original `EXPECTED_SENT_PROMPT.txt`, not of its released copy.

## Files with a recorded hash

| Released copy | Where a hash of the original is recorded | Recorded hash | SHA-256 of the original | Equal | SHA-256 of the released copy | Replacements in this file |
|---|---|---|---|---|---|---|
| `records/crossvendor/PREREGISTRATION_L.md` | the paper (supplementary notes) and addendum files | `06b6863cf7726ae1c0067099517be4b1b65316ab483e7cea7f40f4d29d452005` | `06b6863cf7726ae1c0067099517be4b1b65316ab483e7cea7f40f4d29d452005` | yes | `36643622e87e473b9fc51cc7c80a92b87dc5095ec66a64351f66aca30953352c` | the name of the computing cluster x 3; the internal name of the code tag and of the code branch x 1; the name of an internal review assistant and the file names of its notes x 3 |
| `records/crossvendor/PREREGISTRATION_L_ADDENDUM_1_2026-11-24.md` | none recorded for this file | - | `9b03b5dc4fb85510de112366b995907ed105e8831d1598b58e480e27494878bb` | - | `6dbc491af0c42c88c769af506ab7038c1ebcf6fce71022fd72e7b5e0b46cc38d` | the name of the computing cluster x 1 |
| `records/crossvendor/PREREGISTRATION_L_ADDENDUM_2_2026-11-24.md` | none recorded for this file | - | `973b7ba530d39f59c5f227240a7a3467fa6b8911eca7656986291c1d79bb09a3` | - | `973b7ba530d39f59c5f227240a7a3467fa6b8911eca7656986291c1d79bb09a3` | none (byte for byte) |
| `records/crossvendor/PLAN_LUNA_SINGLE_PASS_2026-11-25.md` | `PLAN_LUNA_SINGLE_PASS_2026-11-25.sha256` beside it | `be6126c0b316410a35b6c6b621038ad2bf5eea3658a14f428910d2c9d28bc3f3` | `324b0a871a0f23723333b13cf441cf5b1806946c5deaf103b0872bbec5e6728a` | no for the whole file; yes for its first 1407 bytes (see below) | `324b0a871a0f23723333b13cf441cf5b1806946c5deaf103b0872bbec5e6728a` | none (byte for byte) |
| `records/crossvendor/roles_luna_j.json` | the frozen plan of arm L (role map) | `7fc820db9e9d36a840cac63d4cddcfecfee743a6f7a9fd92a542f9c1f08d558f` | `7fc820db9e9d36a840cac63d4cddcfecfee743a6f7a9fd92a542f9c1f08d558f` | yes | `7fc820db9e9d36a840cac63d4cddcfecfee743a6f7a9fd92a542f9c1f08d558f` | none (byte for byte) |
| `records/study5_selfcheck/PLAN_matched_worker_2026-11-27.md` | the plan's own hash file, held by the authors | `c1428d9a683fbbe1e3b23604536ca808b89585cd46ce9a17d39e28696ccc94f8` | `c1428d9a683fbbe1e3b23604536ca808b89585cd46ce9a17d39e28696ccc94f8` | yes | `d04cfacfe1115dac5025d5bba8305b7076e9296de70d48a55e0e3001e8b9d6df` | folders on the computing cluster x 6; the name of the computing cluster x 1; the internal name of the code tag and of the code branch x 1; in the plan x 1 |

The released copy of each file in this table differs from its original only by the replacements named in its last column (the number after each is the count of places). A copy with no replacement is byte for byte the original, so its hash can be checked here.

The plan of the single-pass check: the hash recorded beside it is the SHA-256 of the plan text before a note dated 2026-11-25 00:10 was appended to the file after launch (the first 1407 bytes, up to and including the line break that ends the last line before the blank line and the note). The file here includes that note, so the hash of the whole file differs from the recorded one. The hash file itself is a changed copy: the folder path printed after the hash was replaced.

The two addenda state the hash of the frozen plan. That hash is the hash of the original frozen plan, not of the released copy.

## Copied byte for byte (187 files)

```
49a8cae9243ff1d4a237cecc5901ceb47df1aefcbaecf24cb3a4441072df539c  records/armD/costs_D.csv
d7f0df15aba60c0dfb9c84bf700c6b361229a5c8a99049c19ba16f8dfa2c4e93  records/armD/hab_scores.txt
8a48828618c4a08efa7f7a3df79c24deee75180ff2f7045413b4c80a5181444d  records/armD/rwe1_answers/d01.json
eb16722a16acb8987e037d52c7b4764248bf4b17719268ab45617055f1fe0a77  records/armD/rwe1_answers/d02.json
f6a3e08a3a30fa9bc6eca539e926f0a09ffcb4063b53bdd54b84c8ab56e7d012  records/armD/rwe1_answers/d03.json
d157a5405893696fadc95024ca8c39cb1cfcf9cddf074e5b593ad1c0046fefd4  records/armD/rwe1_answers/d04.json
40f1877bf146ad1baafdffda641e4f3972a5e73fd138d29ab167d506b8813171  records/armD/rwe1_answers/d05.json
3430bbe938e8489301dee0c46d5c91e93c1615e1b4940ebefdc88d3f1dcb3301  records/armD/rwe1_answers/d06.json
b3b5f313584b5c3d627e64c71356603afff953dc30fcfee5fffb76756805c8c0  records/armD/rwe1_answers/d07.json
73556b919c8cf00eb0ba48d7ad14278bafb8f310de780ecb5b3f54bc9143dc2a  records/armD/rwe1_answers/d08.json
297d26eb4ee4ea30ff9eb513a4e4589a899bfcf0906660d84ec11fe11bf10afd  records/armD/rwe1_answers/d09.json
87e5a4e98f6bbfe6692f82e3840d92285f39393205e9f81f5856d1deaa8de6c1  records/armD/rwe1_answers/d10.json
afce8120b26e1a6eaad62054b81746cf7fa728f6e8c9895751ca02eca280cc17  records/armD/sql_scores.txt
324b0a871a0f23723333b13cf441cf5b1806946c5deaf103b0872bbec5e6728a  records/crossvendor/PLAN_LUNA_SINGLE_PASS_2026-11-25.md
973b7ba530d39f59c5f227240a7a3467fa6b8911eca7656986291c1d79bb09a3  records/crossvendor/PREREGISTRATION_L_ADDENDUM_2_2026-11-24.md
69dd75b20e6ecb5549dde29abf0ae891f6c61fe3111e097fc67e0fc5caa283ca  records/crossvendor/RESULTS_L_confirmatory_2026-11-24.md
d05029789483542a56c1589e8442221b65202a22c907e0ae5ea9926f56d4f20c  records/crossvendor/excluded_drafts_scores_2026-11-24.csv
f864db1e18112767594d869991adf8989bdcaa83a37b0e904d2c1b5f8e8697d9  records/crossvendor/for_author_L_v2_drag_this/to_score_L_v2.csv
c57d2e421ff403eaa5cc9a20a54084a3e126c985335a91bf4ba288833c58ebd0  records/crossvendor/for_author_luna_single_drag_this/to_score_luna_single.csv
15d78d7cdafb155a9d5e8c2e3df5f6f6208c585d1de9bad93b558ce9e90e2df3  records/crossvendor/luna_single_scores_2026-11-25.csv
50c4569d40240db7d657f57d0ea6e46be5052a6f9f266979153f3714fe040f51  records/crossvendor/paired_first_vs_delivered_2026-11-24.csv
7fc820db9e9d36a840cac63d4cddcfecfee743a6f7a9fd92a542f9c1f08d558f  records/crossvendor/roles_luna_j.json
0a72493b932b7b37d6e18bb5bc07561665ff5c87a49fd6b7113d7570cb3dda37  records/crossvendor/run_logs_L/TY-hab1-l22@luna_j/cost.json
a7d99aefedab26002114be273987f58f036a9e97a77a0511f8376d6eeb0be5d8  records/crossvendor/run_logs_L/TY-hab1-l23@luna_j/cost.json
9d6ad814f691412eea2e105e34e89189e370550a01d15587499d5e41a5dedce0  records/crossvendor/run_logs_L/TY-hab1-l24@luna_j/cost.json
ec079b4acbaeb9655348827b3e81060aa2ec5371521e7e2076f637df5ed0b6f0  records/crossvendor/run_logs_L/TY-hab1-l25@luna_j/cost.json
ec079b4acbaeb9655348827b3e81060aa2ec5371521e7e2076f637df5ed0b6f0  records/crossvendor/run_logs_L/TY-hab1-l26@luna_j/cost.json
ec079b4acbaeb9655348827b3e81060aa2ec5371521e7e2076f637df5ed0b6f0  records/crossvendor/run_logs_L/TY-hab1-l27@luna_j/cost.json
ec079b4acbaeb9655348827b3e81060aa2ec5371521e7e2076f637df5ed0b6f0  records/crossvendor/run_logs_L/TY-rwe1-l01@luna_j/cost.json
18f90233117177bf5e664648f36aca4184ab16aa8137ca6e349253d6bbd7d351  records/crossvendor/scores_L_interim_2026-11-24.txt
73abfa3d2185d8e97f2a602dac4ed2e305c3920659f06418b7db17b900296007  records/crossvendor/scores_author_L_v2_rwe1_raw.csv
0ef10d48a66d797734ac72bd3287520fd8e00dff29e28e313a8f5c68dca9ac88  records/study/CORRECTIONS.md
018e1f6d1f289019c96174b87b3cbe9b664b1ab59026afde822a1b30dfa81486  records/study/ORDER.csv
30a4f9be600be356ae6b9654b00e919a1b2ac5001b12bc715da3897bdf6ca329  records/study/results/answers.csv
3a9f41ae46a144324c0c9cefe01a7a6f71f32ad3bd88debccc4ba98c069039ba  records/study/results/armA_runs.csv
d4028f0fa7f3d8e654bc6eaafa31218fea64600a3cfb199454a1fa7665abf6cb  records/study/results/armB_runs.csv
2463bf52a1fdff3b14144c20bd9ab9aa43ab6bca7aa0b6d5ae910b50967fac09  records/study/results/armC_runs.csv
d820c4883d8d4481742aeaf1594858b84532909e4ba455707a44da84b6afdf31  records/study/results/armH_pilot.csv
d5ebaa4580f9ef4b366138b90653c53c445aea6b39564694b86d30a683836b49  records/study/results/armH_runs.csv
45fa0dcb3749e24b50b5efc5917eab97023da2f6dadbe10d7dfd63d94e0f2064  records/study/results/armM_runs.csv
b08f3f6e6e50aa25da9e7e996cdde5bfde36eed68090ae128c2192ded767758e  records/study/results/scores_mapped.csv
bbc0a38e528ae9a6371ca12a3fc0570b8117131b051abf4847dedf3aabf3c352  records/study/results/scores_mapped_haiku.csv
90d7c8d194c7b94faab7716ae4cba99e930bbbea657036544271f02e96d6e3b8  records/study/results/scores_returned_v2.csv
98f4593ce8bf754ea16a314ce7a331dcbc4ed852adcbb32589467f918af46278  records/study/results/scores_returned_v3.csv
3a7b01d462f84e7ba9fe147074a72b188f3ca5dc7e58fc8260d1cbd506f732f7  records/study/results/scores_returned_v4.csv
22add1e3f7d5d623ffd24d515f9f1fb075d31d75ba64bdaebd3a6617c2693542  records/study/results/scores_returned_v5.csv
f5da06af961ab0f0c32f089c220c758149701a719344ccae62a5b575210bc761  records/study/results/to_score_v2.csv
c36f4c3cbefb7749000239ff4c378de4783d692c3a658de23da4af47004b9fbb  records/study/results/to_score_v3.csv
4a6ffbca19b93dd13187e231e1d8b8767980d3058f640f0f3499f7c3ae0be943  records/study/results/to_score_v4.csv
0eccf219712311e30994e3b2ec1723ef5dbb0fbf7c1b5fb3d55a16b7bf579cff  records/study/results/to_score_v5.csv
308915ac64f979fa6ab8ef6fef71ffb1a8b56b4d8473a18f283b6e284adb85a0  records/study/run_logs/TY-rwe1-a01/work.observe/cost.json
504cc6fbc6f078ab821db94e378811c0562a8a0b0834206e1e93c6c90cf1b9d5  records/study/run_logs/TY-rwe1-a02/work.observe/cost.json
3271dfd5ffbca49173cc467bab4aaa93da8f16266785889fca6ea2475d8f1eb1  records/study/run_logs/TY-rwe1-a03/work.observe/cost.json
f544ac4aae946d10d66eaedad39c250baaad7130db0971f55fa6cd1c802e9c36  records/study/run_logs/TY-rwe1-a04/work.observe/cost.json
7e6173dd574b68f101645aa3b018b6e31972890d2014a274d37bc11d6b4dbb76  records/study/run_logs/TY-rwe1-a05/work.observe/cost.json
9c1de049ad9a3d5afbe00a98425c4684cdc8cbf707f98df9dd4529ed3d5b08f4  records/study/run_logs/TY-rwe1-a06/work.observe/cost.json
7267db7775d61ec0b04cf4c03298ca5ac1049ec8d3c145340cdbeffe22bafe81  records/study/run_logs/TY-rwe1-a07/work.observe/cost.json
7195fc736cbd718d03241c59402bb5e422bba1fe5adb5827d44ddd4591256af0  records/study/run_logs/TY-rwe1-a08/work.observe/cost.json
b110cbb01bc06a30b28c4684d85b718054fc119612875fdcadc8d067ed0c5aee  records/study/run_logs/TY-rwe1-a09/work.observe/cost.json
32810a5dbe9080f0c1530ef89021e559d18b7f8a757557aebdb3fb9c01d0e204  records/study/run_logs/TY-rwe1-a10/work.observe/cost.json
9da79375407213ac18b9d6c111843a6b200ca3aee258a7dd2beefba7b619c4fb  records/study/scheduler_record_six_jobs_2026-11-28.txt
2cfcecaeca065abdde78d8832a227d94f247a28e46b9c5ab54ef922a4a10695d  records/study2_HAB/inputs/SHA256SUMS
2621298a78f912d5a5a063b02faec5c3e9d1c7ae8ee7fbfbc8974104ed6459b8  records/study2_HAB/results/HAB_runs.csv
97c8d4b56afc15623759554bc61b44194f868f28599bdb044117e1c32744e529  records/study2_HAB/results/HAB_runs_10.csv
0d425f7b155e1c4872336ad0285048d2818fb34ab79f48f0a952d725d3d83b66  records/study2_HAB/results/scores_raw.txt
710753c42d464d618ae7c216885510c8805d1556a3e1a1e2b462396eddaec6da  records/study2_HAB/results/scores_raw_ext.txt
c3ac80e297b9876e4897e79378a81561aa3d1d00c0cd345d88235c0c9fe46c5d  records/study2_HAB/run_logs/TY-hab1-a01/cost.json
92cdae7a516c788776a53d8bf4dc4561aa80e50ff0d6e89d2cb42c71779dcfc3  records/study2_HAB/run_logs/TY-hab1-a02/cost.json
46839646ec13af6bcf6c17bf22af82aa9778521dbbbe9beb84490140ae99c575  records/study2_HAB/run_logs/TY-hab1-a03/cost.json
fbfc37b0c5d8e19e90f8d47d376b203a08500ecef09b87feee561e85ea85f2c5  records/study2_HAB/run_logs/TY-hab1-a04/cost.json
8058c2757695d9d2d9e7ff8b6a1b1f889d84fc067db80b9d4ac2fa788c1bc9f8  records/study2_HAB/run_logs/TY-hab1-a05/cost.json
314b9b8ba29a892782db8bfd4f84638f5e0fb750fc9c40290e1592a552f4a055  records/study3_EHRSQL/inputs/SHA256SUMS
6fbb88c0b92478b8edf4839ed2e06c0061a086272cdf10bdbc211717716d3eba  records/study3_EHRSQL/inputs/sample_ids.txt
5ca07d06a259087d905b8d60774f5c1c0c2950d8732d3f580db309a4cb3c4926  records/study3_EHRSQL/inputs/task.md
6980ab147084b1111128d17156da90e8263cb72f32ad0e79141db5f4aa91a391  records/study3_EHRSQL/results/EHRSQL_runs.csv
031fd5302dcb90f2d0a2484bcf90db999c3b03580788e89eae52cdca9b116d15  records/study3_EHRSQL/results/scores_raw.txt
eb107f8e98d86875018caa6dbf9449a38dde3f2bda4002866d5537257a328435  records/study3_EHRSQL/results/scores_raw_ehrsql2_panel.txt
7712211e894c1c9ac8310e5fadde5ec5dfc3caef3adbf76cedfd294e1655d0da  records/study3_EHRSQL/results/scores_raw_ext.txt
d3dcb4efb171267fe9014a8b013851f3d83ed482b4e5953112d94c8e3caea168  records/study3_EHRSQL/run_logs/TY-ehrsql1-a01/cost.json
cdf17efb3a92405070d1d9f3a8168640bed3864077f08a5433f6f5a07b8075f1  records/study3_EHRSQL/run_logs/TY-ehrsql1-a02/cost.json
413422802c46f6edbb73a3de7a3f2774ed77a66abb015ff1850fec08f6a0b3ea  records/study3_EHRSQL/run_logs/TY-ehrsql1-a03/cost.json
a68b1e88823f3b89aceced88a50ae0e5c1a856cc87da92967e03f526c5a9d3f0  records/study3_EHRSQL/run_logs/TY-ehrsql1-a04/cost.json
81c99b55c0b3ca7f8c1a11d96ef6b42203385874b8d001764fabf1166770050f  records/study3_EHRSQL/run_logs/TY-ehrsql1-a05/cost.json
8b8415a990943072b8dfd3f424ce649aff251f05e7652c603bf5af99635fe325  records/study4_FAERS/inputs/SHA256SUMS
a86ceba3b6fdd333d7615f2095344b36c4d1220c166919d7fc44b88f39d7371c  records/study4_FAERS/inputs/SHA256SUMS_masked
3b9396a14b19965f060cbc01ec52dee9b47b3abf0bb71d208808e54adffee9cd  records/study4_FAERS/results/MASKED_PILOT_NOTE.md
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwa01/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwa01/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwa01/work.observe/lineage.json
c8b9f7a1580c805e0cacc040fb44c288e6c65a8e66aa0157a286b453dd9f0b8c  records/study5_selfcheck/run_logs/TY-hab1-mwa01/work.observe/sealed/v1.json
6e972faa447d47a150636b2afa71a41d402ad74ff30c794b394d0070fb62173d  records/study5_selfcheck/run_logs/TY-hab1-mwa01/work.observe/sealed/v2.json
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwa02/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwa02/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwa02/work.observe/lineage.json
1fbb3ce339f55036c656fa2fe9e9fefc3f2d601306ba449f75ef9d2855beb2ad  records/study5_selfcheck/run_logs/TY-hab1-mwa02/work.observe/sealed/v1.json
383f08dc2a2437dcde21b4f704a413a32279eddb6c15e29af2c5815ff42ed2e8  records/study5_selfcheck/run_logs/TY-hab1-mwa02/work.observe/sealed/v2.json
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwa03/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwa03/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwa03/work.observe/lineage.json
8d3e8e69136c21404e24baf629cc3643d83d88cd1a024f06241f5cfb80cd7682  records/study5_selfcheck/run_logs/TY-hab1-mwa03/work.observe/sealed/v1.json
572cbfc3e8d6e6f0decc4f0f3fd55bffb47afa0ffee552a965507c021e33f7b5  records/study5_selfcheck/run_logs/TY-hab1-mwa03/work.observe/sealed/v2.json
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwa04/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwa04/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwa04/work.observe/lineage.json
1ac84b939c3b79a1ebe85df09469f6360ff0a72b3718f27453fe12b936e45f6f  records/study5_selfcheck/run_logs/TY-hab1-mwa04/work.observe/sealed/v1.json
0c5598933cb4672f7f8a1d3add738545cad132cf3d97a2820c3a44a90d3c3340  records/study5_selfcheck/run_logs/TY-hab1-mwa04/work.observe/sealed/v2.json
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwa05/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwa05/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwa05/work.observe/lineage.json
616694472b2b4251541a6f499260fe8c4bc13c1d0448d0f670ff59272c29ec1a  records/study5_selfcheck/run_logs/TY-hab1-mwa05/work.observe/sealed/v1.json
cda97302c174581003c0523a176df7b419204060916f3b64377d76c29efc3dfd  records/study5_selfcheck/run_logs/TY-hab1-mwa05/work.observe/sealed/v2.json
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwa06/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwa06/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwa06/work.observe/lineage.json
95e67dc6d753b68ff755dda2a4fc8d166d9de088d8168907b368321cebc064f9  records/study5_selfcheck/run_logs/TY-hab1-mwa06/work.observe/sealed/v1.json
78811812a4e70bd3d17b619b637d2a4b7412697301563a77cc399381a0258ceb  records/study5_selfcheck/run_logs/TY-hab1-mwa06/work.observe/sealed/v2.json
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwa07/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwa07/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwa07/work.observe/lineage.json
11afa65da2af40f7ec3033c09d2f66a64860d9960163ed148bc9ca091342023f  records/study5_selfcheck/run_logs/TY-hab1-mwa07/work.observe/sealed/v1.json
aea6208b712a0db885a7e75079d00b546c6fd0d4b6d6714c5eaeb33eb6e6741c  records/study5_selfcheck/run_logs/TY-hab1-mwa07/work.observe/sealed/v2.json
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwa08/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwa08/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwa08/work.observe/lineage.json
55c1d7891706c8ef78683b5110be1203d5a0e7e90aa696eac12a906f35ff42eb  records/study5_selfcheck/run_logs/TY-hab1-mwa08/work.observe/sealed/v1.json
2903be63d34e8a1c8c1b0941faaa37dc2fdb0a181978677b4d20396dbcfeb94c  records/study5_selfcheck/run_logs/TY-hab1-mwa08/work.observe/sealed/v2.json
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwa09/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwa09/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwa09/work.observe/lineage.json
35b01d69e4874c116b9d1a37be000e562d0a3ddbfeb109886103881df32539fe  records/study5_selfcheck/run_logs/TY-hab1-mwa09/work.observe/sealed/v1.json
695d18090232d6e00b461dd8dc437c0a596a1d536d3ad561126480bfe25bffe6  records/study5_selfcheck/run_logs/TY-hab1-mwa09/work.observe/sealed/v2.json
ebe229a9933e4542ab5f9e20c54ac2af8ef3e475a81d05075077c45d10892913  records/study5_selfcheck/run_logs/TY-hab1-mwa10/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwa10/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwa10/work.observe/lineage.json
6dbe74e8738d64ebeb48a41f4a99432c695e533a90c71904d907e833bee02470  records/study5_selfcheck/run_logs/TY-hab1-mwa10/work.observe/sealed/v1.json
3ba3935839a9da095119e8a66bf7ef51ec01a37863c7c98067985d8407785790  records/study5_selfcheck/run_logs/TY-hab1-mwa10/work.observe/sealed/v2.json
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwb01/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwb01/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwb01/work.observe/lineage.json
fdf2a40204a2677e546b7a1af35fd9dffa34a916c35ec97119cbb8c28257e714  records/study5_selfcheck/run_logs/TY-hab1-mwb01/work.observe/sealed/v1.json
9eb31edd9c80398b2a91aaeeb26e857067b29c6f079adc51dcae07a4f894f862  records/study5_selfcheck/run_logs/TY-hab1-mwb01/work.observe/sealed/v2.json
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwb02/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwb02/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwb02/work.observe/lineage.json
bb6c53dea6d29358579a6032cb3fd2bb8643ceff405cd30ce699989dbf129399  records/study5_selfcheck/run_logs/TY-hab1-mwb02/work.observe/sealed/v1.json
06206fda44106a12633373b16da1b37209f1582efda63d6396b838e73b007f6b  records/study5_selfcheck/run_logs/TY-hab1-mwb02/work.observe/sealed/v2.json
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwb03/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwb03/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwb03/work.observe/lineage.json
35c95d6c105773f60ebb9fab08bdfe7462548ff4597274bec11a515ef96f2e67  records/study5_selfcheck/run_logs/TY-hab1-mwb03/work.observe/sealed/v1.json
41d574e9e1d2825b2f8b87b8927fe4290027f48b6737959adc810c630a6f930e  records/study5_selfcheck/run_logs/TY-hab1-mwb03/work.observe/sealed/v2.json
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwb04/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwb04/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwb04/work.observe/lineage.json
3be4465cd994299b2a71d6e4e8018ff8cc7d5838046104c465c74f1caba7e3b4  records/study5_selfcheck/run_logs/TY-hab1-mwb04/work.observe/sealed/v1.json
7e3ad7924d97d0f1860fac94857a8b947462f7beb043f6cfabd738b018b13e9c  records/study5_selfcheck/run_logs/TY-hab1-mwb04/work.observe/sealed/v2.json
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwb05/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwb05/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwb05/work.observe/lineage.json
b6c3cb34b853a126b4133b63a5ecd816bfe8ac9d1283297aece65629d742176a  records/study5_selfcheck/run_logs/TY-hab1-mwb05/work.observe/sealed/v1.json
4762b50b61b3115981fda05a8a1df2316d399945db3aec759857f2a452c5991b  records/study5_selfcheck/run_logs/TY-hab1-mwb05/work.observe/sealed/v2.json
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwb06/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwb06/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwb06/work.observe/lineage.json
5a8659f89adf746ab5ab9b04a3c1daa6d96e93cccd2b967caf5bab4720f6545e  records/study5_selfcheck/run_logs/TY-hab1-mwb06/work.observe/sealed/v1.json
d2597bc8393d1778f1441303d1c04ba014716cb3f9f23d4b0eca340362001298  records/study5_selfcheck/run_logs/TY-hab1-mwb06/work.observe/sealed/v2.json
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwb07/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwb07/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwb07/work.observe/lineage.json
4c4a3fb24025f59237a034362333c915b840845ea7c4f94a30b96c79edfdae27  records/study5_selfcheck/run_logs/TY-hab1-mwb07/work.observe/sealed/v1.json
71b8afa439792ab9ce2528e46a7b23e877bd5ce3919e2076355c6c43b6440234  records/study5_selfcheck/run_logs/TY-hab1-mwb07/work.observe/sealed/v2.json
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwb08/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwb08/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwb08/work.observe/lineage.json
461f0104690b4035cd8562b309571fa4ff6549dd922b639eb3d114372ea2104f  records/study5_selfcheck/run_logs/TY-hab1-mwb08/work.observe/sealed/v1.json
7a65d2814b914f10bcc870880dd894d60a8ed34e6d87b4969e44adfc5ae38a09  records/study5_selfcheck/run_logs/TY-hab1-mwb08/work.observe/sealed/v2.json
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwb09/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwb09/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwb09/work.observe/lineage.json
ef24d02905621cd189716cf765f9c86754f547909422cd4a94daf528f325e3a3  records/study5_selfcheck/run_logs/TY-hab1-mwb09/work.observe/sealed/v1.json
7605b80d1c50c87aa88ad9abbe6a3a5f2114121ad87481478614365f7ce78f15  records/study5_selfcheck/run_logs/TY-hab1-mwb09/work.observe/sealed/v2.json
44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  records/study5_selfcheck/run_logs/TY-hab1-mwb10/work.observe/adopted.json
38233b6c8a735d42bc14523ac42a7cf6f81d9b84d4e0945b71fe67a5343b2746  records/study5_selfcheck/run_logs/TY-hab1-mwb10/work.observe/gate_seal.json
ef9fb560b189de84c8dd47c32b63f9f66a6486352f55e4bce350554fe919c7a1  records/study5_selfcheck/run_logs/TY-hab1-mwb10/work.observe/lineage.json
e6fd79e1f9bd521547efacf20eab13b27f8ca77b86a1e8301c29763eed01f826  records/study5_selfcheck/run_logs/TY-hab1-mwb10/work.observe/sealed/v1.json
6222753fbeb157b735612fe9de8ccec9fd5e6952fb8ea7d5223f81b2279419f3  records/study5_selfcheck/run_logs/TY-hab1-mwb10/work.observe/sealed/v2.json
751493db81f39cc8ef64ce74775eb2ffe28f38dbc8d567d2cd2ccd899d4d44db  records/study5_selfcheck/run_scripts/perm_test.py
```

## Changed copies (432 files): SHA-256 of the original, SHA-256 of this copy, path

```
b38075abe2b8ca64ae3b464a5e547df5c1d929549dff944e0cae989cb613c58f  2f351eeab2f48d2f282df045289db6b1f3071bd30a3698242a74e8f12dd7bfb3  analysis/make_figures.py
d98bbe5aae5a73834f7e0dd8bba0520e567fbd0f6b0f69e833e5adf6ac442d61  c1f942adc322209c30f99982d94527ec8a6d89325178332a8c71597f9dc502da  records/ARM_D_PROTOCOL.md
06723e39f7444e4ff3848190ee618827924c899786e972b3665b889f705044e4  309e06a5d155ef80bb5ab9f91c099dc383b0233cb8f505a09917b0c9d329f1ce  records/crossvendor/PLAN_LUNA_SINGLE_PASS_2026-11-25.sha256
06b6863cf7726ae1c0067099517be4b1b65316ab483e7cea7f40f4d29d452005  36643622e87e473b9fc51cc7c80a92b87dc5095ec66a64351f66aca30953352c  records/crossvendor/PREREGISTRATION_L.md
9b03b5dc4fb85510de112366b995907ed105e8831d1598b58e480e27494878bb  6dbc491af0c42c88c769af506ab7038c1ebcf6fce71022fd72e7b5e0b46cc38d  records/crossvendor/PREREGISTRATION_L_ADDENDUM_1_2026-11-24.md
154890d6dd727ff77ad3ef7a56115b2f35a963cf2838648202fb008c6b9137a4  cb38b5687ebfaf865ae794a0e7c26a1288a67fd0dc3a938bfa429c1450850688  records/crossvendor/run_logs_L/TY-ehrsql2-l01@luna_j/cost.json
552ae9f70195fdb83c2ca3aa09ae2c40e06f16cd5fe6bf489dc096dce847bc78  089aae596822ce36f26cb107d6028aa279e3472ff8221a1d5432517e6a56e012  records/crossvendor/run_logs_L/TY-ehrsql2-l01@luna_j/engine.log
8cb4e38d8ae5ca980ba8d0777b6c7d451f922475419a4f6d9f88fe6bb838783d  29303ec3a9988b6f848d0919fea038f867c3514ba84f0d6eb3da8ec3c1e3d68b  records/crossvendor/run_logs_L/TY-ehrsql2-l02@luna_j/cost.json
85808f5a5d536f9231d516ad8cf9914e8eb886bf48d7fca63f26049951286f1c  df262c881df655a0cd41faf98801c410001a9d1f9225742f5c5c176e36a6311d  records/crossvendor/run_logs_L/TY-ehrsql2-l02@luna_j/engine.log
f27b0a60a881a549d604ba553a4f9e369f827657c1d4b2dadeb78da30bf90203  9a1eb751cbb0582678d7a81539047eed9afc1a08819001fc10a989954edc7f5c  records/crossvendor/run_logs_L/TY-ehrsql2-l03@luna_j/engine.log
ca28a55e656d3baf8f3c2bb4ff0d161af47b0a34317d465b13556fd49f0234b9  3398b4312b9c737845909ea7f08e99dbcde14c4200da2f8240085c0cafa33153  records/crossvendor/run_logs_L/TY-ehrsql2-l05@luna_j/cost.json
b58ce19a29b9de8c494e5adb9a03ae63be569658af9915eef8b4a58bf772cad7  fd1b2a3d12eaf44e28e6805e1bbe9a76830582c26eefd1f6340120e81f342fd6  records/crossvendor/run_logs_L/TY-ehrsql2-l05@luna_j/engine.log
ea1c837f0f687cd847f7b6d4d85bef27ed5408c4dee2f1839f30aaa2bcf4154e  ecc72e06e9f93ff5cc452a5e02bd49551684f09b6e51037cc0af6520fa74aae1  records/crossvendor/run_logs_L/TY-ehrsql2-l06@luna_j/engine.log
968c0d02b03b9903268cb6ade48fc90cd30129ac93065fde4d335490fe0693e3  85de865dca13a43b46ad9a3b0ec58feaa73f11fe65589a17a41f30cd44e7f0d3  records/crossvendor/run_logs_L/TY-ehrsql2-l07@luna_j/engine.log
f3e956f85146808b378a8eed7d325678abb77a160456561b531aa2e5f69e5e9e  adaf88a7eeea6a784178862548bf6ece9c9d80135a408fd6cae93a61b1f4300f  records/crossvendor/run_logs_L/TY-ehrsql2-l15@luna_j/cost.json
4cd52979b47a86e7a8978ed55cb0d0335c4edeff527c3eddb27ff08964fd1339  eaa00c6c891304630672399749eb7262f35d5b8bcfe754c3a2c0ac68202ec99a  records/crossvendor/run_logs_L/TY-ehrsql2-l15@luna_j/engine.log
38801ca6d38ce24fb2298d1d1f5ce15750564a035404bdf3917d96b00719cc99  ba2a8708ff1b8fa1c2385158e61c44fdc2f9ad861bb46b7881cefe280acd0f1f  records/crossvendor/run_logs_L/TY-ehrsql2-l15@luna_j/selection.json
07fa9cf3d82be6f194c76c958fcba6774aca5e2e847b3d09e8886f9041c6f87d  4c7975125d2d63206e0f223ea70184394116182553a641ce8eac79084b5aa912  records/crossvendor/run_logs_L/TY-ehrsql2-l16@luna_j/cost.json
927e4f0e24f9cc27b3582038b22d15f69475271bae38eb65e4645041d2085aca  9ded21222c35f5c844cdcc56006ac6521645b0ee6dc3e1af7696a48032bb73c4  records/crossvendor/run_logs_L/TY-ehrsql2-l16@luna_j/engine.log
9399e9a1240a14ba53adddfe5770729a59433527ae79501c1c19db48f2b3e269  3866e10e7d012f777fb7762c50a0eb4be4fb79d283590cbe37a6bb436e68425e  records/crossvendor/run_logs_L/TY-ehrsql2-l16@luna_j/selection.json
74c0a095c4b3480e980b244e4fd1efb4695b15f5d5524c6cb6e94272a1242765  5b211951dd510acf9e99a77ca04416cebbf452daa458f33f6f2cd89f8033483d  records/crossvendor/run_logs_L/TY-ehrsql2-l17@luna_j/cost.json
c2a2d0e9b36a54d7236c379878c567c2c3f78b664425e0f7563327c6fb4b44ad  4532cef655f3f76ed608f688bee9b640264afacb8c14a314b9269336dec441c1  records/crossvendor/run_logs_L/TY-ehrsql2-l17@luna_j/engine.log
34de67271df30e4f2753ecbdbd88dc3d85bb8cc7811ed7ae9cc6049e9e46a6ac  0bc04069e184b272d844923ced3cd6b5d230a053a52a968234c51ea32dd2cb2a  records/crossvendor/run_logs_L/TY-ehrsql2-l17@luna_j/selection.json
563331b007621f0e79d7bab5f096dc345637daafdd2ff5befa2819f23781b8d7  7e3b0551ea5f0697f489260422a491a6a7096aff0b04255bb9d27ed1ec9c1e0d  records/crossvendor/run_logs_L/TY-ehrsql2-l18@luna_j/cost.json
80669ce40f418bcdd5bbd67821b8803ee776ce9425ad92529d00aab7905988c5  c8e0e555b42df5e326ef27c11798aac2b50708efe6006c07d8c92b07c6822b3d  records/crossvendor/run_logs_L/TY-ehrsql2-l18@luna_j/engine.log
a55266828e683c20d1e3027f8e3daeb2d2597d5356658b505092d5e743c3735f  4c4b859a4f7e44cf0da1588b0e75605335c4d0e447c3719b520a623fa5709a3c  records/crossvendor/run_logs_L/TY-ehrsql2-l18@luna_j/selection.json
971498738698433987318a02ef40820f927e9fd78a7b8b46dddd93bc940f1a72  ff98cea563a404fc0d0db3a88df9749269ba73f28caf7f2f9ee9271580c7755b  records/crossvendor/run_logs_L/TY-ehrsql2-l19@luna_j/cost.json
6945f63dc1bf3f0d602e1df5032d974b72a5a272b0b6a494268e2db9b2b25639  6342145e7999c7ce3a0d1ce6f7457c10ce45893959f3ca55cd37a8cbdf58865f  records/crossvendor/run_logs_L/TY-ehrsql2-l19@luna_j/engine.log
666dadbc5a74062252cc9314f5456afada0d4f35ddfe24e42b6d9708f666d34e  879a4cae9ad6fd2100c7ee506b0431ee8c6be688874536215288aa4567c690d6  records/crossvendor/run_logs_L/TY-ehrsql2-l19@luna_j/selection.json
701c9fed665d3a4ed457f388f36de2dff9e9024c936a06c226d54f9a82dd5d1b  ff844f791e9e4a51ff79160068614b969233da328a3e45bdb90da42f40c484bb  records/crossvendor/run_logs_L/TY-ehrsql2-l20@luna_j/cost.json
ba5d09edadf33b91f8581c6a4f30144e77197a95ab5a416bfa9a6d10fc2d924c  dfd202b0c500ca082c4eac9c8c57d82e981271f7ee7dea877d5653aa275fd177  records/crossvendor/run_logs_L/TY-ehrsql2-l20@luna_j/engine.log
1822afb9efca77fbd45891cea24d05e080dae8069f52a8e4cf7d57f2269d8117  6dd709e260ab4715373bf48f0c4eb5c9216e09876c81d5b84e81450080c117ee  records/crossvendor/run_logs_L/TY-ehrsql2-l20@luna_j/selection.json
62e300e5558cf3be7bd54dea8526738609b4478f3710d548badc9bd57aad35a0  53548271609f020b54d74422d07c0064f9984295bc4b325043171ba8a92dec36  records/crossvendor/run_logs_L/TY-ehrsql2-l21@luna_j/cost.json
1c1a3793896dc935179a02f3f6740e4910b0f0f4d188ae4c88001338c4528b89  d4cb0e7a6cfa6f86e23eaf40942e89d05621b3c58da2a03a66fb3ccb79c679b8  records/crossvendor/run_logs_L/TY-ehrsql2-l21@luna_j/engine.log
ec50f6dca1857b5d8e5555b86bd0a3eac1b2f67b88c9c4fbf160c63901cb73c6  0b507b4531f37abdf3d87a1904c1887ed8f936b6100e10766aa122cb2a269acb  records/crossvendor/run_logs_L/TY-ehrsql2-l21@luna_j/selection.json
85a48a87929dc1536d8e5fc87163c113532fb01c7ba027cd695bb7e9d3cc7622  72eb485ff27388afb4fbe56035ad9dff0ad55de29664e429a12b2671f0438247  records/crossvendor/run_logs_L/TY-ehrsql2-l22@luna_j/cost.json
9f989299ece7de2b3a2be79494626ac0dc0da9a5229503e529c8ca60f4c55eef  5c914f8ab4bce13288f30758bff1ce5240834b34f9b608b28e8eaf50aee61cf3  records/crossvendor/run_logs_L/TY-ehrsql2-l22@luna_j/engine.log
eae7369fb5a3692472c12231787ca1685d354b3eee4737740e01a62efa714cd0  4d6efb9181fa199dca672146d8cd3de4f812786ba126250bd035b6ef4accc5d0  records/crossvendor/run_logs_L/TY-ehrsql2-l22@luna_j/selection.json
f321fa6c4de4a863475485a18c000167d55fd1e62ed6ae5fdb11294cabc54506  81282a6192306be6e5d51dd957500ee62458eebaea01f6d87bc0ae23e5fbc6f2  records/crossvendor/run_logs_L/TY-ehrsql2-l23@luna_j/cost.json
e08994f1a33ae2c685ef3dd7a325373a182283037a21a8abcbef391fc8cdf70d  abe1c53990a3b24a2275dc4b4303ead864edd4462ed478447ae0b9dedd3aa176  records/crossvendor/run_logs_L/TY-ehrsql2-l23@luna_j/engine.log
a1f8855fe456a44be37815d905718878dc1ca2e6000abb3b86380c9499291f7f  7c0c5def096ac50fbbc78a3aefced3125bd9700ee4fd291b2d063bd2e51f99cb  records/crossvendor/run_logs_L/TY-ehrsql2-l23@luna_j/selection.json
575f9cfdb399b41f5d9ea21f063132882be974eafcf94ebbc643dcd5ca048b11  5bf02e197ee62584db1e36b1d1f3485c1e23845a1a4d37268db3a0a71f998ff4  records/crossvendor/run_logs_L/TY-ehrsql2-l24@luna_j/cost.json
de6e3fb9cd586174930ff430f091da7215d2aa42c8496950f209bbd5e34b245e  d9add2ad674b5bf6d11881cd86225c18cf55b2bccaa71f4c818c631a5a01e627  records/crossvendor/run_logs_L/TY-ehrsql2-l24@luna_j/engine.log
439c83103a496146069f4ab05c70f3e4aeaac2a681325537fed081c10d646346  a89dc67c25c5566ea21630d683c7e635fd50dea600249c554e7adec1f101d65b  records/crossvendor/run_logs_L/TY-ehrsql2-l24@luna_j/selection.json
22251f9c0b96ba4e4436c18bbfc1cca79f0cf14b26e2551ed229bf202d2742a5  dbc997efa2b06e4e4203529db05a12bd09afc09938fa3996d8c0d2da621c1b36  records/crossvendor/run_logs_L/TY-faers1-l01@luna_j/cost.json
d3667f60d031d3699189d773025d8895cdca84893b70bf77548e353946e04764  92f0b153c0e1b1bc3acc8110c129b9ca1173c893490f32996ff369e6b4d16467  records/crossvendor/run_logs_L/TY-faers1-l01@luna_j/engine.log
b041b758c9143f3a1d2a7e1d0efa60bdd32dd8d2e9eae23eefa77f30822d32b1  ea7fc40825cea01b2824c95f89f45508cd923c8d80ad63e55065b50ef5b5c703  records/crossvendor/run_logs_L/TY-faers1-l01@luna_j/selection.json
0586f020ee1c03fee0598d84e2982e2b341d3f774d41f1a8a20817d958444e6b  e158d1d0469eb0effbc6010aceed5b23f98abe64affaed5a6257812df777b4b2  records/crossvendor/run_logs_L/TY-faers1-l02@luna_j/cost.json
50a6b7b4dffddaca56c5f584b6a2cd2020d5b1ff184fcb28a6eff53589dc899e  33bf6681671076225044cdd9c63da1b05287864f8988e43f80292f6d5f1dd340  records/crossvendor/run_logs_L/TY-faers1-l02@luna_j/engine.log
f84985e091d3de07173054f8648f98f74abea0e3a81ba033c0a8cdb66c84061e  bbb7ab3edb5481efe47e379cacf91340c95462f44ba83f1188d5e1f36ba7a7fd  records/crossvendor/run_logs_L/TY-faers1-l02@luna_j/selection.json
a1c97f2a56fd49f890bfad720699cfbd520888bc7200e53ca1f89e6de1268f9e  57b8b836a567f539053c7307313065d99c8a57fa2f078d191a9beb39331ea1b2  records/crossvendor/run_logs_L/TY-hab1-l01@luna_j/cost.json
a6536fc5e10725ea6312a1e2229beead04fc85d74e2958282a22c29e05285162  b51438cf8fe18530193778d8d11bde269552eb2870a44f81b623e78d74734d59  records/crossvendor/run_logs_L/TY-hab1-l01@luna_j/engine.log
dd9652ff97ac856b2ee40c75e2e2f32b5e10272d5e983fbbe507a5a12402b27a  e9dad4ae641d63193d4abd9c0166389401f9b8eebf111fdd4450d3ad6c30b58d  records/crossvendor/run_logs_L/TY-hab1-l01@luna_j/selection.json
74c73bf842627801a3f1befa85c39aadcdc066ca233c35d1130f4e777a0889c5  38d5f1687dff8c2bbb929a255a26255d38bc169ef6e4bb860d204df69a3d9173  records/crossvendor/run_logs_L/TY-hab1-l02@luna_j/engine.log
27b8ad86f0ef2a7ad7049402b01013cdd57e219d0eef46d262c362904feccce1  1a65fdea5e5f71b84bcb4b1984042355dc7e15269124272bfa3e3f892f29c5f2  records/crossvendor/run_logs_L/TY-hab1-l03@luna_j/cost.json
060944c5efdfa9c423910d5c2adc9b4db3b5a4a7462feee3f5483e3ee63fc1e1  76ed7f6ed850c94e9ce6aecf2a470aa017810a13252fa1bcf709fddc203afd66  records/crossvendor/run_logs_L/TY-hab1-l03@luna_j/engine.log
031a7a3a7d2e6f897cdbf17875a6f7a035b47bdfe2725db267cd65468540a2e1  10cb03033abbb67f02618213db9713ee6329f2ac6817504667e3d4da14c347eb  records/crossvendor/run_logs_L/TY-hab1-l04@luna_j/cost.json
54ca59a294a01ca03dea38682ae88c1005363e6fcb4b8619a8376a4a36f1dad5  99155a715d62b3741a1b550c83bde7f3c9006e6cb1ec1d48255fbfb2f9c00d56  records/crossvendor/run_logs_L/TY-hab1-l04@luna_j/engine.log
5d97fe05c9aeee1fb3e1e21d8b4d837ffb7bfb05f32f962a96cbfe215ffb5dde  5bac7210859bfa571fb6eae3bbb36d28eeb2df3ca456d683797212195a5443b3  records/crossvendor/run_logs_L/TY-hab1-l05@luna_j/engine.log
5adbcb21841c2fc9e8caf7c74279b59ecdeec3e76d94c8299e08293ebb31df37  fb09c3e0c8082a5e1d9a255296fa89e276ebde8ec02b89747f4de8966942309f  records/crossvendor/run_logs_L/TY-hab1-l06@luna_j/cost.json
49ee261d6feb209ed7c78fb61bd1ba142ad45fbc71d71663560827b5be79bf1f  35b867685eb90574ab6d32c1c82508deacc792b4e574404c119ec8a344f4051c  records/crossvendor/run_logs_L/TY-hab1-l06@luna_j/engine.log
efef1b88271670d7f71a653649eb5eef1e3051417f0cc95c6b22f7ecd58151c3  9a422c3d625708c72f0c10d4943c632e3d81cfc5ba62cee38ed6d3116a16798c  records/crossvendor/run_logs_L/TY-hab1-l07@luna_j/engine.log
93bad333ae7697ce21f9afb9b3bc5f6eb7acf7dfa5a958e0e121e899813f94f5  4f1100224f423236ead120116b03f8177c85e4aea9665629254c1dfbd1b697a3  records/crossvendor/run_logs_L/TY-hab1-l08@luna_j/engine.log
981eaca68c29780a42fc9d0f3b55b78b7c648cc771061f86591cb9e9cf3cfef7  721b48ed1e8afc0ff02ab04ebc6156a9d8893a857682c9ce40512fdadd839c60  records/crossvendor/run_logs_L/TY-hab1-l09@luna_j/cost.json
0bd2e8fca79da9f90d4a46698b8bb335809d1b8805ca807d9563f0a9941a75e7  4175f5698bdcb9df93c1c5ffe1ead95408e96a4028e0b53f7b769fad52b27309  records/crossvendor/run_logs_L/TY-hab1-l09@luna_j/engine.log
2f5492dac6c88776784c789a7e251c60367273cdd03d52e68d4f2c717a094539  1f0db28e24e7944c056033a6a02a672a56a356e5d8d0d6b3cfd642485cd485cf  records/crossvendor/run_logs_L/TY-hab1-l10@luna_j/engine.log
cce19a85b855f730f8fb1a5b01791a09374aa20d4da2d88f32f37d5014661d04  b738f3edcfb087af479a53b319f279e96e1208670fc0dec7f1cc03676103765e  records/crossvendor/run_logs_L/TY-hab1-l11@luna_j/cost.json
91a6c33cd9b2c4f1da9073a980f1d8d67eac7448b145cfc1f00b9ee3e30fadd5  4279823dc4ec554ae2749e6e7b4d0c0769b7c3b09357645ec0f6eed5d5a0a446  records/crossvendor/run_logs_L/TY-hab1-l11@luna_j/engine.log
19daaf47aabc523134e2b93b146f5050fba6cd267ecc369be5a10fe3179b0df8  18e94653d297e0caaec8833f6f94e8c3a5762c9eaac846fd400212a0cde62ecd  records/crossvendor/run_logs_L/TY-hab1-l12@luna_j/cost.json
812480c318a5b8b088821fb99536155b34b139e159441b348d4957b653d16a3f  8c33f79052c89355ecac6fa12707977c96bb8302abd7595a2c715ba4fd534eff  records/crossvendor/run_logs_L/TY-hab1-l12@luna_j/engine.log
2d35a15d6bb6192e6715342a283fd48f812632a3b21e5b03553ff8162d78e772  ab0dd42db2e373cc25772df4002a443ae324b5e28ae807b7702f1f1b7425df56  records/crossvendor/run_logs_L/TY-hab1-l12@luna_j/selection.json
745bf3fbc6eefdc77311aa74c4c9c735ef98a5ee9259b6a8802c5f4869d3909d  8c805f00386d85ba16a35f203e9d0ef0152b0fa6862198384de1b6b7f34dbb77  records/crossvendor/run_logs_L/TY-hab1-l13@luna_j/engine.log
d3fc4d8e7171ead9b5d1eeedb4aa22e74f556420ffed92ee94b7173542aae6ef  6c37bf9bee4ac9ef64e359461f64d4e3542557947429af2a13e1af5956d8c0cf  records/crossvendor/run_logs_L/TY-hab1-l14@luna_j/cost.json
18a6b1a7a4a3cbe18f1cd5f0ce293b8490bc0b1538956a432614d598ac314805  9db336f00d09f22eb334b26148f76dc9480c842e29a631928e7f5921e948bc40  records/crossvendor/run_logs_L/TY-hab1-l14@luna_j/engine.log
ea81dfba5bedfda13e1ad370dc93448fd288105178e5833c46416bb7361bf77d  039521d9a346756db147328f77132e84f69f42aa0613f4badb3e0990e2f67287  records/crossvendor/run_logs_L/TY-hab1-l15@luna_j/engine.log
c943ffec99826efc0ce02a787060d94ee3dd39c3e3b4f854c99d077a5808c0d7  da21d18eb78b5bb358ab7bd2f900b45cb4690e1d9d4eba7e33b3f7572fc9207b  records/crossvendor/run_logs_L/TY-hab1-l16@luna_j/engine.log
02996911a18b19645e6751c695e60951e9c94f1fc3403eef8b2d59a0074c6cb9  55d36b0fd6b94a9f4ca63457dd2fea7b78bf8efb17fdd79c3889e24280a8506b  records/crossvendor/run_logs_L/TY-hab1-l17@luna_j/cost.json
833c801084d2aa6ea12e68748243b41aaf5e815093da5baaea1877fde9d392a5  ea23f3a94efcabc288953128519afd7d7e17be76fbab23394ad29ccd48e784ad  records/crossvendor/run_logs_L/TY-hab1-l17@luna_j/engine.log
838b54b34a449dfe5a19e5b176948154382e4223b5d8b48158cb615c8d353692  fa7273d8105024a99b0dfc393cc25e4d8bb92702a947024867d472b7bb575b6c  records/crossvendor/run_logs_L/TY-hab1-l18@luna_j/engine.log
9dab42be6f557c0d9fe118df713e4d1b434e67af2b65adc0ef04370e555883ac  9a9c6498278225cfd520aef24450aa785fbf55a41463c5c2d1b6c63ead2fb7a8  records/crossvendor/run_logs_L/TY-hab1-l19@luna_j/engine.log
876b015f8ca2a5398808bb6493cc78cf81c28dbfc237f2e3e3b814e7383a5c23  2a66f527af7d51cda97aea9ed832dee66a1309851934d704ddd0982c1a6466f6  records/crossvendor/run_logs_L/TY-hab1-l20@luna_j/engine.log
f7db1952216c846ace68113964aa2c890e6d9eb5080a3fbc4593103e9fabc9e5  0821e190b4dc3b9070566ea565da6942fbec9fac3e0493181939f2f05bd07ca4  records/crossvendor/run_logs_L/TY-hab1-l21@luna_j/engine.log
414711f2d0fa57d63875dc9219d6df8f2b0ed2efc64d13f0ebb694cdd3c44909  c48e05c89e9c5825327672a8cf9bbbca2544ef6d03cd68e361819344088665e0  records/crossvendor/run_logs_L/TY-hab1-l22@luna_j/engine.log
25f20ebe99a5016d7d692ab63713fcd2bb1c4bd4594797651d66cc31a0b3c617  471cc384c9480a5f1a5d8c9afb3bb647f9fb3eee7e69e84a9d9f03f45871c8e5  records/crossvendor/run_logs_L/TY-hab1-l23@luna_j/engine.log
5a6a6abc17c3d739db2be58089101df73ca11c72741f82617e30e70f75d95be3  146903f956b9779749f8926bf4d5f6f8dac8ef732039c8ce9e369ac1345ec8ac  records/crossvendor/run_logs_L/TY-hab1-l24@luna_j/engine.log
7082656a92aea7d7f1282efead79884239d7860c2f30b25b8db395d1613e8515  088f6dec09f785a33e56bd8ebeb95527eaff54b272fac41b15942eff426a57a1  records/crossvendor/run_logs_L/TY-hab1-l25@luna_j/engine.log
7cb7c7f27cfbb8ec8e858d7fccef06efe2bbef1f375b183fffa171ce9c1debf0  3b98ff756dcd0a86969ea8835ecfc0b8b6cde5cbb80688b336042fd6f45c7a74  records/crossvendor/run_logs_L/TY-hab1-l26@luna_j/engine.log
276efe283a30f9045aa5677a6b010e945c2dfd29ff1aac126364843d7408ddb9  210e53bed3602f8d6f9cff16ecb559e876788eb9aeda5f39787ed7809760176a  records/crossvendor/run_logs_L/TY-hab1-l27@luna_j/engine.log
ef4fe05f5226a20a5a2a2558812b1e2a790b2e23e8af75bbcbb8d46afa9531a2  df18b7cdc9e36fe8e88be476a8cde9df5e0a7d93464dce11b3d978b2756651d0  records/crossvendor/run_logs_L/TY-hab1-l28@luna_j/cost.json
b79b6d6b5c66f933d94b552f2a1520eadec5ada8b3655c59a3d1cabcc2ad97d0  c5cc28a17ad9b671b287db70e1808d3fb15d95760943920ae2ae6544b8147bb9  records/crossvendor/run_logs_L/TY-hab1-l28@luna_j/engine.log
a87e7d4f9a7d544eb6b993e85070f2e303dbc300e32f58bb5485e753c917d63b  b576a9a1bff23a7196cd6b82325c35f343eb4bed4c0d3f0ad66d4ab21b73c35a  records/crossvendor/run_logs_L/TY-hab1-l29@luna_j/cost.json
5dfe529127c68d902e94dfb082d1864b62bf71896a2ff2e515eff5c9de5bfd20  d924fb23eec4ba9f9faf7cfe87e97a69f47354c290feda160487e935881907d3  records/crossvendor/run_logs_L/TY-hab1-l29@luna_j/engine.log
b6445955bf45c51743170d8dc6b554e19b7cdfc4b28bebe32ab011198295a82c  adb1bab2cc5486d74533142b5a55aaffc8f0618f9f1104950023fd24de6afbf4  records/crossvendor/run_logs_L/TY-hab1-l30@luna_j/cost.json
903a63e12afccf20673825d7a91051b96202e4ce1f66d928526400bc612474fa  4ec3b77ff23c47f07c61773b5e9bf825863195fcb31c6ca4fc9ebda7596edd1e  records/crossvendor/run_logs_L/TY-hab1-l30@luna_j/engine.log
374928543108642e6aea8510d64779f5698afe8e67a4dd673791e69b0b1d925f  2f4d855a2a6f29f3761b2fe0cbf322970c07b46c0e99197b5ab5dbc72ffdc6bd  records/crossvendor/run_logs_L/TY-hab1-l31@luna_j/engine.log
9271bcc31a1cecf8ed85617048d2683e572d56e73dd431a8ed12dec13368e853  8160955c59449a9306cf21c57f8e7667e885ff2db948b515883b707313e69ed9  records/crossvendor/run_logs_L/TY-hab1-l32@luna_j/engine.log
07961876418cd029f7d2d06708003b2e5058bc08f24121c5c441fc58ac421b8d  d9240161b1378366f7949cbc7624282317e105c134e43faf7935a037721ab839  records/crossvendor/run_logs_L/TY-hab1-l33@luna_j/engine.log
65497f86f494baa2859f44a9a6b35402405dd4b4a9d9410e77da31fb5baa2439  2d8d95d1dfc036e7a6369274d40e50fa0edae39569fb5aca215baff456f808dc  records/crossvendor/run_logs_L/TY-hab1-l34@luna_j/cost.json
42d5fa951e85c512a8b8f7fc1a27b2565cf868ebaaaf2335ef344ef09075e151  de3eaa1a15b1eb0c9c4df46b91ec1973a29107a182ac11c9d66b1d72a9a0d57f  records/crossvendor/run_logs_L/TY-hab1-l34@luna_j/engine.log
9c84b1f157d4104f441eb342704d6c4f0f9e952dd1bc87cd0c4401d5c89797bd  57f0db99c690569d434e66b153dab862304018e646b08ee56e946a24361ed51b  records/crossvendor/run_logs_L/TY-hab1-l34@luna_j/selection.json
ea80916f08c2bb5e0c51bf8b9ff0081c36ea9bd6942ce2b7ca74f29bd860b780  902a2f4039937b61af6f6238be4d0bc9f1495e8dd638ae67d348cc28908e34e0  records/crossvendor/run_logs_L/TY-hab1-l35@luna_j/cost.json
c4969d0c3e81e04197960f2604429b2e4f05ec5c945125c566aa0f11826d32ed  e2a8dddaae92c8deedfff3115aa6287feefaf21e74c1ab519469b5427860976e  records/crossvendor/run_logs_L/TY-hab1-l35@luna_j/engine.log
888205dd93a0063360fef06ec0677efd9902281262b400d5641136ef12ae1c1b  e52c8322110f15dd68e33f3401c7b31daa6503ada0fa2df8df95a6c04d9eb354  records/crossvendor/run_logs_L/TY-hab1-l35@luna_j/selection.json
88d939df08a845ea16652f2bd01ac0f2d0e514840a269b4518a1e43649d6d1cb  4b9dc96f0f600cf44bb49a3cdf49487f2654c754e16d5311b5436bdae58d32c0  records/crossvendor/run_logs_L/TY-hab1-l36@luna_j/cost.json
a1d69ee64e5fd25688ef52fa58633fe6aafd415b2dd5249fd82a191845526f92  1484b883e097cafda6dbbc7535eda2398b60b3f1b4150d9bbb297ccad2fbb96a  records/crossvendor/run_logs_L/TY-hab1-l36@luna_j/engine.log
5026ea5e6aa0242379df05a5a3889689cacb118500024a3dd1ce1e31b9d2b4f9  07a5fc898907798a337891974a8bc6dc2468440e0941ecb077ac0fd9b07f27dc  records/crossvendor/run_logs_L/TY-hab1-l36@luna_j/selection.json
cbd9f80a00f39e2320355a2f2a0c166781f6b3d50a7e5e16c89ed574304df6d2  75635155ed18107b2f74bb4ca1f223be429bcbb1adbc13eb57efba456555350e  records/crossvendor/run_logs_L/TY-hab1-l37@luna_j/cost.json
77cb4cab4434228dbbdf28574f8e1e1156ca62185f91929ba0e0689f69b7fecd  d3aa3567f86db3e06035c46568d94d4f36840bb7b0955348bf12c01088bb0b10  records/crossvendor/run_logs_L/TY-hab1-l37@luna_j/engine.log
052b76bfd956c1b8870050e66004b897415d15ba9d08b53cd08c58b0145d9d4c  7ef196dcc410b3b9f331d0c28044102acf7cb1fe8e9397ea90210fca0e77ca36  records/crossvendor/run_logs_L/TY-hab1-l37@luna_j/selection.json
340dffd46345a23e55a123b6de6ccbd096b2b5e1586a7a696c0b7dd6288566d4  38257b9d990861ff0d133dd75c3841dae2f2df764f5efc07c2abf79a5af28950  records/crossvendor/run_logs_L/TY-hab1-l38@luna_j/cost.json
3e8840ec22da32aeb48477878653544131f141c61dbde9e1ba12fdba6aa1fe6d  6744f12b311059075eeaaedd70dcba84c9e130644469ee2fdb896a21650c64bb  records/crossvendor/run_logs_L/TY-hab1-l38@luna_j/engine.log
fba0a84d72fde700be99b277f35c283454f49e5abce8792663ae36d06fe6af90  d4be8935e4fed215eb75c5b97906220bbb86c72cf5bb886c073a0a5e36acadc6  records/crossvendor/run_logs_L/TY-hab1-l38@luna_j/selection.json
5f961a2b41e52d7a6377add3d7bdc73c841bce7384e2f899baffef17f8db5d8c  4471c90b59dacd24314b918322c1cd1c8041d81c40e58c871caa2b810e29e58b  records/crossvendor/run_logs_L/TY-hab1-l39@luna_j/cost.json
0580865eef4236d9d792964cf3038e81c719839b73c69fc6e6c6e0073cf9e0bf  b7889da669c05d409c0d540729feb6ba7f12216dad9d98a2d52f1cdf85d456bb  records/crossvendor/run_logs_L/TY-hab1-l39@luna_j/engine.log
0a37c82907f397a2df479faa9151d9f1a241f158025102b457c04139b04d218f  5fa6d620fe5cebd95e49ee23da61ae112bfd3f4129d849237b6a83bb590ecd0f  records/crossvendor/run_logs_L/TY-hab1-l39@luna_j/selection.json
1948c202245167ce13eb3c78104389eb691458898c250181b4b049590b4cb02d  f55214b95cf5de7be0bdb9d8df63aca7f16a807ed06140474d5c4696ede8f1ce  records/crossvendor/run_logs_L/TY-hab1-l40@luna_j/cost.json
8802358ca7da8a45f2756e8ebfb64c68472943f7ad96b47514a04d5cdef7aa64  c02a3f863e8a6aec274c70e789cd015c1afb7ac73c6b956bd03f6cf6220874cc  records/crossvendor/run_logs_L/TY-hab1-l40@luna_j/engine.log
39dcfd086f443243a5cc42b34f678eb7af9d784d0aef20fd0109d395a98995da  669bd6bad24f180c9055f59ddaadc9dc651b015b756774bcae8977abaf736b66  records/crossvendor/run_logs_L/TY-hab1-l40@luna_j/selection.json
b3b2db293206b13257e7b3308d0b91e95384853e980aad8a56c258326c018c85  b7a24143aa53b8791c4526d08402e08ec7db541ef62d12f5935695563c045157  records/crossvendor/run_logs_L/TY-hab1-l41@luna_j/cost.json
2503700015890a1d32a7b2a3b22fd3c97abdb797fade776c8581e4abe1f8a7e1  a34c7ebf4ccb0001cb948fd4bed2869240823074b89c00e643b1e529213f0c03  records/crossvendor/run_logs_L/TY-hab1-l41@luna_j/engine.log
3205f240b3cf06ea169522da5ebd26a1c213d170e964aa5b44aa7e322ad9dd5a  b2fa4d7b791e6d0c15b81e768517048f692b6e756b699627bb280e5ac4e7c6a6  records/crossvendor/run_logs_L/TY-hab1-l41@luna_j/selection.json
ef7d5ce8af56aceb7302285b91dc7dd22e292071043314bcbba0bce38002808c  00ead599eb5facafdb5c67fb0d49c274a5c419fca9e7de0a0ceda025453e3580  records/crossvendor/run_logs_L/TY-hab1-l42@luna_j/cost.json
f646fad7a37d14453d7c7e895df9801b4cac65b63ea75f42c5ff694c5f74d1ae  06fe2baceb6f231b8769830e1edc87c70310c6851e59362962f0d6757619fdff  records/crossvendor/run_logs_L/TY-hab1-l42@luna_j/engine.log
6042a9a890ce284cda261525c71c2a374e4222d56dc33bb862b6006ad4c6aa30  f2bc81346fbcb25996880c38fda63377263a5f2baf93d350a755e5a221567f3a  records/crossvendor/run_logs_L/TY-hab1-l42@luna_j/selection.json
a0b7f3399ff8c96532634df63832e2b4c692f0fd8335dbe2b659c881fcc7dfff  16f9cf97530f9b556825833665e4058c62d92cc1add12b61c755fc875eca266d  records/crossvendor/run_logs_L/TY-rwe1-l01@luna_j/engine.log
7b349cec0f7a397294c7953fa218c9c3821b1ab77e2320349929697eec5edc56  4d6e8b1b12d03e9a4098e7745e620a24b63e462e3c6128c410a48530dec9b8e9  records/crossvendor/run_logs_L/TY-rwe1-l02@luna_j/cost.json
b7de600d26ec92943eb9248a95de2bf9346276366b23aa2ec64e967c551d0fb2  af7eb78cf6c06eac102c4b96e9841f8d7e9ec69862e6a590ecc61bd1721d2626  records/crossvendor/run_logs_L/TY-rwe1-l02@luna_j/engine.log
bb9e756fdba6b4bd6d9fcd4d9b1c335688a985aae67f6a4088bd03c611fceb04  cda75872ea780dc2c1d26c7920233f1bb97361f30a8b9f725344b81c15cc103a  records/crossvendor/run_logs_L/TY-rwe1-l02@luna_j/selection.json
aead52a7a5e02c40302cd2236b38ee02c4acc6bb3d4e07ea630356a851701ee0  68f034a4cc1fdbabeeaebd05414d3aa46b704f4ab79ca5d0775770430808cc1a  records/crossvendor/run_logs_L/TY-rwe1-l03@luna_j/cost.json
8bfa18e2279f863430abe1685be64a28ac42f3d8d54bd7dc7e3bc9f911ee3a09  33f88ee3f373ebd25eadce0636aa693cbc1c1bfddaeedbba2236c270774ebead  records/crossvendor/run_logs_L/TY-rwe1-l03@luna_j/engine.log
7b4c352e537246a95cbff4ea412423b6b82a6736552e9e64871310b99b10eafb  d253b8fd73a4a17fa8c19a15108cd3db13b5bb3201da8ae8df1a81c4a7d5f246  records/crossvendor/run_logs_L/TY-rwe1-l03@luna_j/selection.json
701324bcdc21e44fec30d0e8d96460f30c8f24135801c24d9fcd9134b1032622  79f7f82ee19866f73ec4b661de09e18dd2e872b320058e5b662771a0d9b57c27  records/crossvendor/run_logs_L/TY-rwe1-l04@luna_j/cost.json
2b8a5c24491bfe269f9a79d9626e94474f2822278cad6dcab583ad833869cb9a  4fe4b4384c942d87e7773789ba66e5c2f002480e89c704e3d4baa15e9d7075e4  records/crossvendor/run_logs_L/TY-rwe1-l04@luna_j/engine.log
051a2c138ef38375cef66c68cd5d2b7973817a7fe30d7c1df92fdf041e69b19e  8b412c3a2dc56e53cfe1a1e19b4faa21fe12ca350d56a9985f20f1c38407425e  records/crossvendor/run_logs_L/TY-rwe1-l04@luna_j/selection.json
1d65332e267d2ebda9574bc0db86be69c1581d956f260092d32a4c34e2a8f463  3ce15a91a8e567cba2fb560db3fca0f460ac70022661bbe01e2a36be165efb15  records/crossvendor/run_logs_L/TY-rwe1-l05@luna_j/cost.json
2917a4d94ae33aa6f2311ac9dcc18306860aa2918956a2df6089ce11606ceafa  03a5de035441e7a38f01d38b4ebbcdf863ba3f539213815b49020e06c042fbc1  records/crossvendor/run_logs_L/TY-rwe1-l05@luna_j/engine.log
f7f743610dfc25b5237ac44658b1ea9480f9f45a2d88147e0e96eb8f4619c64d  44760a01964006e774b9a91a78fad877b76389622e5edadcb5766a72f8ef805c  records/crossvendor/run_logs_L/TY-rwe1-l05@luna_j/selection.json
9b6f1753e7059358ee7c50db06bf77c2bf4709577ef44b64dd419d05fa4dd8e3  9cbea7259cec53dd6e88ed5e40fbe75c432763bf0b8d7484d84b7ba67ab8a83a  records/crossvendor/run_logs_L/TY-rwe1-l06@luna_j/cost.json
a3c48358efca191f1d8ec642740a1915ed6832b1c9e02d8732c155bb79829f73  6feceaf17f29e09abf82da1dd9c9b7e93abe36c3985341f2615cbce754cbd112  records/crossvendor/run_logs_L/TY-rwe1-l06@luna_j/engine.log
a81ba291094bab93343de618a311d66ae5e4e4743d9d30799e0c359d76b39fc6  fa2870f93b7fc0383597115dcdaacde40729829c2e236cb5647baa29ce2a0b4c  records/crossvendor/run_logs_L/TY-rwe1-l06@luna_j/selection.json
0cc13bb2bcd9518c09edd6d0d128e0e8cb55933052a2263d2ce9d0f93da22ede  5411b20d9b2c1ecad07ccd8351d15349955b3d4c40544d70fdd66a491e00d8b1  records/crossvendor/run_logs_L/TY-rwe1-l07@luna_j/cost.json
78f094ecf7248933d50d4b767ce19199977a512a0c486c6698cdb188a7b9de1c  d59dd5f3e82640d9a3423171cb47ef11c5013d35abc0b8386500d414797dc943  records/crossvendor/run_logs_L/TY-rwe1-l07@luna_j/engine.log
b3b99173421a0f7b181165af012b89c4eb171226630da0d308927660a582dd15  dfd5dcca5ec0f7564e23fd5ab4d5db5f982e42014255221f04542a5f759c136a  records/crossvendor/run_logs_L/TY-rwe1-l07@luna_j/selection.json
51739aafbcbb16f0f27c23606d7b53aeaff1e3cd85e345cb9c09b0754db45911  9cc4026d8e66f267f5e27fc0d3158376e727d6700d32749cf14883307a11ed0c  records/crossvendor/run_logs_L/TY-rwe1-l08@luna_j/cost.json
d31b3f0dd7721a212f753af26ded57d61196adbbffedf47c1f4b2fc115273e22  59257bb759e5ceaa0e75eb6db65f1924bcf2230469bd9bd503306fc0d7ead234  records/crossvendor/run_logs_L/TY-rwe1-l08@luna_j/engine.log
1893454b890584148e55f96af47027768b7d3a75f6dddebd0b8be01680ee327a  34ff1fa13ae783df7566dbb808922f9ff3a2915de1e74f5b147f9aee2073d30a  records/crossvendor/run_logs_L/TY-rwe1-l08@luna_j/selection.json
cc256fd0e18e0d1ef5e42e74f529ffa3a9e92f30315c9ff8ed3eefded7864275  47447c067936116dc5a3750a7ba36df46e816e4f6acbe2ab74693499248604bf  records/crossvendor/run_logs_L/TY-rwe1-l09@luna_j/cost.json
6fa81847f0071a115a17d8ca9c0de1d7a5cbd3581ed3877c05f3acfd5fed7017  2908585afc06101746c8c8b36d70cd499377cb60158c45ad32eca2973ae26ce8  records/crossvendor/run_logs_L/TY-rwe1-l09@luna_j/engine.log
29b44b3bfeeb882595fa97397680c42e7712f8371c27fbcb9050d7ed353d49b8  d6055a9b96e401da6008cf0cf238ba02c60af6c10860ee286e9e3959d9f4ca03  records/crossvendor/run_logs_L/TY-rwe1-l09@luna_j/selection.json
49287928e37006becb74ea17595c12cfd31ff445dadf0f5ffc3baa79e92c9d65  ab18b9dcaa546fea5437894130bc63ef3927640f7c9f362f5ac07789de879864  records/crossvendor/run_logs_L/TY-rwe1-l10@luna_j/cost.json
987cf2c320fcb022a694bc928c95fe9d3f2fec2af114fd4de210db7a51787b90  f78cb69a31f4bbc22188f9b3c9b58763260949b42e767809188952c06a724149  records/crossvendor/run_logs_L/TY-rwe1-l10@luna_j/engine.log
e3575d40b2b1432a4f42891a0037cafa5c7f16aba21fa0492cadedf5af32e4a9  bc977fcb76899e1cb5a186205bb0f900186ab61e2a41f35f55adc88de84edb1a  records/crossvendor/run_logs_L/TY-rwe1-l10@luna_j/selection.json
810ce890796a79a81b66576a3516b498ea3562310a73926af555566e4b4d9644  c00bb4f478a3b057c1fd57c0491637743b2cbf957596bed1946b9f2475a49810  records/crossvendor/run_logs_L/TY-rwe1-l11@luna_j/cost.json
acd3c62709f07ca23bdf1cf9c73bf3fc749ae8c6e70e0c3816b1a7152451a14f  e884525494f28e0987eb0ee266049e81a748cd51cf19877112bd5d9aa6b61477  records/crossvendor/run_logs_L/TY-rwe1-l11@luna_j/engine.log
157b583e35dbda75ac70b22fcb30f37d0424012d0f726ddbf35632321dea65d9  b8261ca335e417b8388200a6045c26717ba2e3d7ef048750ab1b507e1fdc1482  records/crossvendor/run_logs_L/TY-rwe1-l11@luna_j/selection.json
0dd36c5b279f8806d3e80e053b6e3f85e3364fca0b1f6720fb0743bb1fdec927  6e6fcf7dc18a674bd8e01172c49f38cb17a5adad48ac7d4b2f9f8e2c396e4adb  records/crossvendor/scheduler_records_arm_L_2026-11-25.txt
2de21cb05be1fb5bbf07a825d8f2fd30774f1cb6f6e105415953882ab8b90d93  8bf8aa12561801f06458e062e50a05b7661e88c022683d67e971760aaf58863a  records/study/DEVIATIONS.md
95a576ed3239b0b3f73204a57e9925b030af4c08411791d3a88102b941d6672a  edd634d48ad209737605a39ce691891a6c0225c21fe4f14e2ecfb8794642d804  records/study/PROTOCOL.md
be3f7d5019d94098d2f60484753b2fa0ae072c3d2fb45594a4ce4fd0ef366158  34db5b0fc02bc1379a0a509d651c232995e9fd6977f05961f442c28e8192384f  records/study/engine_snapshot_MD5SUMS.txt
725baa4a7f366124d8e980d4a4d4702ed56454a09f58f9419e4ee5710b826237  0e76b6e169e38b0b7a68710deace71439c69c9af7020e41b24666d894ac43b4d  records/study/run_logs/TY-rwe1-a01/work/engine.log
cc3ed36bdb5d47ecbd701468675f9d854c3bade5da1b0af268b6afcc4a77b0f6  060ad65e8439e9cb470536825f21183f5be6a4decf00f5595ef485c67a2d4680  records/study/run_logs/TY-rwe1-a02/work/engine.log
6928a6fa4b73cab90ceca6e9ceff950c631f35abf786150d7cb3dc0db2a1dfba  eb085be7c39d464a992801ad0b2acaaa51677ce31441e7c346dfe01f78ffaceb  records/study/run_logs/TY-rwe1-a03/work/engine.log
2cad17207f1cea3e6ab2de8ca0998c1d1617fd646b32ea0571a48bf6c7f3ae93  d11d90250ec985da88d8a09703b0da5060584e476e5115e4721564ec48ee78c3  records/study/run_logs/TY-rwe1-a04/work/engine.log
bd06cfb0ccb1c465f5427f8c8dcd244a2ebda08027441df774e989b6ffa5e652  3560cc67c51b8225b7c51ce3a56b3f75a772a1c98cae1a35812ce688cfcf23a0  records/study/run_logs/TY-rwe1-a05/work/engine.log
1dd17dc5d0dfa1558bf41ea6201d169937aa37dc1129e8dffbbad49bcc96bb8e  c436235e347d614844a7b1c9bd35a14c219df1ee3a6178c9d36e1ce8d70e2a37  records/study/run_logs/TY-rwe1-a06/work/engine.log
40c4c089a1e8350e0c3e5d26492e4981d5290e3829a0a2e917d331e8b5a49c61  97c73be4dc2f903d2826b55be142d0c121f6da4299c9c54859a7451dd5de5403  records/study/run_logs/TY-rwe1-a07/work/engine.log
304dd2de81e868efdd25f536c244ec016521fe1334eeff03b4e3f1ca3591e1ce  8e6411e1686437258751e1d936546dae36023a9fdf946de4bca43c64736840c6  records/study/run_logs/TY-rwe1-a08/work/engine.log
a476c99517a849c0bbca0f7cff979414bfebd130363384031be174e6d86249a6  95a1c5cab27185f8a26b5db16f0323c60d692ec3556c2c2d0d6124c6453d2074  records/study/run_logs/TY-rwe1-a09/work/engine.log
01c9eeaa4a8f1a662d81a58674d494cec42fa96e2be56ef6b0d96825f637d11f  43534cb3678a302d1085bcab4efb61ce803edc24ae2d25fa386ec34e1ab5ae5a  records/study/run_logs/TY-rwe1-a10/work/engine.log
7486f60fbad5193966ee3c984fd75160e94fdbec6d549142ffc4e92763936ab2  0400c88c94ac775d7619586251b9002d4559af4f357587d22d15cca09b142dff  records/study/run_logs/TY-rwe1-b01/work.observe/cost.json
883a7ade59db8d41e337d7611688253777272064f89c992e0ba4292a8810bd34  9230df64225d957b4960c61ddb8bf8fe9c6d7b5af469c3d75cae25ff93fddd10  records/study/run_logs/TY-rwe1-b01/work/engine.log
4e1c29619d705c64215e54f2dbbe5941490613785663fc5f9516882728042446  edb6cb379390ba388d3cb979de09eb9841324660ce5f9ffe9d2838d7751199fe  records/study/run_logs/TY-rwe1-b02/work.observe/cost.json
1dc366cf7c6a6f7956826d15f2736b4cd4b6cabddc5c7d0cda52fd5e6043ca61  eaa96926ec5a3c208ea707b6779b8830d67f30db85d5074d5a6b80d572e07068  records/study/run_logs/TY-rwe1-b02/work/engine.log
0ed612459a1e39945a775ff98383b35ef701120bd5bc6137c83db02551f3b644  eafe2a684d5d28916b71940a0bc62a3adf2449517341bbf51e66a1ac598bb3fb  records/study/run_logs/TY-rwe1-b03/work.observe/cost.json
6dac7f4da36890044628e5d0e64e2b649e387e556027e55244b8504c7442d0ad  4f4bc5131cea618e0352d6095c379dba2bb13774eb7e0991227d4dbeb7484009  records/study/run_logs/TY-rwe1-b03/work/engine.log
78fe2ca88629684a464b3183cc736b75813c1e50dec00b54e316a108ce68bd37  762cd5a20bfd658be6fc3d4f78a80cfbe586d4d17953e8a4884251fa5514e662  records/study/run_logs/TY-rwe1-b04/work.observe/cost.json
46840d6a8b77d7e3bcf96f1c52aa8336251a73b4fc704ecaab200640cd918504  fed5effb43a1bb199184887df809f2d1362289cf15a8977b4fbddeaf377a1302  records/study/run_logs/TY-rwe1-b04/work/engine.log
d2bb0877f099be972163825fa390d29256635e74bb8d1fa52361a92b04de334c  e6626265fa0c077e3ca4e8574df8a5141fd52f54c9ad365f16d4b18718bea381  records/study/run_logs/TY-rwe1-b05/work.observe/cost.json
5d81b01efa50254c81ac592ea000ea7bfda62e2c038d91de947870b6749d29b6  f03ae1b2087350495d73d63209c2ced9db6be4f07546a4e078b295b57194e1ce  records/study/run_logs/TY-rwe1-b05/work/engine.log
29a95061ab4a3df5227b0913acfd82d65d3171f2e68fce28aac931e4d59d6bff  531c5dbaa09cb5a1cb797732888e4c5f90bb592a2285c234dc823997e1fb10b8  records/study/run_logs/TY-rwe1-b06/work.observe/cost.json
dd7f75b2da6e7ee7f40dc0465e88f9bcf86b1fefbaf8c0d0703b50acdab67673  f2fa42f8938d7cd824d9c398c1c1b4c7acd029674a872b72a6f61a4f6d28c9e8  records/study/run_logs/TY-rwe1-b06/work/engine.log
c9da0d4151b1d808ebddc8fac9ab7b45c8d123fdd5adce3b410af3e0c70f0f5b  ca50b6bba90a7d72d9bc8ef7bb66fab2f16f87991ab7aafa472e9fc34deccd89  records/study/run_logs/TY-rwe1-b07/work.observe/cost.json
8a0c1ccbf4c07f4ed87fed05a2f10e3bf494342b4078ac3c2abfe73ffc92b470  07ede22b50c691b5acd4884b1d5c3648c836c286128773d8ff8118fa5f41346e  records/study/run_logs/TY-rwe1-b07/work/engine.log
683063cee553c9ade5637a6e163caa451dd32c5006334f336b1c774c1bacebec  b0885e5d9fe722945579c6105988ad692b894975d893c9b01c33ab1c7937f68d  records/study/run_logs/TY-rwe1-b08/work.observe/cost.json
1c1bfa6ab5926ca60eff50c65904ba91333824a82d39d5406a1c7544a5d2fcc8  36a9c1f75e54c0715c4c645c6dd83de5f3854deb89ee0c00308b91092c959d44  records/study/run_logs/TY-rwe1-b08/work/engine.log
cd66194cd2eb19d0c02e319f08f79f94b4d812b6e448ccc44d8f03b1c6e8a9f6  8995e52f05f656367c629c28a750a4378b9202d7b0543fae778465c10d5abfb9  records/study/run_logs/TY-rwe1-b09/work.observe/cost.json
a5c2093a7c3c56d5bbcce4139ac2d6595114adb936e2964028623f7f6e1c3646  eaaa9f94f75ba48cb7dae4187e31d19f1a97ec01bae588e19187f332c6f0a257  records/study/run_logs/TY-rwe1-b09/work/engine.log
049777ddab3fe62f44eeb20dc644b2365fc3069bccfa2f9e6e5f6c2f67dd16dd  ba40aa8741d026dbd25faa8cb18d7d50382f71a30cbca921fd24ffbb9b4a9666  records/study/run_logs/TY-rwe1-b10/work.observe/cost.json
c20c1f3f482cd192f2b38c49fd4fc0c118769d422e449e173f66dc02f253ca97  b54ffd75ad3104635eebc5820cac131402f202a7e993b7f60059f63d85b04ac9  records/study/run_logs/TY-rwe1-b10/work/engine.log
289b2bdb2b2baaaea319e229d86cdd0bbe91da6d07800f6b53e49fc87cb85b4c  59c4716aeda500a2bfcb5d9aacb1e67ef0f08fd4de9be17a3782c9f71564c8df  records/study/run_logs/TY-rwe1-c01/work.observe/cost.json
0ab7e5c6f998054c54f4712f651357bc7a45114bd4605247d64698a2241c373b  1d691e7817083a465365ddb683d66e0fd587705e5acd91802f792011ce43b96a  records/study/run_logs/TY-rwe1-c01/work/engine.log
35fbf137a2b547f4f4585d3cd34d47a0edf311d062c45fddd2848056010f7d94  eeed8977313d8c505ec39309891a09b3b4f47589a82d03642c4c6734edd9b257  records/study/run_logs/TY-rwe1-c01/work/selection.json
c5543c1b6caa79e61b468fa8f134c27880dcf93b7dc0ea4759be42406513ce83  0e009c116260694e6af367fb32dadd402b4a340dd220e392d3f6064987848f23  records/study/run_logs/TY-rwe1-c02/work.observe/cost.json
0040eb19da62729d1d5fbb302a7ff7840494ea6467f9b27c6d7e692059d899df  48f0d401d382efeda7dc44acd573859df92681b28dd0fb33f6583c87e1b78345  records/study/run_logs/TY-rwe1-c02/work/engine.log
c10ae341c9baecf19c857c248027e5b095421ae8f70d22337bc3746bcc4bb093  56c887c76d4656d30bc3bd238a64b4f78a9624aea92b9b62836a8a4283e15eb2  records/study/run_logs/TY-rwe1-c02/work/selection.json
f310c801751163329bd65cadb1b558cecae4915e4215e438c01499cb09b1d4ab  d9dfc35088c8f5bd46b9e22d5b1dec278ccb28d2e3afe79232f3e8afef329707  records/study/run_logs/TY-rwe1-c03/work.observe/cost.json
993610c8161ca3abf740374ba0a9e529f25c7e65203084b666a126794022f805  3be1f71c6ee5de0fc631b95dfc7657f74fc33382e8a7412c06c80fc97abaf433  records/study/run_logs/TY-rwe1-c03/work/engine.log
0215024ec5922bb81aefec8aea840c85dfb57b061e18f13112d8cd2e0de7e4e7  7ea6df8ca3fcdff12f727edbf6822484c5000a21a31931bddd88a2d00ddb9811  records/study/run_logs/TY-rwe1-c03/work/selection.json
733ca3fe13564f69f536d477875d26c2549d6e8317c213286e529a81d7b90a55  e9783a12ca9528c6c37d6e089d1942bca9f74605aec5431e59dad2bc216a7cb5  records/study/run_logs/TY-rwe1-c04/work.observe/cost.json
3d7a2ce01094c7d14338a0ad42c0e6f722489171f51791e7b91c0b7007fea955  370c3088161f5e2cb9930610c1bb44e841ea206d3e724fdc2a8b5176a1da9831  records/study/run_logs/TY-rwe1-c04/work/engine.log
f405d8e1949a6c2ad41ce2fde11d02897bebba38b74d32dd72e248132455746e  892d4a82a515c0e32ece2becff1aca14d7541f96163fd4b71dde02cc854fd850  records/study/run_logs/TY-rwe1-c04/work/selection.json
051059dc9e8af78b2a37e6243159b73c2ca63d8cb57ae84f6952072cc27fd004  522251cfdf54576a8f13109fbbd1adad9fbb9f798e0752289fec82c8be1fd9f5  records/study/run_logs/TY-rwe1-c05/work.observe/cost.json
464a0dbdc74a74eb487069b2d61a211db47ba4fc25d64443f95c2c4aab786183  4b06d3df6c74dd0973b0f4e1af41505f02568dc2baafbabcba2c92f905c49a1d  records/study/run_logs/TY-rwe1-c05/work/engine.log
e25682d4aa6c3529f17c06e62873cea5d33680613fd7021f8f30b0cdb7d99383  b4251142ee681c05f8f03d06f02bcb9812c92882e70af10b6c50a56e5a542fb3  records/study/run_logs/TY-rwe1-c05/work/selection.json
8f12840f31eb628e7b2734a2fe368e9b9c12bdcb8cefa5075ee85ed06557edd2  6500f94284ac67a0afb6fad210074efd53a9f9efaabdfe57580074dac36f5b06  records/study/run_logs/TY-rwe1-c06/work.observe/cost.json
293750eceeb6b1c16a2a111b965f5d903ef2728053a4ec7361d047acf3c8a423  3a5edbf71c0bce049ff672d63fd6731b125f85f06917a5f64c651c347895e302  records/study/run_logs/TY-rwe1-c06/work/engine.log
537349b7b36eda0abdfe4e6db6a8456b1c11407eb3eb8b76c06a5bfbc7156ffc  94e0abdf0e5840109a1e8038860dad2b45913258f58cfd2e2d35df735b78701d  records/study/run_logs/TY-rwe1-c06/work/selection.json
fc166b9d536ad95aa05c4875f663690bc11d5dd6d0c60b5e1588179562b306f8  c04a1beb8a28a1b7967bd60f025d6d619670ba105ea0d3b136d7b4a4aeb05ef3  records/study/run_logs/TY-rwe1-c07/work.observe/cost.json
a6a7361c0e8e669a15b3a9e97950a47b80c90e080229b57874da78044839af06  df56927f423790bb6f6150949f5d848ebd159c1d51699f27f3e3582285052557  records/study/run_logs/TY-rwe1-c07/work/engine.log
5804cec42b73646dfffa75e88cddb169cabe58c46a7168134c24fde4f73383b4  9648367b0786edc6627e839e7e60cd795a4d198223eddc2e8dd85cb3f549fa19  records/study/run_logs/TY-rwe1-c07/work/selection.json
9910036820c70798d71da042735675f7620e2865b0c52b4c6fec99bfce0565ba  c030b1cda7783884abb24ece113397aeb27189ce3bfda54ee765e9d471b94ea3  records/study/run_logs/TY-rwe1-c08/work.observe/cost.json
b0b7f5946b9d03113f258338eb9e798a8de0485f79a7ac85b0a328086e16e7ce  a35353c2726e4db4b53b808f104733d8392c6f1bc08aaa7d6d31ced2dcafe55e  records/study/run_logs/TY-rwe1-c08/work/engine.log
e55674a249b99b07a0120a81def4a342179981174e381647826b7e617727e416  356b31f40fa542f43c3558cc43e822b5a959b76c797878edeb11557301b8a0c5  records/study/run_logs/TY-rwe1-c08/work/selection.json
37ebd8ceb53288b71b81288d478aeeedfbdf651c1348c5e54732d9ba02c50e3e  1d46fe59f99ce51ad47e09642bea514b63aa9810bd0f9f8b88c59f9ed2960e51  records/study/run_logs/TY-rwe1-c09/work.observe/cost.json
b9098f68b99ce641f3b377399257fd634a2fb4d503824f9b94873d5ad761c7a6  e13b848851016dbef073a01ebf620547985715ee2d74029ca36e1b0a367c3781  records/study/run_logs/TY-rwe1-c09/work/engine.log
9d0943e6f91ec18aceb4f2dab434c11e4dafdb49ac5d3ebeb4948c647cf62791  f78e8690378b547128623b817cd6f05df7a21e0ddde4166cba4fda8b94f1bcc7  records/study/run_logs/TY-rwe1-c09/work/selection.json
400958d7019aec4623f6720cd229ad8905589b986729f43db5f0cc28e8ec7a4c  c383129c138418763a0c31646e962a403af1f6e4404f11788f4a77077f6d6181  records/study/run_logs/TY-rwe1-c10/work.observe/cost.json
d9bc4fd08cac558a38377a3102e64891a501cd331fb25a0d757a2cba170fabba  7f333d07532c8247ec68836e8be411a458f69a89eaa2a8985d64c740b5d2fa51  records/study/run_logs/TY-rwe1-c10/work/engine.log
eae1650b42d7176d9f801d2f28e49a67a0ce852db37941811909e207e7df9925  52072e6f66e70b02190abe571c3e5bd126a7aa485a50121b6e53475024647913  records/study/run_logs/TY-rwe1-c10/work/selection.json
12c7546c32f1affab868169a2d8d4832613b49aa8bc62fbc014595726f4be597  a2cf2e828c2fb0565baf7ec6fb741604b784225302c01740a4ad89741b8f44e6  records/study/run_logs/TY-rwe1-h01@haiku_all/work.observe/cost.json
d0806b3f1001c1fa5b73586d9496d1a1037f58836292cef4940d47fdd66455f0  9a99e066b219ded52135e9400af2e0cf0138bbfd6542aebb2d73d4e1dc2ee143  records/study/run_logs/TY-rwe1-h01@haiku_all/work/engine.log
c40f33190d5cce060dc31706cbe268f6359be76daf8a04f64b53de20306f58d7  cb73639a8a9ec969e32cae71e6409f976d3a006d22546b4e753e3db1b26f27e3  records/study/run_logs/TY-rwe1-h01@haiku_all/work/selection.json
b0d222f7e4bbe74378bbc0c4c848935e577f00c9de0dafec9ade343bac011e5d  5ccaf86aa7a489f7ae09292c5f39c57b68e547877b39cf9b863d63339c2411a9  records/study/run_logs/TY-rwe1-h02@haiku_all/work.observe/cost.json
331a69f2d8d1a502f2abbe8c361a50dc6ca19c77847dbf4f1160e981192db4be  1cef675b98312082671a37fe0a9d13c93c6a866f1131560dc22c3fad65e01a21  records/study/run_logs/TY-rwe1-h02@haiku_all/work/engine.log
f2d6b303647b626fc2bf8bc166e03c606e3714ff6b08624885c3d3dabf9fa3b1  6e4fb92f03e122757ea3c83e3d7a131cf8f82d4abb30cc61087a4145af083e24  records/study/run_logs/TY-rwe1-h02@haiku_all/work/selection.json
5bc26831606fa28accc7abdae974243d2de63a88e48a03ee0e55d8263f919938  f3bf487ace95141d1444ae51773b518fcc24e040c91e08c3025df15234ba6988  records/study/run_logs/TY-rwe1-h03@haiku_all/work.observe/cost.json
698f74fc676f7c29e3c87f3fef4cfe4f603a708a3129c3ca48afb3f0fe9fc2c2  1b7208aafa6e053162c05826862425cc3587824d332df5fd425eef81c29975a1  records/study/run_logs/TY-rwe1-h03@haiku_all/work/engine.log
e8609f1ddd4f311e542c0a8b4cdb15e335210c2c0629bf280152bb31ee835b65  3811aa5607d466d0a4809fc69440ffd57c55ac7b3bf2ae5735603fdda5c23533  records/study/run_logs/TY-rwe1-h03@haiku_all/work/selection.json
3807e10d855c8de0782b978a5fcad5cb8d4c41a815e31a9c35a923cb9edf7ada  690d5c58a248bd3f29d93686f3e0fc3f37bacb4ec960135fad16eed1f4a6f961  records/study/run_logs/TY-rwe1-h04@haiku_all/work.observe/cost.json
5a3ae3bea2e142f51ddf445ddf0fff4a0c49accb8c16021bb190d3d987adfea6  72970b9fa3cf747b5f82db22cdae8fa23706c2c8ca86ca639928061edb5cd970  records/study/run_logs/TY-rwe1-h04@haiku_all/work/engine.log
5b6f9ee36a53681b3729a0e06a03baa10bf6d5d668ee033e931a3062dc741f52  5ffec72227985b7197bda35bef9648407649736d577e678ebdbab4daac545a10  records/study/run_logs/TY-rwe1-h04@haiku_all/work/selection.json
a0cb45a2ff8bfb070e081992e4530d1bf755ce070a2abf8f57904e64f04fd8f7  98b17b79eb2b123348dc94728b231e94706b5a23f3335aef7fdb85216ffc0808  records/study/run_logs/TY-rwe1-h05@haiku_all/work.observe/cost.json
cbcd2d867c2773c27ff8dc38fadd6e02846737b9811e910bae47df16728384a0  b7b2bed00365531abaaf49e247cf87ff56c6ca9ae2f21d1c940f07713e6a4246  records/study/run_logs/TY-rwe1-h05@haiku_all/work/engine.log
f770bdf602c30df9b7541fb236ba268ac4946ea836863d525fb853017305f839  98d589725dbf999eddf6e0a0e8127127141221c3e8c5e21a32c5ac067bd87dd9  records/study/run_logs/TY-rwe1-h06@haiku_all/work.observe/cost.json
56ee9f42ed9f6ad4e916fa0512d64ca3af8e5dbb7236f4f86be8962dc9069052  5b7a143f604b6f1ca773cf496416ea4ad5bcd13b078b0936c51f01dc59fc2cca  records/study/run_logs/TY-rwe1-h06@haiku_all/work/engine.log
05a922231242e811a5dfa7ebdb8abbdf1f5d5293f05397f98704103219b628bb  76e003c173f6da9be9470ef4e8904075c8fcc1ede0f6fa8f10292df0eb72e79e  records/study/run_logs/TY-rwe1-h06@haiku_all/work/selection.json
be25c85fb7a38c4e65030cf48bfec304e106ce853fa820343fe9f72282430dac  3224dbd9a73d6751b4a569e4e7825c14bc8cabd3c4ae340488900e2fefb38b05  records/study/run_logs/TY-rwe1-h07@haiku_all/work.observe/cost.json
16945db9e25c63aed2f21c2f08bd3d37a9f595ba6fc68139b71387c544f5e3c6  829292057a7b5db551c198617749a488d3980c72f7e724dda7d8363e607acf5c  records/study/run_logs/TY-rwe1-h07@haiku_all/work/engine.log
3eb55f3fe827b906e325231a36ff36e7a943ca8c6925d1c2807bd802aa1d45c0  0913ea5d4541681abbbdb4b09969a48614b6b2d5a196745be595a44fca8b9b7e  records/study/run_logs/TY-rwe1-h07@haiku_all/work/selection.json
d7f64c3b06e4a7feb3d59598ad9fee30fce4c815427ba39dc1a1785dac325ab9  24a966877c76744d15a1dcb03e5723c9e2ee7b5fb60f1542384c235116c74229  records/study/run_logs/TY-rwe1-h08@haiku_all/work.observe/cost.json
d2204ecbf574a8ab18363bd4cad5e4c866a3cea02357a4b0bf82d043d42bd5e9  f95aa0261a0963c0e71fc4ff9b1aa56d8b06c8304d6244f5fdb609ae3a7f62dd  records/study/run_logs/TY-rwe1-h08@haiku_all/work/engine.log
44ab8daae71556c90bda51cc5187af8dc41826e72c3a3e9c64f570e3097a7f92  3ac2753947608da09b626ce8089725c5e491533773758b4c050a760902ff44f6  records/study/run_logs/TY-rwe1-h08@haiku_all/work/selection.json
2a1f12fb70bc024fac3b4310702a18927bdbafd3055ec69ac07052ba41868412  fe70f2f0317d9aaea09e32d8d869c798cc8c3c54fd9e301574b16c6bcefeea14  records/study/run_logs/TY-rwe1-h09@haiku_all/work.observe/cost.json
15310e7d112ff9df7108296876258993b143c56e3a9b33c85bc8427e3487b1e9  474ee86eb378402f603045e3cc6d3c631a83b1cc733bc477e022431f30912c18  records/study/run_logs/TY-rwe1-h09@haiku_all/work/engine.log
0cd7dfd3f680741858eed88850e7991d3018f619b247be0904119a09da9dceae  654ea7e27dfcbd37fa96726d0e81c8b4a29f186d67490cd8bbbe641dc68b23cf  records/study/run_logs/TY-rwe1-h09@haiku_all/work/selection.json
452e05d7e6e9d762e7dc8d45bb3e820db718978a357d04f290790ff290e01e77  4243e8893dc2e9b8a4f29fcc3be321eb09a74abc27d670ec09af207e09197af8  records/study/run_logs/TY-rwe1-h10@haiku_all/work.observe/cost.json
c2c77993043134eeb37f66df35d8ca0c1784e667e871681db2bb36a8f5b5dbd0  0470f8215fb19989eba3687c72aafd1a22a58b2cf10bf5e3009a438a868d987c  records/study/run_logs/TY-rwe1-h10@haiku_all/work/engine.log
bf6bd15ee9f33b496e68b53ec3560f5d69250c52e7e8427dfc1da25534cd6a31  9888b850759e34c3b678928b65c3e74cd78d7f0773933fcb3812a8ef23a9a33c  records/study/run_logs/TY-rwe1-h10@haiku_all/work/selection.json
8cf10215872036bc16b8f33b5222419fae80b18b9f8300f368444cfef5723ba2  fffef3f5e4377df385828fc73ea5036d1668672193d8156f982c7186d2ef15ce  records/study/run_logs/TY-rwe1-m01@haiku_w/work.observe/cost.json
b733fe1eec48e010dc192bef0dce15ffaa9aa5b1839ac70cb8573bbaeea354ee  0e27a68800eec656c0f8206317a41193b86f7bd36966783a61adb988b7397b0c  records/study/run_logs/TY-rwe1-m01@haiku_w/work/engine.log
b4ae7c84cee0e5f87649de2054e7456fd17f84e044ebb539a6fe2a3090764646  9d0f3d3c5efe9e56817fd23c3ed1b830e88246debd1fb2115e158775dbc7b0ff  records/study/run_logs/TY-rwe1-m01@haiku_w/work/selection.json
bb460a37a1aa5dfe5f70e31560cbf09b52def756009867e3f160af7c514e6538  7d07ae2e2365c5d04838d0a0ce9fa77f58fa29d26eb98eeb8b62e7424e6bd6cb  records/study/run_logs/TY-rwe1-m02@haiku_w/work.observe/cost.json
45ad13f366398db51bc38efc65c58a18aceddd6c75e82e7b0d924fc4ccd0dc44  37bcca5889e88d7966113f65612f9801ce7a1b4a9af6a5361a2bef3f13948cec  records/study/run_logs/TY-rwe1-m02@haiku_w/work/engine.log
2a794a2a2858252a120df485239e4be36de1ad8bbc2bfcf2265973d474f668c0  f7c9e1d07d06b9622cb6d6544c5557e9ee9dc65257a0dfb337f8f5e1e8acc5df  records/study/run_logs/TY-rwe1-m02@haiku_w/work/selection.json
1abb51ab813d3c2956a8c28d92be1d32fed180e9cc56caf66f3d0f60ae86b4af  73bbad8cb1ec6ba1328205a4f842a554dc80339df9949bde2d10f7592748e6ac  records/study/run_logs/TY-rwe1-m03@haiku_w/work.observe/cost.json
d8c02a77ea456bbb483da28a4e6b85ff6411ab9c9beb68040f5601b03601b6dd  306339498a6d2c196c3f4566722dd3a3ae17fd1ffb3b6b8935cf117715a4794f  records/study/run_logs/TY-rwe1-m03@haiku_w/work/engine.log
42902cac7b3af331d3640e9655bfb10a32661ae61c7521cf547a3c60383405c7  836c24481c1d521a10cdb4121f0c0913a87dab9e19095e376d2721362797661e  records/study/run_logs/TY-rwe1-m03@haiku_w/work/selection.json
dd71b1017a01763fbce7113bae9b789e7cd4e24e5af84b0e14ddf5d766251b93  6fb089cb70abdbea3423d128eb5e917a5c49b9361105e613bc90c89714bb39df  records/study/run_logs/TY-rwe1-m04@haiku_w/work.observe/cost.json
cf74ab1121a7a6f9eff6f6d20b9585cb5d3e052697f8f7a1e0e380052b94e7ee  2d480b50071d69a5ba34d99d8d9497a3287f2e389ca8d07675f2be464b0cbdda  records/study/run_logs/TY-rwe1-m04@haiku_w/work/engine.log
cca02b7a4a6668744787e3b1e4b74477a0b76719dffd9f499243846fe8a1aff6  62eb23fa6798dbc6841dd14cc8ba07d8417098f945f4152345f1d83d0348fa9d  records/study/run_logs/TY-rwe1-m05@haiku_w/work.observe/cost.json
177546d2452159706a537d23b4c2539a88901ab0c1496ab4fef47f03e97beaf7  31f07210d979636a14268f0bc75861ed0df7817cfda668ce2714983a7fed8e80  records/study/run_logs/TY-rwe1-m05@haiku_w/work/engine.log
89a10012a523d55edfb59a7d12b5028c30d90553bd44986601e4d86e8807357a  0e053864a061cc9294fd64dcc8f7f1a4315ed0cba3729714898e89b782bb17a9  records/study/run_logs/TY-rwe1-m05@haiku_w/work/selection.json
fbef6b024491027568e30d5c2084a3b1da093b6f2eb7c07781fac9075321bc78  0e8910f4a10d57b1a51ccd48733211c38d86692f98f38913c6655b6cc40a7f06  records/study/run_logs/TY-rwe1-m06@haiku_w/work.observe/cost.json
0e895376ec70d8d086d4239fd4bbb4d4f62e9b98b37c83c264079f09db11377f  335d4399e61040a2ad2f6292a0a88fdaf284f4c507757e619f75d2a889db1d9e  records/study/run_logs/TY-rwe1-m06@haiku_w/work/engine.log
c10051c5ebf8664893336f0b591364ca77e073fb557795ae7c3f7de6843ea7f9  907e02c97c9f7ec2783a6a3c90675c1759aa4460c74bbbe3b6ca4e28e6a0a230  records/study/run_logs/TY-rwe1-m06@haiku_w/work/selection.json
d66b31f68e7a57f25f1f6023f05c8f6a442a135739885560e587a31df78522a0  f94a8bb16aa89e11ecdcbdb4f35a9a7db513e669ecffb6f3b0f6fb0b4d188a3f  records/study/run_logs/TY-rwe1-m07@haiku_w/work.observe/cost.json
a856b1beb86ae6932eb217b7505b067ff278f10465d7eae7dc201694eb5d3494  ea077a1bdcbff76185341fe940c661fc28e83a11cf769a332b52fc28a8c32ab1  records/study/run_logs/TY-rwe1-m07@haiku_w/work/engine.log
1bc21218fd8d74de12fd4850658b07528f95f9602c357c888aed69eb29c742a9  25191e1720abcd7570e98883b365aef0e55709c02318b4e4b22e9c64cfbd9ae5  records/study/run_logs/TY-rwe1-m07@haiku_w/work/selection.json
3db0d4f85869b85e444c2ce65f1b7647967400fe456a7054755f93174a404935  a9281be51321bc05e78b54087fbca05f140c11c23d0a3c12d2431a04816f6b41  records/study/run_logs/TY-rwe1-m08@haiku_w/work.observe/cost.json
a940dbadf40b10e599531446f3656dc4b603309d2e3ae5b64330a54b4eca9446  1df262bda1219487dcde3f0043edffb57344b3e5107eef146acc01a0ddb9e596  records/study/run_logs/TY-rwe1-m08@haiku_w/work/engine.log
b6877b78b26c00c88642ab5918a89be2e386d5980fec278ac1aca18c6706c5eb  e54662237906c727a59c749aa471521958ea2716104222db20815281a7b83f47  records/study/run_logs/TY-rwe1-m08@haiku_w/work/selection.json
0679e155bb696f01b624f2e960fe225599368c251ac8b9e050d8859b19362067  b332b44aa4593db5479575dc897882515f0015b7f6f16a945cbc0b2d65b9bf51  records/study/run_logs/TY-rwe1-m09@haiku_w/work.observe/cost.json
08f0b163379f29d60924d2197c73853691037b9e60780a705e94ed0a1a07448f  666545175155b9e64253eac8cc297516b939bc17ad703c137a605013ba4ef9e2  records/study/run_logs/TY-rwe1-m09@haiku_w/work/engine.log
881ef762a402c8d11320e93500297444dac175b68defee7c4798f79ffcf1d044  9dc5cd6d18fc4db7229f89dce7ddecf97dea37bd4f772ebb469aed1875ef92c0  records/study/run_logs/TY-rwe1-m09@haiku_w/work/selection.json
40d9433bdc502e16417172cab35e081b4edfa9f867a5ae71ddf670598a894e2c  b4d0de7cfe73b994ee842192f9cc373847bdb542ae31b8244ecacb395df7af22  records/study/run_logs/TY-rwe1-m10@haiku_w/work.observe/cost.json
e3bcbbeb0ab7528fe40be9b63490a52ed470ffe7c5cdbdc6d64bdf2e36927f11  420c6743fe683cff61b88ca2c336e016023ba3ea6d611dbea23149068089b239  records/study/run_logs/TY-rwe1-m10@haiku_w/work/engine.log
3fa6b18914bf60e89b5fc6dfb5549d7f600ca6affdbaca6ef2e4b463a10e1216  26dff96dfbf9bfa92cf334c679b29ea0c398c8b75b5220e58df08004f4be2ed6  records/study/run_logs/TY-rwe1-m10@haiku_w/work/selection.json
b72929ef901142ec79b9f55cbb56f32a94c6722f1e7d6a075f7bb24ccb2f265a  58c24697e78d99904524413cd3d3cd15a6d2d7537fe3d54ee3ebc354b39b139b  records/study2_HAB/PROTOCOL.md
a9b2bad7aa7c0f7f73d2dd76cfb4031d6a27e8f9cda9d3e5037e9d22266c6608  977f66cc124bb56aea1221ed79ab01949cb682403bac1d51a37ca5ce027c8458  records/study2_HAB/run_logs/TY-hab1-b01/cost.json
01b95e6c4197ed8c5b1bb5917806437a9013da5af943be9b847503929dc722a9  a19bfda623fd4f58af63e46f6e9094cc7d2e4ae6d4f71da7d6e76c9382e273f0  records/study2_HAB/run_logs/TY-hab1-b02/cost.json
51e73578baee2bae8b2963552703682c0df499d79a5c5fd0cc60623111db1c3a  a7018c4af40b968891263949e7e2ac004cfbdb6ef506123dfcdcedee8ef1e8dc  records/study2_HAB/run_logs/TY-hab1-b03/cost.json
357e2ae96e955a7c10cfe0a0c21da9679c7c9eeea3cc01c306e2dff3f16239f7  cc977b924f8181824ec318cb085b873ae8ac47f1955c3ed8a7f6badaa918365f  records/study2_HAB/run_logs/TY-hab1-b04/cost.json
76eebf42c8fa944abad475a8e11dbebda3a870ccb4425bf7bce620777040d75e  153e7d341adce03eed7042211c90b0b629cc3d5158e1b890aa0f5eaadbdae581  records/study2_HAB/run_logs/TY-hab1-b05/cost.json
63d690c13922d954c92692a655bec35d437a5cbe2ba4820fa037aaa39cdf9eff  4752ed89084f098d72dc062ff065f456a614a8956744f31cfe946f03935f0e91  records/study2_HAB/run_logs/TY-hab1-c01/cost.json
4055664d2c93f81b37d8c56b9bed69857b6935bd202d497f1de5f55c33e258dd  d92d4c9fb57cfb26fc68df9995a58775798b4f77b2db4c3aa9340e9908f86b61  records/study2_HAB/run_logs/TY-hab1-c01/selection.json
acf1a4fd45c96a11b590723ee469c4737db1549d0fb7feba512dfb4d45a85f4d  5edf8c1b8f287d33d50872585963282438309cfd3f66118d61b074dace57eb06  records/study2_HAB/run_logs/TY-hab1-c02/cost.json
648d301495bd7b1fb8022d00cbb321f68a04db380396952c7c00bc457288e4b3  613555d3272b5880a911b45cab4bc89bf03fa39ea0b91484630fc052996c2da1  records/study2_HAB/run_logs/TY-hab1-c02/selection.json
c252c01cb96f2bfd5c120728802a652058ab8b24c51d2d653d7a59b56d25ba31  349569d0fc1146e8578f9436d455f007dad099ef9b19c391146cb5dcc6d3e50f  records/study2_HAB/run_logs/TY-hab1-c03/cost.json
ce65650e6f96d5104eb033103ef493eb2d76e3992fccb6fe81586f69ba4a5f73  420c5c5495c805b8ec6935e5c2f356f82f7f0f66a423c8da688cd2d1349bab89  records/study2_HAB/run_logs/TY-hab1-c03/selection.json
e90707849e7bea8e11fff367a8d84e747defe641e73fa7537dedb859f2c5b39e  de140fb293ccb3646272ed536705363438171ce67d67f143cba9ac2a4060c9a7  records/study2_HAB/run_logs/TY-hab1-c04/cost.json
74c7497b32e213821d6a683876bf82b4b1cf6fb94e3d5bb04f69591a86ec5a00  f1c0c3ad708d57cd96552c2cc63c65a7a875137f348a2930f938a79e1b8135b4  records/study2_HAB/run_logs/TY-hab1-c04/selection.json
a58f6722d9d2cd6f83be9a447c1f6c2766d10748c2d136d8e41324a052cc9448  5f983617d7c8f7cd7567adb1994265ea739a942e89ef8cff80411f5c84848017  records/study2_HAB/run_logs/TY-hab1-c05/cost.json
38e9247b1067f52a11880cd7affef5538d2c632474e5341d986796f90b04dfca  889bad5ac63624c8c7cbffc2d978212f759979c136b6decd7764731c9341ab23  records/study2_HAB/run_logs/TY-hab1-c05/selection.json
30c4e40612b8737ed0711d3da0cf4c321acba1eef9b1b6fb49d5526bd5c39c51  3e72ec324ae53e51f4deb538cd5d39c8765323f4dbefc37bbf70a0a4e92ade3b  records/study3_EHRSQL/PROTOCOL.md
5110153ab048c02e88c3c139eba7fc14512ad7980cb69e402db1abc562325c24  173eb66f7c42066090e3e7d958120294455e11e48ff3c365667114b7f1cc38e9  records/study3_EHRSQL/results/SETUP_AUDIT.md
4aa77825ff881595c329801146b7a877a3ca1f0370a9ff83f2592bb4573c59a5  70abcb084965494175e7c2f5abdadefbe694b174253010040b15970ab8f3b790  records/study3_EHRSQL/run_logs/TY-ehrsql1-b01/cost.json
62a156f26844d45c2f4538ad36223b24cf1cbf47a078b7ed874b5c9f536bc904  a17dc6f97de0eb3af0243cfa718aa26f817a71b6662e66fd988eca8a1bd1592a  records/study3_EHRSQL/run_logs/TY-ehrsql1-b02/cost.json
6ac0e238d2f5295aca8f9c82d088497990471f429be8cb032107fe3ed0590e30  8294152797f686c5480a92b659896d864ea2912ed2bb3de44bb894d908384241  records/study3_EHRSQL/run_logs/TY-ehrsql1-b03/cost.json
1839235875f065b56065f0874fbcd82278891cb16996a64b747ff3a3f545317f  92366be9e5378f27f2491b87790bdd21a30f807bb747a2636f3f27387a1f9943  records/study3_EHRSQL/run_logs/TY-ehrsql1-b04/cost.json
4fd29a24592ffa024b8f6c80bd46ac603dcb3a2fce0c0a82b2de8c323b2b23a1  f3d328adb1b664de98e4860dd4eda6790e3166e69fc060ddd3cd53ce9329ca13  records/study3_EHRSQL/run_logs/TY-ehrsql1-b05/cost.json
ff225b143210bb2ae55fd8b7a2654394a63f6be18b3af31bebbb8fe9354bb7de  2e304bee929397900cf80ff24b0afcd4e4b44f194baa5a40b55b1ecda0d9d849  records/study3_EHRSQL/run_logs/TY-ehrsql1-c01/cost.json
d195279e3d5334ce75f3253c418517ae5fa2e408ce9ef7630fcd31b5fe787b7c  1f84080cb17ee66a98d10a42d388d2e204d1e84d93c98a3a52d35e1e597391b7  records/study3_EHRSQL/run_logs/TY-ehrsql1-c01/selection.json
4e42128363bca28b5087ce8b69aad6928181d90cc458a199a89229a16af3620d  fb9aef677edd69790c8414f4944482e85a61447b049a57b8fd8831bac131198b  records/study3_EHRSQL/run_logs/TY-ehrsql1-c02/cost.json
e2c7adc4884fafdf0993e82322d86648663057df0d1a03c9e756525bc282de9e  21cf45894b0cdcd1b58452344db2f3b49faac9cdb8a3568df1adaaf3322dd276  records/study3_EHRSQL/run_logs/TY-ehrsql1-c02/selection.json
937cbc6186a7dedb2f8628491c2467c2cfbd0da842d27e20da416a6699db9db5  50a178b48e2098f1bc7a4ca7a745016ad89014c19026b1e8941786a74e8de0e1  records/study3_EHRSQL/run_logs/TY-ehrsql1-c03/cost.json
9406fc53569f7130aaf372e72263acbfafc34a431252c4c2074d8c840e9c7931  10f1b1510bfff017cbee17ca0eda29dabf3770064fa20bbc2b85208383d629a8  records/study3_EHRSQL/run_logs/TY-ehrsql1-c03/selection.json
e633be28c1280180e1fb42b199e0e373ec55c02f2f9a22e0c03dbfdc738d1360  08392f028e99cd27b291f29f6e265d604d7804ba1ca8f0b454e39fff88b8a331  records/study3_EHRSQL/run_logs/TY-ehrsql1-c04/cost.json
c1b98b2f5b917b9880b5a72b20eefd39ade2979db519ac604da84a1ef29808a7  15b579af1708926ce75fcc53a3f1c6d14f340c1f9c6701678a8fd2afc2011276  records/study3_EHRSQL/run_logs/TY-ehrsql1-c04/selection.json
1d9ce7fe73f7fc65cd1bef4784c7ab6110b6ceffbd85b3d6e6907e4f361e96a6  9fb9b4f6e14da5cc9195d6678096799eff41ef3ad19ba3756e8a4621c555d9dc  records/study3_EHRSQL/run_logs/TY-ehrsql1-c05/cost.json
999c3dce19ebf5061218b87325454dbdcc24b6b333071fa59bc2a6c5c809d387  d66e1e27b1c38ae72e40c1c2d8dfb8fb8cb5c2981115d266a3c744f8129186eb  records/study3_EHRSQL/run_logs/TY-ehrsql1-c05/selection.json
350f173b513e406dac5b7a3a1a23dc2806f781391d7aa7f37a0a30f0ed85cb4f  8801f209058216bc12d3539b02e391f36b751404acd3c377b91992ce16da0186  records/study3_EHRSQL/run_logs/TY-ehrsql2-c01/cost.json
359e66d8d183ceca7acbeea67675378c688fb94018a9877eed1304304fa1411b  9df25c824da341aa4a3dd0aa8f5b8c66143c98e5816743550ded3ba532009619  records/study3_EHRSQL/run_logs/TY-ehrsql2-c01/engine.log
11a0a5e6a4302bacf694a2545a07c0bb58278159650ce3740830145a7261cbcf  ca379a0d0c595d380acb0206208807dba90e5a8c360c1ba785127d8ba0916e45  records/study3_EHRSQL/run_logs/TY-ehrsql2-c01/selection.json
32eac52b8d8d6f2ec06d139ca2e0b9670fb8a0d72ad81836f91b0019cfa48a06  d40551dc754a052d6fd4f1f23ae451e09fd8fc1f42d083d6b4634a71339960b2  records/study3_EHRSQL/run_logs/TY-ehrsql2-c02/cost.json
2adbc7697a724563909863be06854fb9c5f7ec91891755ccb2c434fa8dcab68d  12a834e5a4e393377213e9a434e4da875f87a6b81ebfa6a4e8f9667c2e413444  records/study3_EHRSQL/run_logs/TY-ehrsql2-c02/engine.log
9549c4d5e0c3acad44eca1d28698bc1c89f2a9e90f257c0957c3257002b37397  b0c8135b65127db6f0fda163ab0746bbccc4d64f6530d6ddcce9305aa12be163  records/study3_EHRSQL/run_logs/TY-ehrsql2-c02/selection.json
b57ec25d2a57ebb8b22b0a21628498d968df9bc1ea2163d283bbe3dceff071bf  c6d7e24c9faf1e2aa99b9f60c76472b1a19baaf53be03e2a31fa77e2feadc1b0  records/study3_EHRSQL/run_logs/TY-ehrsql2-c03/cost.json
dd808a62d189e196d5886e8009d5aee1d004e3f488e20667dc22e56379a0d7c2  3f5624035a3c62bcce881941232b5deb73605b43f6b4818af5aaec433fa60ff4  records/study3_EHRSQL/run_logs/TY-ehrsql2-c03/engine.log
7d75c7621d4f0c0ea8360e0cba212e6023f11c521ce9136fe9d162ee448e94df  c5d06ec82a518e197fac6db29f500fc8b1b357e5e11584da3a8f28c948b6dbbc  records/study3_EHRSQL/run_logs/TY-ehrsql2-c03/selection.json
64c62661f5730f22be443a7daaf024cbac3a0d05b661ae87861765747e88cf57  b7209bdfa3546c00d16431b404e39c150509116d5ddb36519a6de224c4e0613f  records/study3_EHRSQL/run_logs/TY-ehrsql2-c04/cost.json
a6f7c024bbbbffbd5b495913dc730644ef287ee6e0b72e4dde91224dd1d841c9  4a0cb5cbaa202c4cb45a3e5d07ad8eeafb3d939028f4412a51e3a8d5aed96356  records/study3_EHRSQL/run_logs/TY-ehrsql2-c04/engine.log
9d23c16d45d7515db566b70e88d79791560613b93c5aae024fc39a62ef389728  af443cb10cb26714fed6021f068b28cc9693443630cdc5fb3a57e44703bdccff  records/study3_EHRSQL/run_logs/TY-ehrsql2-c04/selection.json
902243f2fbba2f1aefddde018686d0c12dd7c5a0cdd6aae0492c64c5a2b76d9d  253c265563094b2699975b1257a45262e6991e3d8284f360f39cef6a5a683d3c  records/study3_EHRSQL/run_logs/TY-ehrsql2-c05/cost.json
126b7150523279bda7c3f7f963f801ba38f37b4f44171c36fc7c08e70ec98b96  1eaa4c9ad8a95aad8d1be969cfed02d462cb6628240a15e6f48975d9b5343809  records/study3_EHRSQL/run_logs/TY-ehrsql2-c05/engine.log
9a47015e7f8150ee74d5a8a1a9795db50949d9b843cb867f5621d51bc636329b  23cfe125a249cace30321de38b45e35876ef84658eeb579240c7a163aa5c9295  records/study3_EHRSQL/run_logs/TY-ehrsql2-c05/selection.json
fae2e6bf94731afc4b5a2821a6d14f061446b4f64ba85d82a33147805dd8cebb  bb8ada02edc460fc8dfca8db40de33ce5324a4d45fe9b1b2d4e8c56752c2f1cc  records/study4_FAERS/PROTOCOL.md
cd8af444f0fe24b032bdea08319b83b8681cd7d24f3a0527bfbb248c436f3da2  7f1716fa625c83fb77c13cba7428096ac255bfe96f828d400b508fb8f6e04d02  records/study4_FAERS/results/PILOT_NOTE.md
4237e2f4a30041bc2738150636c7e730eaf66ddea464c27dc1509fd123148314  33e8243553e8a8098d8e96c4dfbf7143f1b233c145d35ac78b452d642ff50cd0  records/study5_selfcheck/EXPECTED_SENT_PROMPT.txt
c1428d9a683fbbe1e3b23604536ca808b89585cd46ce9a17d39e28696ccc94f8  d04cfacfe1115dac5025d5bba8305b7076e9296de70d48a55e0e3001e8b9d6df  records/study5_selfcheck/PLAN_matched_worker_2026-11-27.md
08b451f3f6795caf0438a5b2bc8568993696cc69c5901e32b4d8082ddc339c93  299a44962eea4c2a7b919fb586e1de4ae5eeb980b06e9aa0388efdbca2ab712f  records/study5_selfcheck/SELF_CHECK_PROMPT.txt
808764071bcf0c545ae7e6f5053cc76878e5d3eca1cd1371be018b3b13cdf704  0f9d2f43cd583b01078010d0181b945e91a96a424b38a49baa5e0ecd5f883dba  records/study5_selfcheck/new_scripts/DIFF_against_originals.txt
a18de98c84e792a07e5f7c72b603bfdf1dce4c43084aedba129f6b3b541f1ecf  999584369b4a60f1e868ed82ada84cc8a480790791a8de53c52aeb17c0eaa08e  records/study5_selfcheck/new_scripts/drycheck_no_model.py
de460549f6f3333b37eba5b51914e5076baac46c83c199b78d55de7445cb858e  11b888ec8a771d30690c11022b15e407f1c2edc43098faf9cecca03054523982  records/study5_selfcheck/new_scripts/dyn_arm_mw.py
438f3fadc5cc122281953f436054739648d90eb0492deb2fd535d4f0898693b5  eba51c04775e848e30696d0f62479a56550183f348a99fb65d1c0bbd7730018d  records/study5_selfcheck/new_scripts/run2_mw.sbatch
bd65047f5bf351c42c5aa1485de84a89f7b97e4f890fcb66e748af7405bae782  2186535d06f2ab9cf3961242347ba097d3831f1fc5dddf0a6b8b860361b8b76f  records/study5_selfcheck/new_scripts/run_inside2_mw.sh
858d74d77a281d387c971e361e41e8e40770ae95724517a557e277a544a6a8c3  730c25bc929c3e6932242f88d37a4c8401e8b0dba64c4f6a01d1db98106cbac5  records/study5_selfcheck/results/runs_table.csv
50a872d80d8faf39da94e425e7f2c01743b32ec8c2f245bd9431ab7ea41fb690  8cb005591a08e2eddfcde2582748ad65c4ea64b7a20e102f85991534632f5c43  records/study5_selfcheck/run_logs/TY-hab1-mwa01/job-41599073.log
b6470673657e7552750995585403b9faedabef680a1585b2bba11284d9b4de68  31e3d03752d3cb77a1d8621ae9c0a84360dc6d7241628f23ed624dcf357263d7  records/study5_selfcheck/run_logs/TY-hab1-mwa01/work.observe/cost.json
773dc1408963fb33faab1513c57ea846f525e04f981be91672c32d95d7f38025  8791642645704e9f5b373a7bccfe4702cc597a678d287bbc65620d91adbf0c55  records/study5_selfcheck/run_logs/TY-hab1-mwa01/work.observe/sessions.jsonl
d8993831faf90f95fa972540a08f79648e9d1788d397ac8478a509e317e28679  c8d436c36a3faa22f189c44a23b924e2f07fa7c7a5e856bdbb4464e2c1b14fa3  records/study5_selfcheck/run_logs/TY-hab1-mwa01/work/engine.log
a2f1f4269969eb7463b7088dbc91bfa2b581cacfb88bc4635f96f4fa998f7647  b0d2eb3e0250e93d5b46d8cd9c16df7087590647b7cab72a20cb5cbd9ac7bdbb  records/study5_selfcheck/run_logs/TY-hab1-mwa01/work/selection.json
e3ce8a5a12c0df0f0eb6ae0bc6293a5de1c21e18e7e5aa77cd656745c93bc0fb  b8f3c9269250c4d1c153e1b11ec416ba3835b79214f96e4e9cee67418f4b2aa2  records/study5_selfcheck/run_logs/TY-hab1-mwa02/job-41599101.log
7d2eac96424ebbc3181e01c446d3946beacf5e38205e2ffa9ed78c289dd1cb22  5189b905b062095caa92ebaf9e9c60b8193b320ce4474aa8f83817945fcec448  records/study5_selfcheck/run_logs/TY-hab1-mwa02/work.observe/cost.json
420000dea299a2fce7f846909c0c671a19b00c3ce5235bddcd98c5b11d679a10  76af09ad4e39ed113c8d63e68c2e739b20c0a59ce2bd6b20b47366dab3dfffec  records/study5_selfcheck/run_logs/TY-hab1-mwa02/work.observe/sessions.jsonl
64e800b0d60b9700b2509257b5b0967c2fa4961aafcf077669263a024eff9585  d0fa68e308e1189e98f2208f213c64fc0ff3835379a122f348236b5ae150fa4d  records/study5_selfcheck/run_logs/TY-hab1-mwa02/work/engine.log
b0548919753a41d3c93e790074db7aee27a9e7e0332378ea3dcd8686c951c4f6  836b982083bb0092607d769a5536804325a4ac52669c3aad420ae922e28c54af  records/study5_selfcheck/run_logs/TY-hab1-mwa02/work/selection.json
91b1fdb96922e76bbd4a1dc74b86d31e0b8aa56a75f91b5a3116aea8c5f65f74  0d7a0e22309dd698cf7e3a94496dc1f7427884ce6b966b2b45ebc43284b255f4  records/study5_selfcheck/run_logs/TY-hab1-mwa03/job-41599125.log
8274bf106562817f03297709cebf0a347ec4547c6be3f8f3ae07d7309d980446  872b2715654c549db251e5b99cdd1ab2d7408aeca7144de9b010f01d237cd596  records/study5_selfcheck/run_logs/TY-hab1-mwa03/work.observe/cost.json
b629f862970103619efc9164c063f7aadbb718d99ac21249dbe86eae9b2c83a9  a024e042f981b2c9614b90d22dbf16e16dc876b1121e910433ac3a7bc02f70eb  records/study5_selfcheck/run_logs/TY-hab1-mwa03/work.observe/sessions.jsonl
b7832c47346fb8bb9b4338340df58a16164ebc61fcc3345f5d56f5c597dc50fd  d14616ea6bd2b7e7d8a5c11a652134781e16cc9a65367d458bb3df4d2a4daa0e  records/study5_selfcheck/run_logs/TY-hab1-mwa03/work/engine.log
5db2b78059130179dbd2a2949511320eaa000b00e3c4b20c98122a5878df97b4  0f7dd537e9189044ed71600badc83febe64c7e8829f629cb665e3038fe1bc436  records/study5_selfcheck/run_logs/TY-hab1-mwa03/work/selection.json
dc94b68a06102ff5261e72c80ab496612d4005f9ad2be82961ad509ca7be5f44  b70350464ab879f65bc101b0904c500d525fec8d064265f58f3ba4bb069cabb5  records/study5_selfcheck/run_logs/TY-hab1-mwa04/job-41599160.log
8c74bcbac80e075c6fe866eda05132436996b71a33bf8e2913d0a87ee31d5386  6ec405bf4e03a30998420445591f088217eea8acc5f17b58d656308acbc28578  records/study5_selfcheck/run_logs/TY-hab1-mwa04/work.observe/cost.json
620efe96e25076be489f475af34ff77432cdfb25f3e3d615d0a043993565a28c  beb9f750c17c9203c894721906b1602295309cee34cd2d91e3e9500dee6a8d9b  records/study5_selfcheck/run_logs/TY-hab1-mwa04/work.observe/sessions.jsonl
f264431f223d3f307090a198241d9d28a593da7c5a690a88def6a1b58fe8a854  c71f9973b7afe64471ca4374d24e26e558020f601a07349bc3dac2343dc2250e  records/study5_selfcheck/run_logs/TY-hab1-mwa04/work/engine.log
f1604173b3054c6d7872a895c2391afd48aa3df5d839f5014a87888fcd40c440  ce6832d9b5a11a4baa5c216a7cc6f66e0d288ac712b30692494200992cf17f77  records/study5_selfcheck/run_logs/TY-hab1-mwa04/work/selection.json
b56e2fc621b48df3777ae9a4b89ab1732543b651d7036ee0ac58fccb58aebd62  dad6a49db9472bd0eeca69464ab12003e65597d068242ba89751d3e60e4160ec  records/study5_selfcheck/run_logs/TY-hab1-mwa05/job-41599201.log
5f093aee9277b01ce7f1065a20a72056b287feb3e3fd259a63613c5bdba75564  6626c3f9567e70527d0a3b9804357aa7bcaf26da4265abf103cc470284639099  records/study5_selfcheck/run_logs/TY-hab1-mwa05/work.observe/cost.json
f66da3e38d2f860505de3cc864e871b4e085446686c8be023244fa647013da4f  d48e356e70708f8ef8d814f766a670b412b11d90b8ee07a8589e6b73d813ba40  records/study5_selfcheck/run_logs/TY-hab1-mwa05/work.observe/sessions.jsonl
c408125f532af81f191674e3827e1659252f62b2cf3a05b3852dfff65c1a15d5  2e85d6dfcf1f124c86ab936f76b6b336b46bd97d023a0bef7e2bed9a0a474c50  records/study5_selfcheck/run_logs/TY-hab1-mwa05/work/engine.log
dea07880c3afe47270c1d99c72606cbbd66d255164aff48c7568b3aa46d71b06  02333690592b58cbc5302c965bb9ea20aced4f53c5b659c95b0c568884be09a0  records/study5_selfcheck/run_logs/TY-hab1-mwa05/work/selection.json
1a13e2d6be04b26639139679da16a65f70d19c33620f36ebd5a023301c772bbc  d484eb74fd5c98e3d4c0e4c4c3efea41fbef4c2e31f78672f58a7dad080fdbbc  records/study5_selfcheck/run_logs/TY-hab1-mwa06/job-41599232.log
852a73602b46b3ea8ca68921f3135b8738ea27c5a05c69aeac8059109a7181fe  0191ecd0b0c9c9cf35e4fe0c839259679e211b0aa934c78ccf9b0273e9d32d11  records/study5_selfcheck/run_logs/TY-hab1-mwa06/work.observe/cost.json
cc97c05eabb0bb9222426b306d6aad7ee76db7da173d087e41561585ba058e4e  c7aa8638458fbc719336f44860acb54e928566727f553a0b9f75243ebe713cc3  records/study5_selfcheck/run_logs/TY-hab1-mwa06/work.observe/sessions.jsonl
b9e4f4ebba328b731f4a62ac7e95a1464fd0900dbd1244ef34984c84c822c9b1  e4d8243fd367663c9bb414989577d314c8a4dd1997cc558064e120ec9604edd0  records/study5_selfcheck/run_logs/TY-hab1-mwa06/work/engine.log
df831e329a4eb13e57210bc804b5a00c0de4e6b6766137468b286be92bcd47ac  4c0cbe7dad24c46b5d5e0abf8cf0892de62b0c6f17c5343b6cd2301599b63056  records/study5_selfcheck/run_logs/TY-hab1-mwa06/work/selection.json
02bf2996053bec5a9fdbf79366aeea4390980b80dc73734e59b3d6ba2bed9f13  4c5f577d7e471483006c7914d168ba94b481f07a11ec21ee2d4eb3dd4d1b1589  records/study5_selfcheck/run_logs/TY-hab1-mwa07/job-41599255.log
d2a4ea3a180610a2f89cd08a08f35d9b8b843daad17ccaaf92845cd6031f9270  9901d896376d555af82f130a32a6f9d4ed225e04bc169d500d6e1efc7b38e24b  records/study5_selfcheck/run_logs/TY-hab1-mwa07/work.observe/cost.json
05363c7fc659e73ceaf51f104c3e1dc63743fed7f542ef870bce66dca6a70038  ea804858f0c2b69358878f21db92a53092093f051f66837279bc3240e3f6d0a9  records/study5_selfcheck/run_logs/TY-hab1-mwa07/work.observe/sessions.jsonl
1b4699f4dadac0ad3db0a6f326408588e8c0841d482a517476cd99dca0df63bf  f655a0005a6714da648abf992257ceef4208c7a71f07a90dc3138f2ee9ae8b79  records/study5_selfcheck/run_logs/TY-hab1-mwa07/work/engine.log
a8a69d1efb1931f76bf6d67e2d297f6b1a0328af34740b0e8cdfe0c37507513c  139f9be674180e18e2c9dc0baaeb6ff0b28c3b5de28713b5b43dfada37876021  records/study5_selfcheck/run_logs/TY-hab1-mwa07/work/selection.json
cc2ce3a30c331fe9d4968a4600f2e5b84c99ea88a990727d31e7252c0ea3815d  ce47a1c403b8832bb816e5ff5d02908e42b128abe0c8129eb069e182d684dd3a  records/study5_selfcheck/run_logs/TY-hab1-mwa08/job-41599284.log
85373684cfdabc44d952e6141b5a820e76ba5beeff9d99c7a2c33754902d46a1  5293aab19401d1e16793a01e522c8903389e3c31b8a3bae97ea4c85abbbbcd64  records/study5_selfcheck/run_logs/TY-hab1-mwa08/work.observe/cost.json
ae403d0e79761bef58d27c1005dfd4f82b80e964b8d4354d55f5b88b22d5869c  26a222f0e5f7a97c84085538c71e1ca71dc4c2b7f179f685565def1c44a39674  records/study5_selfcheck/run_logs/TY-hab1-mwa08/work.observe/sessions.jsonl
6ed30b9db6592190763d8609358a5e2b29cc1597a57b57e3dd516fb24e58d5d3  32abb23308cb419e2a62bc6f3a3f08e1edc648269f8e98f54cb8cfe3ec74b934  records/study5_selfcheck/run_logs/TY-hab1-mwa08/work/engine.log
bd5750f8ba313ff6e9d4ef4fdcd6201f139fca72021a132598fbb0baa752ee1d  00688b69ef543e7037f0f394cf6d0c936a18a9f14b4df5832149faa1e533c4d1  records/study5_selfcheck/run_logs/TY-hab1-mwa08/work/selection.json
8785ce3c13ac5d2cad5395978d95890a98b756a964623a047930ede18ccd16c0  424d21fa98603760ad21e6c8f9c037acbf45a1266add367441ddc0e62656241a  records/study5_selfcheck/run_logs/TY-hab1-mwa09/job-41599368.log
8e4d3d84cd884a115061179c33faa8f893cda344b44d1ad1059d329163d60458  fd2df12396ed00ec6d137f376f21b741ea8b05e95c3a82dbedf1db4be600fd18  records/study5_selfcheck/run_logs/TY-hab1-mwa09/work.observe/cost.json
a6a4b663347fcf7062d63933eef959e6b2e372b3848a233b9a0049b182e2bcf3  8f2e4eefd4da9ab7037224c1187dd4f68ddec2f36f38fc429bb937eeb179a352  records/study5_selfcheck/run_logs/TY-hab1-mwa09/work.observe/sessions.jsonl
86231a1b3e9a4ad27e76a39b90959cc436a0b837fb602b88fcf32e626e79aed9  c9ad4799dbfe60bac9d131154de3a0540d975cece6de5fb8efc3818019686e12  records/study5_selfcheck/run_logs/TY-hab1-mwa09/work/engine.log
4e3493c2d929cae37dc00fc81031891860fd4420458a616aac6181476678743d  d681f9047ab16fe7ed9d506f1f08dd29086d7681b289f39db62ae46813e64afe  records/study5_selfcheck/run_logs/TY-hab1-mwa09/work/selection.json
fafc66f865da20603f2678a05d61b2c7949e19c8d7f62e508e424d0c90c625e9  f1c505b30715271a42e65ad5a5ead7284fe1a769f0e0fedcddaa08e0c81cdb7a  records/study5_selfcheck/run_logs/TY-hab1-mwa10/job-41599413.log
39d2122b2d3adf8ea281ec2440020ce219e407a0effb920b68587230cffeddbc  530b37f2ded283f8a9d8705413f6f6fab82de266403ad629eb3fba0c8df46f78  records/study5_selfcheck/run_logs/TY-hab1-mwa10/work.observe/cost.json
1166f9c2b1f0a1239ca59aab9b66ea966b20ee9f4ebcdc3ffcb9bc21488bb867  9f254c7f542a626cdb271128185900d956e914347a57fb342ae9c8a33c2836a6  records/study5_selfcheck/run_logs/TY-hab1-mwa10/work.observe/sessions.jsonl
246f1a2c5c90fb0a4feb6f9dd33834904ce1e43cc6002b766da82580162990b6  c399df0c8fd7995954ef802dc523e3c0d0d574e1d5df80796bbd5e107b8ad0de  records/study5_selfcheck/run_logs/TY-hab1-mwa10/work/engine.log
41b6254929b5f678c330cc702ad3b6b4237aff8f0b6fc0dda742c27535056838  fbd523df2d1af78431c647a69021aef29c3d344bc78cf2ef53ebec9ebb64643f  records/study5_selfcheck/run_logs/TY-hab1-mwa10/work/selection.json
8e5bd08415062fd395fccdf2e035df4558ac56e5023223036da2519e89127815  575c1d0b6fde0b2155584d484073759ecd93dac6c7148620b2eb58ac5e4ab736  records/study5_selfcheck/run_logs/TY-hab1-mwb01/job-41599074.log
d2980110b3b246dfcdcf60eece984ae49e119b49ed3be5e47d4d4a5cdf15a381  19dcf0c33cffdeb8905856cdf072e360c961a6431616f8a5d1163992e33fa18e  records/study5_selfcheck/run_logs/TY-hab1-mwb01/work.observe/cost.json
9fc04f2d7b550d16e702286d7f9f2fa557f47b70f2f6cffba5c3a66ff667d44e  1f7fc60b62942aea5af612fbe9acdb506d31d2a7e00992a15d2475a82459c3fa  records/study5_selfcheck/run_logs/TY-hab1-mwb01/work.observe/sessions.jsonl
504d4cdbf719d9128b2af241d9614852ca940a5c24cc7ff59350a0a0c7df785a  901f24b25343741f29e42e9c6e404444aeb434b77572d35974769a75fbd4d61e  records/study5_selfcheck/run_logs/TY-hab1-mwb01/work/engine.log
8ffdb9b7d51eeb371fa495cf231c2fb13ff5e86b15cee09063c4543c0ec7240d  dd54e7bd4337eb3bf0053c7c404670ee1f5dae4d3e72ee6c09050ce374fda3b7  records/study5_selfcheck/run_logs/TY-hab1-mwb02/job-41599102.log
6a7b711fa5b429dd7acec59ae397daa9ec120854300627bdfd5ed82df83f9b31  431ac660e4bfd692c0fd9f50f0e1d0de9e99fda2fd8f43ce68bcd88e15258c70  records/study5_selfcheck/run_logs/TY-hab1-mwb02/work.observe/cost.json
1a0cb5f9933e94dc643e4dce83431d8239172a922726d78ce484bb9d1d33faf9  0f61d88acd359fa25107b223b9474ebfe9690950c33ca646a5dba4db885f9f2c  records/study5_selfcheck/run_logs/TY-hab1-mwb02/work.observe/sessions.jsonl
cc08c9cd083db9181dbebd20cd500a2955781d4b0ff0db9facc38e26196465fd  7b42c0e3f0d7ad990636e2c6344997d01011ac43216a77680a0db2914a992db4  records/study5_selfcheck/run_logs/TY-hab1-mwb02/work/engine.log
989351dade2524fd804d5b92caa893ea4a4859d0ec2cef64cdf84966e138a81e  ade645934e9e6efefc68eb1df9504029be38549defc01f604ae7c5480f615c82  records/study5_selfcheck/run_logs/TY-hab1-mwb03/job-41599126.log
5cd86d196f6fd10bf89dd06fdfa7645c70ce7bdb3bfa994518d8572958e97955  48a5c9a091c3342cfb3af8220d10bbae30432c6e559e2b1dd3ccefcadad54e62  records/study5_selfcheck/run_logs/TY-hab1-mwb03/work.observe/cost.json
d47c61587f40edb43225154ab578c2f12c2fb8cad7a5ceeb7771504fad10d21c  3fb97c548cff72c0ea013eeb90ee6534176e789792a9dc5711e50fde05d4d45b  records/study5_selfcheck/run_logs/TY-hab1-mwb03/work.observe/sessions.jsonl
39ba8a359c0f7f130657d1c1fec7354ea9dc28f71da61dcef5bd0ede33e859d7  f1fe1b1ac2c548833a49a35549b38eaec627c50e92cf8d1b2ffe8861d4374469  records/study5_selfcheck/run_logs/TY-hab1-mwb03/work/engine.log
e67d63bb9621f2c2b65270c3c5a0af3351b618bd1a26fd3dac5c4f157306ad19  d5a202cb7fe1a035c8173424bd349fed3fa5f9f2c995fa21ea58c679d7333d37  records/study5_selfcheck/run_logs/TY-hab1-mwb04/job-41599161.log
803417d91187f525381736e1e6e8f12d00d69110d18f194016a3252d6f3becf9  e50615ddd8649a631fb50086fffc1493b2ab3fcde4977d66736f4153aad7aeef  records/study5_selfcheck/run_logs/TY-hab1-mwb04/work.observe/cost.json
492564f3293d6fb4981803cff189be336331f38ccd6d949cf8c2bc8c77c38b50  69872e24a1d5728e132566bf594361762d24528007eb2d1242915517eb6d448f  records/study5_selfcheck/run_logs/TY-hab1-mwb04/work.observe/sessions.jsonl
55a70a3556798f3a56b33ab7a6e07cae7b6f2a122c827406559fb55e458ca66a  2665045ac18be54ce994f0fcac387804f25bc242711cb1673cbf15a3d6cae46c  records/study5_selfcheck/run_logs/TY-hab1-mwb04/work/engine.log
96bc72fae50e2067bb3ae7d3b9a1a3dabd541134721d0d6c636e414f8f4211b1  c8dc6d7692e6bb3e3d970eac2171a804b9001f0094e8237a104587d097c3df27  records/study5_selfcheck/run_logs/TY-hab1-mwb05/job-41599202.log
32c0b83947c308fede9d199d17d9f6591c4b793daf4fec190f7f1c03dacce679  4b7151a306bdf4f09a4eeb7cfda0686a338c5ff1c4a6afb4009257f88ca232c0  records/study5_selfcheck/run_logs/TY-hab1-mwb05/work.observe/cost.json
b56157f688a364c25b3fda0367faff60515e0f87460ab3da8950c2fe5f9e3ce2  c7e1aed0b00bf37f6f56d797862da7b4ddd12e8f9be02bd60b0a20c4658bc339  records/study5_selfcheck/run_logs/TY-hab1-mwb05/work.observe/sessions.jsonl
54c1c6112a18bea669a47adece2baa7f9f1708a9ad9891557f21d5fd7eff9f67  3e199df0a02af1b5b68ec8fc5bb7576b70cac2e48a6f5cdceef039ed1e68c31f  records/study5_selfcheck/run_logs/TY-hab1-mwb05/work/engine.log
8e539494e77412c1210b911ad51f533c100f81f57ab99bc19ee0300e025ae4be  bb4591c979e75f8e0d14c3df63437469695e10c3053744aa362752abf4e73fff  records/study5_selfcheck/run_logs/TY-hab1-mwb06/job-41599233.log
478349a0b2eb3442d859955817f8d8cb780fd1b66f17a72a4462e9a34882ea66  155a8d30d88ed7f4a479d078a8a5e3c847879525bfea1960c4e351c1bed7230e  records/study5_selfcheck/run_logs/TY-hab1-mwb06/work.observe/cost.json
f2046c0716cb2e35f1beb6d8a68c0db71212981f7510f66e0a36bccb55c412d4  875b5f78f92561f3f1f2b3a08186dc318171e21ddc74eddc521137ccaaffaead  records/study5_selfcheck/run_logs/TY-hab1-mwb06/work.observe/sessions.jsonl
0666ebc271b472ed371d2ddc77d5641c2b594b97bd929a74c18aaf56ac184fc2  796a4a7ab029fa1986b7e836201d5d0c02fb0507860697f3d382a9128ecf7e25  records/study5_selfcheck/run_logs/TY-hab1-mwb06/work/engine.log
62d3d21f5a5b868b7969f2688f33dd7bbf6d58e0892930e2e1bba3aeff2bb6bb  fff4fedda20eb4d42af49acc10e1ae7f9cb16b5f2eb25ad4d65961408849870d  records/study5_selfcheck/run_logs/TY-hab1-mwb07/job-41599256.log
4cfc8f0fab8b67fa641e7a65d977f8ab4614c750be676df32a2bfc0dc8e0b075  c935a7fc58230c9e463eac1a6948482c7b0193db8c8b904f44fb92b8113a1cf2  records/study5_selfcheck/run_logs/TY-hab1-mwb07/work.observe/cost.json
33e395c1224dc1b247037f91247d1c17298078236c4c6f8dd432d324a34af15d  2ca735c12a27128baf8489912822e75affe729825d2486b9b28d00bbcfb5b659  records/study5_selfcheck/run_logs/TY-hab1-mwb07/work.observe/sessions.jsonl
0a0b81f049f54dbe49311673a3a514f4f57ec15b9b5e64e6284090ec44a2e96c  fe4060c47ff303c2454bf7e5a2f4a36f3678812cda4a77cb384da976d2bc6f35  records/study5_selfcheck/run_logs/TY-hab1-mwb07/work/engine.log
72ec47485029f4fb671f4ed99d7d99c2ea3466e8eedfd0fadb91b21e8aa6d2b7  10ff018959f7198676016d7ef05baaa22a3061965f9bd88962854d9a683f007e  records/study5_selfcheck/run_logs/TY-hab1-mwb08/job-41599285.log
9c113aa9a50c2b4a05e4b3f456aa7eb4c34dd49df5be94a0305f9ce01e364ce9  fef74c7ba84186a9bf80d571de0d2d1171eee1f18209d15c497f3e7132217625  records/study5_selfcheck/run_logs/TY-hab1-mwb08/work.observe/cost.json
ae511809b0650bb9fe4f22e26d038938a38cf48d8ed842235bfc0593aaedad55  48474564749a9073003faf9efc0bb93a8abb585ce808bae6f84063f76846e41c  records/study5_selfcheck/run_logs/TY-hab1-mwb08/work.observe/sessions.jsonl
4328bf4d4950963d78efeacab85361f1854ec99de7f58260a70548702987a08a  22daa8b3a1a3a43cd72fb1baf3806b909211bb5966bf1f432e77a8cd1088b797  records/study5_selfcheck/run_logs/TY-hab1-mwb08/work/engine.log
c25be83a1023931d569954c7767963d52112f0127bac4f43073158bbfa08cf61  30dbf4fbd00b868b95e824a1192dda0a91db76d53525ed3b20352fb7441699ef  records/study5_selfcheck/run_logs/TY-hab1-mwb09/job-41599369.log
aad33bb14a44aff51baa9fb14a416789405b4d749d52133f1fcea80ac370ed80  fbe513cec06e5e82126d95667eb7817c45824464b96d6d0e1cd5f0a5e0cdbcb7  records/study5_selfcheck/run_logs/TY-hab1-mwb09/work.observe/cost.json
2ea6eb4179951925971237093a610ad86de8ffe7bedaea51f466c870cb02d83a  6fabd987d82b21e652bf5750280efd190590d9579f7148b4a2e972365975f24c  records/study5_selfcheck/run_logs/TY-hab1-mwb09/work.observe/sessions.jsonl
31fa6baa8aa73044b373b38b93992dc4973e03cfcc7b2f483e0b86306b38528c  07181590fc93c5f5aa9d098d7379c9cf8f9fe0167bae7cc6de07030a2dffb5ee  records/study5_selfcheck/run_logs/TY-hab1-mwb09/work/engine.log
64f69472ad3970b24f4be7eca128209cff850de7ba8eef59d633acd82387ca45  8e25a1cb44635f2c4b4d69064630425b42b6103e8b2e32fb72a3e03e2941744e  records/study5_selfcheck/run_logs/TY-hab1-mwb10/job-41599414.log
f41b3b89edb30f44a3d4f99bd0b3b38e6c79c779d7753629954b41d3c8b830bd  9db383409549e255509a95133edd22ef172f981c083e63a75c49eb057c38b040  records/study5_selfcheck/run_logs/TY-hab1-mwb10/work.observe/cost.json
457ef71230f470a6b266880c6134b14e83d86f6324b7f11b16ddef0fdc009aa8  6182af827625a274210995dd4d7e162850f29be8a25bee45309e3e64184bcaa7  records/study5_selfcheck/run_logs/TY-hab1-mwb10/work.observe/sessions.jsonl
968c44d9a5cf3d5854f8a1a3a192ad83589fd173c3d76b0c519b91418f1dbdbf  9524e5774da88f1520a3c075d381f137d05aa94db475c86bde7c6076ab4f3bd6  records/study5_selfcheck/run_logs/TY-hab1-mwb10/work/engine.log
83aea3efac141c8cafefd33d6140baf945eac2fc52d3c0b2a3836f5b1b96c81a  36a5050a7de6c97f2d0bbdf9b630d6ff7af4d0f96ee569e8447f9821c3d1847e  records/study5_selfcheck/run_logs/driver.log
4d1718f03a4fe94959149cabd2ee38869fdc71e560796e2fab2eb587764f4c1e  e29d864f5ab20d6cc1284b114e9dd94c1e25b7649d213a83877c9b4bac9dd490  records/study5_selfcheck/run_logs/jobs.tsv
b1769c960e166ae42d1b10cc8cd0cea9d8a3aafa561254fb244bc2240d506849  294169b5298e4c26b2a6c2361e66807a51a08f07dc7c14d804a237805b653556  records/study5_selfcheck/run_scripts/check_pair.py
0a93d9458c83b06d80bd84fb9bcaa585d20ccfb9c239101b44c51551b62cbd94  8ffa6ce8edbf6f353016da06f00cd522f46a6d2ae5f0aeb447aa09bafae189d8  records/study5_selfcheck/run_scripts/collect.sh
e8cda05bc00c5057748089691049fd2e8d91eb4571a8eb3833d17bea6aee7e08  6470efe3d719f21536d4aa33881211f369866ce50edebfa1a514f90a2852ce4b  records/study5_selfcheck/run_scripts/drive_pairs.sh
658912130f5e0f0ecad6ec4f804a1c3c1fa58b7dcd1ad1974695d5f02bbe456e  179d1fcf0f5d752bb086ec559e2cc88440eb0ea80c96f5b2a11dcf248f5d4d72  records/study5_selfcheck/run_scripts/score_all.py
```
