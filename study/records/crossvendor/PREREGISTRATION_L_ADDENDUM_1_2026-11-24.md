# Addendum 1 to PREREGISTRATION_L.md (2026-11-24)
Pre-registration SHA-256 unchanged: 06b6863cf7726ae1c0067099517be4b1b65316ab483e7cea7f40f4d29d452005. This addendum changes no endpoint, bar, test or reading rule.

## What happened
After the freeze, 10 RWE-1 runs finished (pilot l02 + l03-l11; every run had all 6 Luna judge sessions return).
HAB l01-l10 and EHRSQL l01-l04 were launched next. They halted (or were cancelled by me while running) at the judge step:
- Cause 1: omnigent's fixed 120-second wait per turn (`_PER_TURN_TIMEOUT_S = 120.0` in chat.py). Fixed on the cluster by making it an environment value (`OMNIGENT_PER_TURN_TIMEOUT_S`, default 120; set to 3600 in run_inside2.sh). Originals kept (`chat.py.orig`, `run_inside2.sh.before_turn_timeout`).
- Cause 2: the ChatGPT plan usage limit was reached ("You've hit your usage limit"); pilot l11 died on it.
These are infrastructure failures before any judged cycle completed. Per section 4 of the pre-registration they are re-run as new attempts of the same slot, are listed here, and are not counted: HAB l01-l10 (the 5 halted + 5 cancelled), HAB l11, EHRSQL l01-l04 (l01 halted, l02-l04 cancelled).

## Change of sign-in for the Luna judges
From attempt HAB l12 onward the Luna judges run on an OpenAI API key (model gpt-6-luna unchanged, harness codex, same role map, same SHA-256 of roles_luna_j.json) instead of the ChatGPT plan, because the plan allowance was used up. RWE-1 runs used the plan. Consequence: Luna cost can now be reported in tokens and in API dollars for HAB, EHRSQL and FAERS; RWE-1 stays tokens only. The paper states the sign-in difference.

## New attempt names (slot mapping, fixed now)
- HAB: pilot l12 = run 1; l13-l21 = runs 2-10.
- EHRSQL (ehrsql2): l05-l14 = runs 1-10.
- FAERS visible (faers1): l01-l04. FAERS masked (faers2): l01-l04.
- Pilot HAB l12: 2 cycles, 30 judge sessions returned, gate CONSISTENT_ONLY, deliverable present, no halt; counts as HAB run 1.
Rule unchanged: any later failure after a draft exists counts as delivered; max 2 infrastructure re-runs per slot.
