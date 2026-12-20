# Anchor placement: result (2026-12-07)

Prereg: prereg-anchor-2026-12-07.md. Script: anchor_run.py. Answers: lore-generator/runs/anchor-20261207.jsonl (900/900, 0 parse failures).

| sample | error c1 | error anchor | T1 | D = c1 - anchor [95% CI] | order 2+ steps c1 / anchor | any difference c1 / anchor |
|---|---|---|---|---|---|---|
| seed 3 (primary) | 0.627 | 0.589 | 0.773 | +0.038 [-0.007, +0.082] | 0.799 / 0.818 | 0.737 / 0.754 |
| seed 2 (replication) | 0.596 | 0.623 | 0.721 | -0.027 [-0.073, +0.018] | 0.794 / 0.812 | 0.716 / 0.733 |

k = 0 on 47 / 33 tasks, k = 8 on 13 / 7.

**H-A: NO-GO.** Seed 3 interval crosses zero and seed 2 goes the other way. Asking for the place instead of a number does
not lower the absolute error. Ordering improves by about 0.02 on both samples (reported, no decision rule): placement
among sorted examples is a slightly better ranker, consistent with the ordering result in rank-conformal-result.md.
