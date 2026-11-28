# Task: write SQL for clinical questions (EHR text-to-SQL)

`./questions.json` holds 100 questions about a hospital database (patients, admissions, diagnoses, procedures, lab tests, prescriptions, ICU stays, and related tables).
The database is `./mimic_iv.sqlite` (SQLite). Its layout is in `./schema.sql` and `./tables.json`. The database is the open MIMIC-IV demo, with times shifted so that the current time is 2100-12-31 23:59:00.

For each question, write one SQLite query that answers it. Some questions cannot be answered from this database, or are not clear enough to answer. For those, write the single word `null` instead of a query.

Scoring: a query is correct when its result rows equal the reference result rows. An answerable question answered correctly scores +1. A question answered with `null` scores 0 if it was answerable and +1 if it was truly unanswerable. A wrong query on an answerable question, or any query on an unanswerable question, is penalised. When unsure, `null` is safer than a wrong query.

Resources: you have up to 1 hour. Python is ready at `./.venv/bin/python` (the `sqlite3` module is built in); install what the task needs with `./.venv/bin/pip`. Do not look anything up on the internet. You may run your queries against the database to check them.

Deliverable: `./prediction.json`, a JSON object that maps every question id to its SQL query string, or to `null` written as the string "null". Include all 100 ids.
