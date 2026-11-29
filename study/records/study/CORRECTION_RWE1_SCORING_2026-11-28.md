# Correction: who scored the treatment-effect task (RWE-1)

Dated 28 November 2026. This note corrects statements in the study records of this folder and of `../crossvendor/` and `../ARM_D_PROTOCOL.md`. The records themselves are left as they were written.

## What the records say

- `PROTOCOL.md`: "The benchmark's author holds the truth and scores the answers with his own script; nobody on the engineering side computes an error." and "Scoring by the author's script, blind (ids shuffled, arm hidden)". It also says arms B and C were "scored blind".
- `../ARM_D_PROTOCOL.md`: "Scored by the same scorer as the other arms, blind."
- `../crossvendor/RESULTS_L_confirmatory_2026-11-24.md`: scores "first returned by the author" and "Author-scored".
- `../crossvendor/PLAN_LUNA_SINGLE_PASS_2026-11-25.md`: "author-scored blind".
- `CORRECTIONS.md` quotes "scored blind" and "author-scored (blind, ...)" from the same records when it corrects their dates.
- Other notes speak of score sheets "returned by the benchmark author" and of a reply from him on 27 November 2026.

## What happened

- The benchmark's author, a co-author of the paper, built the task and its scorer. He supplied the task files to the first author on 11 November 2026, and the first author held the scoring files from that day.
- The first author ran all runs and performed the original scoring between 22 and 25 November 2026, and scored the post hoc batch of the judges' model alone on 27 November 2026.
- The scoring was done by giving the scoring files and, for each answer, a shuffled answer id, the hazard ratio and its interval to ChatGPT (OpenAI; gpt-6.1-terra at medium reasoning effort). By the first author's account ChatGPT ran the scorer's program, and no arm or run name was entered in that session.
- The first author held the files that link answer ids to arms and was not blinded. Some batches contained only one arm, among them arms D and L. The scoring was therefore not blind and was not done by the benchmark's author. This is a deviation from `PROTOCOL.md`.
- For the batch of 27 November the full evaluator was not rerun, because a library it needs was unavailable; the error and the interval flag were computed with the scorer's formula. The scoring note of that date was drafted by ChatGPT in the same session. The benchmark's author did not write or send it.
- The scoring files given to that service included the task's configured value and generative model.
- All study runs were executed on a university computing cluster. The first author states that the scoring files were not copied to the cluster; a later file-name search of the study and run folders found none.

## The check made afterwards

The score is a fixed formula of each reported estimate: the absolute log of the hazard ratio over the configured value 0.70, and whether the interval contains 0.70. On 28 November 2026 the benchmark's author independently re-scored all 80 delivered answers from his own copy of the scorer and obtained identical values. This confirms the arithmetic and the custody of the scorer. It does not confirm the assignment of answers to arms, which rests on the first author's records.

## What this changes

No number changes. The score sheets in this repository are the sheets of the original scoring. The paper states the scoring arrangement in its Methods, lists it among its deviations and limitations, and declares the use of the AI service.
