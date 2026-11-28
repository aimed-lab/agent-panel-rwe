# Study 3 setup audit (2026-11-23)
Checks run after the panel arm scored worse than expected. Labels were not read.
1. Scorer round trip: reference labels for the 100 sample ids fed back as predictions score 100 on accuracy0/5/10/N. All-null scores 19 (19 unanswerable). Wiring, filtering and id match are correct.
2. Database: the same sqlite (sha256 a26a6026...) is on the authors' local computer, in ehrsql1 and in ehrsql2; the scorer uses the repo's shipped copy.
3. Prediction parsing, all 20 prediction files (2,000 answers): 0 missing ids, 0 extra ids, 0 JSON nulls, 0 upper-case NULL, 0 empty, 0 markdown fences, 0 non-string; 1,400 queries and 600 "null". No query uses now/current_*; 881 of 1,400 hard-code a 2100 date literal (the time convention was understood).
4. Row order and float formatting cannot matter: the official scorer sorts result rows and rounds numbers to 3 places.
5. Run health: no rate-limit or sign-in errors in any run; arm B halts by design (first draft only).
6. Setup error found and fixed: first panel runs lacked cyclecheck.py (gate UNAUDITABLE); rerun in ehrsql2 (see PROTOCOL.md section 11).
7. Not verifiable: the SQLite version the agents used (their per-run environments were deleted with the job); the local scorer uses sqlite 3.51.0.
8. Task wording: task.md says "When unsure, null is safer than a wrong query". This probably inflates arm A's abstentions (about 57 of 100 null). Disclosed; the wording was identical for all arms and pre-registered, so it is not changed. A neutral-wording ablation would be a separate, declared study.
an internal reviewer's view (read-only audit): study usable as transparent preliminary evidence, not clean confirmatory evidence; emphasise instability and hypothesis generation, not panel superiority.
