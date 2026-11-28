# Addendum 2 to PREREGISTRATION_L.md (2026-11-24)

**Read this first.**
- This addendum changes no endpoint, bar, test or reading rule.
- The pre-registration file is unchanged. Its SHA-256 is still `06b6863cf7726ae1c0067099517be4b1b65316ab483e7cea7f40f4d29d452005`.
- Where this addendum and Addendum 1 disagree, this addendum replaces Addendum 1.
- It does report two places where the runs did not follow the counting rules of section 4. They are in parts (c), (d) and (e). Nothing is hidden.

How to read it: an "attempt" is one launch of one run. Each attempt has one log, at `supplemental/crossvendor/run_logs_L/<run>/engine.log`. A run "finished" when its log ends with a finish line that says `halted=False`. Every other attempt is "excluded". Run names are short here: "HAB l12" means `TY-hab1-l12@luna_j`.

## (a) The final slots

| Benchmark | Runs that count | Finished | Role |
|---|---|---|---|
| RWE-1 | l02 to l11 | 10 | confirmatory |
| HAB | l12 and l34 to l42 | 10 | confirmatory |
| EHRSQL | l15 to l24 | 10 | confirmatory |
| FAERS, names visible | l01 | 1 | exploratory only; 1 of the 4 pre-registered runs |
| FAERS, names masked | none | 0 | not run |

FAERS visible l02 halted and is not counted. FAERS visible l03 and l04 have no log folder.
All 31 finished runs have a finish line with `cycles=2` and `halted=False`.

## (b) Every excluded attempt, with the reason in its log

The reasons come from each log. They were sorted by the same small program that draws Figure 3 (`classify` in `supplemental/manuscript_source/make_figures.py`), so the counts here are the counts in Figure 3.

| Benchmark | Launched (has a log) | Finished | Excluded |
|---|---|---|---|
| RWE-1 | 11 | 10 | 1 |
| HAB | 42 | 10 | 32 |
| EHRSQL | 16 | 10 | 6 |
| FAERS, names visible | 2 | 1 | 1 |
| All | 71 | 31 | 40 |

**25 of the 40 excluded attempts are "unclassified".** For these the log does not give a cause that can be named. Either the log just stops, with no finish line, or it says a judge session ended with an error and the error text does not say why.

### RWE-1 (1 excluded)
| Reason in the log | Count | Runs |
|---|---|---|
| Halted: the worker failed, sign-in was refused (status 401) | 1 | l01 |

### HAB (32 excluded)
| Reason in the log | Count | Runs |
|---|---|---|
| Log stops at the judge step, no finish line (unclassified) | 12 | l02, l05, l07, l08, l10, l13, l15, l16, l18, l19, l20, l21 |
| Halted: a judge session ended with an error, no clear cause (unclassified) | 5 | l03, l04, l06, l09, l11 |
| Log stops at the worker step, no finish line (unclassified) | 3 | l31, l32, l33 |
| Halted: cycle 1 was rejected after the worker, because a sealed file record was missing (`sealed_hash missing: manifest.json`) | 6 | l22, l23, l24, l25, l26, l27 |
| Halted: a judge wrote no readable answer file | 5 | l14, l17, l28, l29, l30 |
| Halted: a judge session ended with an error, access refused (HTTP 403) | 1 | l01 |

### EHRSQL (6 excluded)
| Reason in the log | Count | Runs |
|---|---|---|
| Log stops at the worker step, no finish line (unclassified) | 3 | l03, l06, l07 |
| Halted: a judge session ended with an error, no clear cause (unclassified) | 2 | l01, l02 |
| Halted: a judge wrote no readable answer file | 1 | l05 |

### FAERS, names visible (1 excluded)
| Reason in the log | Count | Runs |
|---|---|---|
| Halted: a judge session ended with an error, sign-in refused (HTTP 401) | 1 | l02 |

### The same 40, added up by reason
| Reason | Count |
|---|---|
| Log stops at the judge step (unclassified) | 12 |
| A judge session ended with an error, no clear cause (unclassified) | 7 |
| Log stops at the worker step (unclassified) | 6 |
| Sealed file record missing after the worker | 6 |
| A judge wrote no readable answer file | 6 |
| Worker sign-in refused (401) | 1 |
| Judge sign-in refused (401) | 1 |
| Judge access refused (403) | 1 |
| Total | 40 (25 unclassified) |

### Run folders that are missing
- EHRSQL l04 and l08 to l14 have no log folder (8 run names). The 16 EHRSQL attempts counted above are l01 to l03, l05 to l07 and l15 to l24.
- FAERS visible l03 and l04 have no log folder. FAERS masked has no log folder at all.
- RWE-1 l01 to l11 and HAB l01 to l42 all have a log folder.
- "Launched" in this addendum means "has a log folder". A run name with no folder is not counted anywhere.

## (c) Operator notes

**These notes come from the operator who ran the study. They are not written in the logs, except where a sentence says so.** Read them as the operator's account, not as measured facts.

