# Deviations

1. 2026-11-23: version 2 of the protocol took the single-pass arm (A) from runs made outside this study. The study no longer uses anything from outside this study, so A is run fresh after B and C were scored. See PROTOCOL.md version 3, section 9. The pre-registered rule did not change.
2. 2026-11-22: a first attempt at arm C's engine test failed at the first agent call ("Not logged in") because the job's agent runner was set to a subscription login; no model call was made and nothing was spent; fixed by giving the job an API-key provider.
3. 2026-11-24: arms M (Haiku worker, Sonnet reviewers) and H (all Haiku) were added after the Sonnet arms were scored, and after a one-run all-Haiku pilot (h01) came back wrong. Claim 3 was pre-registered after that pilot. See PROTOCOL.md version 4, sections 3, 7 and 9.
4. 2026-11-24: two Haiku runs halted at cycle 1 for a missing `contract.json` (m04, h05). They are kept, with their first version as the answer (PROTOCOL.md section 8).
5. 2026-11-24: waves of ten and nine jobs ran side by side on the same API key; no sign-in, rate-limit or overload error was found in any run's output.
