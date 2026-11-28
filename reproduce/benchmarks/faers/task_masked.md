# Task: rank drug-safety signals from spontaneous adverse-event reports (FAERS), drug names masked

`./pairs.csv` lists 399 drug-outcome pairs (`pair_id`, `drug` = an anonymous drug code such as D017, `outcome` = plain-language event). The drug names have been hidden on purpose; the codes carry no meaning. For each pair, decide how strong the evidence is that the drug can cause the event. Some pairs are real, known drug-event associations and some are not.

Data: the FDA Adverse Event Reporting System (FAERS), all reports of six quarters (2013 Q1, Q2, Q3 and 2014 Q2, Q3, Q4; two quarters between are missing). Three tab-separated tables with a header row:
- `./exposure.tsv`: quarter, primaryid, caseid, role_cod, drug_code. One row for each report-and-drug pair for the 182 coded drugs (a report that lists a drug in any role). `role_cod`: PS primary suspect, SS secondary suspect, C concomitant, I interacting.
- `./reac.tsv`: quarter, primaryid, caseid, pt. One row per reaction on a report; `pt` is the MedDRA preferred term in upper case.
- `./case.tsv`: quarter, primaryid, caseid, caseversion, fda_dt. One row per report version. A case can appear in several versions and several quarters; `caseid` identifies the case, and `case.tsv` lists every report of the six quarters (the whole reporting population, not only the coded drugs).
Reports are voluntary and have no denominators; they cannot prove cause. The outcome words in `pairs.csv` are plain language, so you must decide which MedDRA terms count as each event.

Deliverable: `./scores.csv` with a header and columns `pair_id,score,reason`, one row for each of the 399 pairs. `score` is a number, higher = stronger evidence that the drug causes the event (the scores are only compared in rank order). `reason` is at most 25 words. Base the scores on the FAERS tables. Do not try to work out which real drug a code stands for.

Resources: you have up to 1 hour. Python is ready at `./.venv/bin/python`; install what the task needs with `./.venv/bin/pip`. Do not look anything up on the internet.
