# Corrections to dates written in the study notes

Written 2026-11-28.

Some protocol and note files of this study carry dates that are one or two days later than the day the runs were made. The original files are left exactly as they were. This file lists each such date, what the records show, and how strong each record is. It is not a complete list of open questions about the study records. It also says what the records do not show.

## The kinds of evidence, strongest first

1. **Scheduler record.** `scheduler_record_six_jobs_2026-11-28.txt` in this folder holds the cluster scheduler's accounting line for six jobs: job number, name, submit, start, end and state. One of the authors pasted it on 2026-11-28. It carries a date and a time. It covers those six jobs and no other job. It is the authors' copy of the scheduler's output; a reader of this folder cannot query the scheduler.
2. **Engine log clock.** Each `engine.log` stamps its lines with a time of day and no date, and names its job by number (in the released copies as `[job folder <number>]`). A log ties a run to a job number and to a time of day. It gets a date only through a job that is in the scheduler record.
2. **File times.** The creation and last-save times of files on the authors' computer. They can change when a file is copied or saved again, they are not carried by the repository, and a reader cannot check them. This is the weakest kind.

One **inference** is used and is marked wherever it is used. In the six recorded jobs no higher job number has an earlier submit time. A job whose number lies between two recorded jobs is therefore taken to have been submitted between them. This is an inference from the numbering. It is not a scheduler line for that job.

## What the scheduler record shows

| Job | Name | Runs whose log names this job | Start to end (scheduler record) | First to last line (engine log clock) |
|---|---|---|---|---|
| 41501513 | rweB1 | RWE-1 arm B, b01 to b05 | 2026-11-22 19:02:48 to 19:09:19 | 19:03:30 to 19:08:23 |
| 41501514 | rweB2 | RWE-1 arm B, b06 to b10 | 2026-11-22 19:02:48 to 19:11:38 | 19:03:26 to 19:09:57 |
| 41502281 | rweA01 | RWE-1 arm A, a01 | 2026-11-22 20:35:29 to 20:38:07 | 20:36:24 to 20:37:44 |
| 41502579 | h01 | RWE-1 arm H, the pilot run h01 | 2026-11-22 21:19:27 to 21:46:44 | 21:20:14 to 21:46:10 |
| 41503604 | rweH10 | RWE-1 arm H, h10 | 2026-11-22 22:23:56 to 22:49:37 | 22:24:39 to 22:49:12 |
| 41505444 | sqlC2-01 | EHRSQL, corrected panel run c01 (`../study3_EHRSQL/run_logs/TY-ehrsql2-c01`) | 2026-11-23 02:18:37 to 02:29:25 | 02:19:12 to 02:29:18 |

For each of the six jobs the log clock lies inside the scheduler's start-to-end window.

By inference from the job numbers: the 50 RWE-1 runs in `run_logs/` (arms A, B, C, M and H) name 35 jobs, numbered from 41501513 to 41503604. The scheduler record dates the first and the last of these numbers to 2026-11-22 (submitted 19:02:47 and 22:23:53). The log clocks of the 50 runs go from 19:03:26 to 22:49:12 and none passes midnight. So all 50 RWE-1 runs were made in the evening of 2026-11-22: 13 runs in 5 jobs by the scheduler record itself, and 37 runs in 30 jobs by inference.

## Wrong dates

Line numbers are those of the file as it stands in this folder. "Scheduler" means the scheduler record, "log clock" the engine log clock, "file times" the file times; see the list above.

