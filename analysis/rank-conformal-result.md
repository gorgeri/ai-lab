# Result: ordering within a project, and conformal ranges (2026-12-07)

Rules: prereg-rank-conformal-2026-12-07.md. Script: analysis/rank_conformal.py. Log: rank-conformal-run.log. $0.

## H-R: the model orders tasks within a project -> GO (replicated)
Pairs of tasks from the same project whose labels are at least 2 scale steps apart; share put in the right order.

| sample | pairs | model | T1 | T_sim (most similar past task) | model - T_sim |
|---|---|---|---|---|---|
| seed 2 (primary) | 5332 | 0.794 [0.747, 0.836] | 0.605 | 0.595 | +0.199 [+0.127, +0.266] |
| seed 3 (replication) | 5694 | 0.799 [0.746, 0.846] | 0.584 | 0.593 | +0.206 [+0.132, +0.280] |

Post-hoc checks (rank-length-check.log, not pre-registered):
- Text length as the order gives 0.546 / 0.524. On the pairs where the model's order and the length order disagree,
  the model is still right 0.788 / 0.791 of the time, so it is not ordering by length.
- Within-project Spearman (model estimate vs label): 0.50 / 0.54 (range 0.37-0.72 over projects); T1 0.19 / 0.12.
  Khan et al. 2025 (arXiv:2507.14642) report mean 0.34 for a model trained on pairwise judgments.

Plain reading: when two tickets of the same team really differ (by two scale steps or more), one LLM call puts them in
the right order four times out of five. No-model rules, including the label of the most similar past ticket, are near
chance (about 0.6).

Correction, same night (oracle-shetty-check.log, calib-result.md): the weakness is NOT the scale. Even an
oracle monotone map fitted on the test labels lowers the error only 0.60-0.63 -> 0.53-0.57; order and absolute error
are the same information. Shetty-comparable pair accuracy (any label difference) 0.72-0.74; per-project Spearman 0.54,
Pearson 0.50-0.53. Memorisation check (memo-check.log): 0 of 50 issue titles recalled from keys.

## H-C: conformal ranges -> NO-GO
- Plain split-conformal 80% range, calibrated on seed 2: estimate x/÷ 2.00. Coverage on fresh seed 3: 0.833 (inside
  the promised 0.76-0.84).
- Adaptive width (spread of the 8 example labels) is wider, not narrower (mean 1.165 vs 1.000 log2), coverage 0.764.
  The adaptive part fails, so the hypothesis is NO-GO.
- The model's own stated range covers 0.829 of tasks, about the same as the conformal range.
- Per project the plain coverage varies from 0.72 (MULE, TIMOB) to 0.92 (EVG).
Plain reading: "80% of tickets land within x2 of the model's estimate" holds on fresh tasks, and the model's own range
is already about that well calibrated.
