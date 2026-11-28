# Study 4b masked-drug pilot, 2026-11-23 (one run per arm; jobs 41509419-21; all completed, nothing cancelled)
Protocol: PROTOCOL.md section 10. Task folder faers2 (drug names replaced by codes). Scorer self-tested; baselines PRR 0.655 (also recomputed from the masked files: identical).
| Arm | AUC masked | AUC unmasked (pilot) | AP masked | cost | minutes | notes |
|---|---|---|---|---|---|---|
| A single pass | 0.7689 | 0.9098 | 0.7183 | $0.05 | 2.2 | |
| B analyst alone | 0.7475 | 0.9218 | 0.6936 | $0.20 | 4.9 | deliverable = v1 (root file identical) |
| C panel | 0.7358 | 0.9402 | 0.7219 | $2.22 | 12.6 | 2 cycles, gate SUBSTANTIVE, v2 shipped (root file identical) |
Reading: hiding the drug names lowers every arm by 0.15 to 0.20 AUC, so most of the 0.91 to 0.94 in the unmasked pilot came from the model's memory of known drug-event pairs. On the report counts alone the agents still beat the counts-only PRR (0.655) by 0.08 to 0.11. The panel is NOT better than the single pass here (0.736 vs 0.769); with one run per arm the 0.03 to 0.03 differences are noise. Remaining leak routes (declared): outcome terms, co-reported reactions and lab-term PTs (22 of 13,810 contain a drug word) can still hint at drug class. Reported separately; never pooled with the unmasked runs.
