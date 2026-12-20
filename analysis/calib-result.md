# Result: isotonic map to the team's scale, and ordering by distance (2026-12-07)

## H-CAL (prereg-calib-2026-12-07.md, calib.py, calib-run.log): NO-GO
| sample | raw model | calibrated | T1 | D = raw - calibrated |
|---|---|---|---|---|
| seed 3 (primary) | 0.627 | 0.644 | 0.773 | -0.017 [-0.054, +0.022] |
| seed 2 (replication) | 0.596 | 0.645 | 0.721 | -0.050 [-0.085, -0.015] |
| seed 1 (exploratory) | 0.635 | 0.617 | 0.711 | +0.018 [-0.018, +0.054] |
A monotone map learned from the project's earlier tasks (about 225 per project over three samples) does not cut the
error and loses a little order (0.80 -> 0.78). The model's estimates are already on the team's scale on average; the
remaining error is not a scale offset.

## Ordering by label distance (order-by-step.log, descriptive, not pre-registered)
| answers | 1 step apart | 2 steps | 3+ steps |
|---|---|---|---|
| Sonnet seed 1 | 0.658 (T1 0.559) | 0.771 (0.619) | 0.826 (0.639) |
| DeepSeek seed 1 | 0.641 (0.559) | 0.746 (0.619) | 0.781 (0.639) |
| Sonnet seed 2 | 0.652 (0.564) | 0.743 (0.598) | 0.843 (0.613) |
- The ordering result holds for the low-cost model too (DeepSeek 0.75-0.78 on clearly different pairs).
- It grows with the true difference. Neighbouring sizes (1 step) are where the model is weakest (0.64-0.66); the team's
  own noise on near-identical tasks (0.30 log2) is of the same order as one step, so part of that is label noise.
Plain reading: the remaining absolute error comes from tasks of neighbouring size, where even the team is not
consistent, not from a wrong scale.