1. The judge turn had a fixed wait of 120 seconds in the agent library. The operator made this wait adjustable. The original files are kept as `chat.py.orig` and `run_inside2.sh.before_turn_timeout`.
2. The first OpenAI access route reached its limit early on 2026-11-24. This affected HAB l11 and the HAB attempts before it. From HAB l12 on, the judges used an OpenAI API key instead. The RWE-1 runs l02 to l11 used the earlier access route. So the 10 RWE-1 runs and the other 21 finished runs did not use the same access route for the judges.
3. The Claude access credential for the roles that are not judges was used up once, during HAB l22 to l27. It was replaced.
4. Running several attempts at the same time overloaded the judge step. HAB l14, l17 and l28 to l30 halted. The operator cancelled l31 to l33. From l34 on, attempts ran strictly one at a time.
5. None of this changed the models, the prompts or the role map. The judges were gpt-6-luna. All other roles were Claude Sonnet 5.5. The SHA-256 of the role map starts with `7fc820db` and is recorded in the pre-registration.

What the logs do show about these notes:
- The log of HAB l01 names a judge endpoint at `chatgpt.com`. The log of FAERS l02 names a judge endpoint at `api.openai.com`. This fits note 2: the access route changed.
- The log of HAB l04 contains the words "Turn did not complete within 120s" (inside a longer, encoded error text). This fits note 1 for that one attempt.
- The logs of HAB l22 to l27 name a missing sealed file record. They do not name a credential.
- No log contains the word "cancelled" or the word "overload".

**A departure from section 4, stated plainly.** Section 4 said that if the first access route ran out, the remaining runs would not be launched and nothing would be put in its place. The operator did put a second access route in its place (note 2). The judge model, its settings and the role map stayed the same. This was already said in Addendum 1 and is repeated here so that it is not missed.

## (d) The re-run rule

The pre-registration allowed at most 2 re-runs per slot, and only for an infrastructure failure before the worker had made any draft.

That limit was not kept.
- HAB: 32 excluded attempts for 10 slots. This is far more than the rule allowed.
- EHRSQL: 6 excluded attempts for 10 slots.
- RWE-1: 1 excluded attempt, as the pre-registration already said (l01).

Why, in the operator's account (part c): the access problems and the overload from running several attempts at once.

Two more honest points:
- Many excluded attempts stopped at the judge step. By then the worker had already made a first draft. Section 4 said such a failure "counts as a run as delivered". This addendum does not count them. It counts only finished runs. This is a departure from section 4.
- The 10 finished HAB runs (l12 and l34 to l42) are all clean runs. Each log ends with `cycles=2` and `halted=False`. None of them is a rescued or partly finished attempt.

The results are therefore "finished runs only". A reader should know that the finished runs were not the first attempts of their slots.

## (e) The two late halts

Two excluded attempts got further than the others: HAB l01 and FAERS visible l02.
- In both, cycle 1 ran in full. The judges, the assessor and the resolver all finished cycle 1.
- Both halted in cycle 2, at the judge step, when a judge session was refused (HAB l01: HTTP 403; FAERS l02: HTTP 401).
- In both, the log says the cycle 1 version was delivered, and a `selection.json` file exists.

The pre-registration rule "a failure after a draft exists counts as delivered" could apply to these two. They are excluded here, following the finished-only rule used for every other attempt.

Scores: no benchmark score file exists for either attempt. None was computed. (Each `selection.json` holds the engine's own cycle 1 self-score, 33.8 for HAB l01 and 72 for FAERS l02. That is not a benchmark score and is not used.)

## (f) What Addendum 1 said that the logs do not support

- Addendum 1 said the first access route hit a usage limit and that "pilot l11 died on it". No log contains a usage-limit message. RWE-1 l11 is a finished run, so the attempt meant is probably HAB l11. Its log only says a judge session ended with an error. The usage limit is kept only as an operator note (part c, note 2).
- Addendum 1 gave the 120-second wait as a cause for HAB l01 to l10 and EHRSQL l01 to l04. Only one log, HAB l04, contains those words. For the others it is kept only as an operator note (part c, note 1).
- Addendum 1 said these failures happened "before any judged cycle completed". This is not true for HAB l01. Its cycle 1 was judged in full (part e).
- Addendum 1 said some attempts were cancelled by the operator. The logs cannot show that. A cancelled attempt and a crashed attempt look the same: the log just stops.
- Addendum 1 said EHRSQL l01 halted and l02 to l04 were cancelled. The logs show l01 and l02 both halted with a finish line, l03 stops at the worker step, and l04 has no log folder.
- Addendum 1 fixed these slots: HAB l12 to l21, EHRSQL l05 to l14, FAERS visible l01 to l04 and FAERS masked l01 to l04. Part (a) of this addendum replaces that list.

## (g) What is still unknown

- Why the 25 unclassified attempts stopped. The logs do not say.
- Which of the attempts whose log just stops were cancelled by the operator and which crashed.
- Whether EHRSQL l04 and l08 to l14, and FAERS visible l03 and l04, were ever launched. There is no log folder for them.
- Why the sealed file record was missing in HAB l22 to l27. The operator links it to the used-up credential. The logs do not confirm this.
- Whether the change of access route, or running one attempt at a time, changed how the judges behaved. This was not tested. RWE-1 used the first route. HAB, EHRSQL and FAERS finished runs used the second.
- Whether the finished runs differ from the runs that would have finished if nothing had failed. Excluding 40 attempts could favour runs that were easier to finish. This cannot be checked from the logs.
- The dates and exact times of each attempt. The log lines carry a clock time but no date.
- The benchmark scores of HAB l01 and FAERS l02. None was computed.
- Whether every RWE-1 run had all judge sessions return, as Addendum 1 said. This was not re-checked for this addendum.
