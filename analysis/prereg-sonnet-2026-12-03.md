# Pre-registration: the TAWOS run on Claude Sonnet 5.5 (2026-12-03)

Written before the main run. The 200 calibration answers (`analysis/sub-calib.jsonl`) were used only to check parsing and limits. No errors were computed from them.

**Question.** Do the DeepSeek results hold on a strong model? (1) Do lore agents fail to beat 5 plain repeats? (2) Are the errors of the repeats still highly correlated?

**Design.** Identical to `lore-generator/runs/eval-20261202-180921.jsonl`:
- the same 450 tasks (6 projects x 75, seed 1);
- the same prompts and the same 30 lores and placebos;
- variants B, П, Л with 5 answers each, 6750 calls in all.

Two things differ:
- Model `claude-sonnet-5-5`, called through Claude Code (`claude -p`, subscription). Temperature cannot be set; the CLI default is used.
- Variant B gets a neutral one-line system prompt ("Ты опытный разработчик и оцениваешь задачи."), because the CLI requires one. In the DeepSeek run B had no system prompt.

**Metric.** |log2(estimate / real)|. A missing number counts as 2.0. Scored with `lore/evalrun.score` and `lore/stats.compare` (10000 bootstrap resamples, seed 1).

**Primary.**
1. Л vs B. The lore helps only if the lower bound of the 95% interval of the gain is above 0.
2. Mean pairwise Pearson correlation of the B repeats' errors (estimate minus real, in log2) across tasks, and n_eff = 5 / (1 + 4ρ). Prediction: ρ ≥ 0.7, which means the "correlated errors" finding holds on Sonnet. Below 0.5, it does not hold.

**Secondary.** Л vs П, B vs A, and Sonnet B vs DeepSeek B, compared on accuracy.

**Guards.** At least 97% of answers are parsed. If fewer than 6500 of the 6750 answers come back, report partial results only.

**Amendment (2026-12-03, during the run).** The first launch used the wrong task sample: 15 projects x 30, while the DeepSeek run used 6 projects x 75. The run was stopped at about 2400 answers and restarted on the correct sample of 6 x 75. The calibration answers are not reused. The partial run is kept as `runs/sonnet-20261203-sample15x30.jsonl` and is reported only as exploratory, on a different sample. The hypotheses and the decision rules are unchanged.