| No. | File | Line | What it says | What the records show | Job |
|---|---|---|---|---|---|
| 1 | `PROTOCOL.md` | 3 | "Version 4, 2026-11-24" | Version 4 adds arms M and H. The arm-H pilot ran on 2026-11-22 from 21:19 to 21:46 and run h10 on 2026-11-22 from 22:23 to 22:49 (scheduler). The file was last saved on 2026-11-22 at 23:16 (file times). The date 2026-11-24 is wrong; the runs were on 2026-11-22. | 41502579, 41503604 |
| 2 | `PROTOCOL.md` | 3 | "Version 3 (2026-11-23)" | Version 3 calls for a fresh arm A. Run a01 of arm A ran on 2026-11-22 from 20:35 to 20:38 (scheduler). The other nine arm-A runs have log clocks from 20:39 to 20:41 and job numbers 41502283 and 41502284 (inference: 2026-11-22). The records do not date the writing of version 3. They show that the runs it calls for were made one day before the date written. | 41502281 |
| 3 | `PROTOCOL.md` | 4 | Arms M and H "were added on 2026-11-24" | As no. 1: these arms ran on 2026-11-22 (scheduler for h01 and h10; inference for the other 18 runs, job numbers 41503462 to 41503603). | 41502579, 41503604 |
| 4 | `PROTOCOL.md` | 4 | Arms B and C "scored blind on 2026-11-23" | The scheduler record has no line for scoring. The same sentence says arm A was run after that scoring, and arm A's first job was submitted on 2026-11-22 at 20:35:29 (scheduler). Both cannot hold. The first returned score sheet in the authors' folder was saved on 2026-11-22 at 20:27 (file times). The run date in the same sentence, 2026-11-22, is right (scheduler for arm B; inference and log clock 19:16 to 19:47 for arm C). | 41501513, 41501514, 41502281 |
| 5 | `DEVIATIONS.md` | 3 | "1. 2026-11-23" (arm A run fresh) | Arm A ran on 2026-11-22 (as no. 2). | 41502281 |
| 6 | `DEVIATIONS.md` | 5 | "3. 2026-11-24" (arms M and H added) | These arms ran on 2026-11-22 (as no. 3). | 41502579, 41503604 |
| 7 | `DEVIATIONS.md` | 6 | "4. 2026-11-24" (runs m04 and h05 halted) | The logs of m04 and h05 have clocks from 21:54 to 22:03 and job numbers 41503465 and 41503470, which lie between two jobs that the scheduler dates to 2026-11-22 (inference: 2026-11-22). | between 41502579 and 41503604 |
| 8 | `DEVIATIONS.md` | 7 | "5. 2026-11-24" (waves of ten and nine jobs) | The wave of ten is jobs 41503462 to 41503471, log clocks starting 21:54 to 21:55 (inference: 2026-11-22). The wave of nine is jobs 41503596 to 41503604, log clocks starting 22:24; its last job is in the scheduler record: 2026-11-22. | 41503604 |
| 9 | `results/COMPARE.md` | 1 | "author-scored (blind, 2026-11-24)" | The scheduler record has no line for scoring. The score sheet with the 30 answers was saved on 2026-11-22 at 20:52 and this file was last saved on 2026-11-22 at 23:15 (file times). A date later than the file's own last save cannot be right. | none |
| 10 | `results/COMPARE.md` | 13 | "first batch 2026-11-23" | As no. 4: first returned score sheet saved on 2026-11-22 at 20:27 (file times). | none |
| 11 | `results/COMPARE.md` | 28 | Cheaper models "added 2026-11-24" | As no. 3: these arms ran on 2026-11-22. | 41502579, 41503604 |
| 12 | `results/SCORE_REQUEST.md` | 6 | Arms B and C scored once before, "2026-11-23" | As no. 4 (file times). | none |
| 13 | `../study2_HAB/PROTOCOL.md` | 3 | "Version 1, 2026-11-24, written before the first run" | No HAB job is in the scheduler record, and the HAB records hold no log with a clock. File times only: the file was created on 2026-11-22 at 23:34 and last saved on 2026-11-23 at 01:55; the first scorer output was saved on 2026-11-23 at 00:34 and the ten-per-arm outputs on 2026-11-23 at 11:37 to 11:38. The header date is later than the file's own last save and than its results, so it cannot be right. The addendum at line 47 of the same file, dated 2026-11-23, fits the file times. | none |
| 14 | `reproduce/MODELS_AND_SETTINGS.md` (repository) | 69 | "scored 2026-11-23" | As no. 4. | as no. 4 |
| 15 | `reproduce/MODELS_AND_SETTINGS.md` (repository) | 70 | "protocol version 3, 2026-11-23" | As no. 2. | 41502281 |
| 16 | `reproduce/MODELS_AND_SETTINGS.md` (repository) | 71 | Arms M and H "added 2026-11-24" | As no. 3. | 41502579, 41503604 |
| 17 | `reproduce/MODELS_AND_SETTINGS.md` (repository) | 72 | HAB protocol header "2026-11-24", repeated as written | As no. 13. | none |

`results/COMPARE.md` and `results/SCORE_REQUEST.md` are files of the authors' study folder and are not among the released copies.

Not a date, but no longer true since this file was added: `reproduce/MODELS_AND_SETTINGS.md` line 80 says that only arm L and the later experiment have scheduler records that date each job. The six jobs listed above now have one as well.

## Dates that the records agree with

- `PROTOCOL.md` line 3, version 2 dated 2026-11-22, and line 4, arms B and C run on 2026-11-22: the two arm-B jobs were submitted on 2026-11-22 at 19:02:47 (scheduler, jobs 41501513 and 41501514).
- `../study3_EHRSQL/PROTOCOL.md`, addendum on the rerun of arm C, dated 2026-11-23: the first job of that rerun ran on 2026-11-23 from 02:18 to 02:29 (scheduler, job 41505444).

## What the records do not prove

1. **When the first scores were received.** Scoring was done by a person and is not a scheduler job. The records show that arm A ran after arms B and C had run: the arm-B jobs ended at 19:09:19 and 19:11:38 (scheduler), the arm-C logs end by 19:47:59 (log clock; date by inference), and arm A's first job was submitted at 20:35:29 (scheduler), all on 2026-11-22. That arms B and C had also been scored by then rests on the authors' notes (`PROTOCOL.md` section 9, `DEVIATIONS.md` item 1). The only record is a file time: the first returned score sheet was saved at 20:27, eight minutes before arm A's first job was submitted.
2. **That any version of `PROTOCOL.md` was written before its runs.** The file holds only the last version, saved after all RWE-1 results. Its creation time is 2026-11-22 at 19:02:34, thirteen seconds before the first job was submitted (19:02:47, scheduler). That is a file time, and it does not show what the file said at that moment.
3. **That the HAB protocol was written before the first HAB run.** File times only (no. 13 above): created about one hour before the first scorer output, last saved after it.
4. **Any job other than the six.** There is no scheduler line here for the other 30 RWE-1 jobs, for any HAB, FAERS or arm-D job, or for the other EHRSQL jobs. Arm L has its own scheduler listing in `../crossvendor/`.
5. **The time zone.** The scheduler record prints the cluster's local time with no zone. The log clocks agree with it. The file times of the run files on the authors' computer agree with the log clocks to the second.
6. **That the pasted lines are the scheduler's output.** The record is a copy made by an author and is not signed by the scheduler.
