# Pre-registration: ordering within a project, and conformal ranges (2026-12-07)

Written before any ranking or coverage number was computed on these answers. $0: existing answers only.
Source of both ideas: plateau-hypotheses-lit-2026-12-07.md, directions 4 and 6.

## Data
- Seed 2 (450 tasks, confirm-20261205.jsonl, answer c1) and seed 3 (450 tasks, r4confirm-20261205.jsonl, answer c1,
  tasks rebuilt with the code of spread_triage.py --seed3). Single Sonnet answer, 8 recent examples. A missing answer
  falls back to T1 for ordering and intervals.
- T1 = median of the 8 recent labels. T_sim = label of the most similar earlier task of the same project (TF-IDF
  cosine over title + description, the R1 code, window 500 earlier tasks with points and description). T_sim is the
  stronger no-model comparator: the near-duplicate label beat the model in pairs-result.md.

## H-R: the model orders tasks within a project
- Pairs: both tasks in the same sample and project, labels at least 2 steps apart on the project scale (position in
  the sorted list of the project's earlier label values; the later task's scale).
- Concordance = share of pairs put in the right order; a tie in the estimate counts 0.5. Same for T1 and T_sim.
- Interval: bootstrap over tasks (pairs rebuilt from the resampled tasks), 2,000 rounds, seed 1.
- Primary sample: seed 2. Replication: seed 3.
- GO if on seed 2 the model's concordance >= 0.70 AND (model - T_sim) has an interval above zero, AND on seed 3 the
  model is >= 0.65 and above T_sim. Otherwise NO-GO.

## H-C: conformal ranges keep their promise and adapt
- Residual r = |log2(estimate / label)|. Calibrate on seed 2, test on seed 3 (fresh tasks).
- Plain: q = the ceil(0.8 (n+1))-th smallest r on seed 2; range = estimate x/÷ 2^q.
- Adaptive: s = population standard deviation of log2 of the 8 example labels; score r / (s + 0.25); range
  = estimate x/÷ 2^(q' (s + 0.25)).
- GO if plain coverage on seed 3 is in [0.76, 0.84] AND adaptive coverage is in [0.76, 0.84] with mean log2 width at
  least 10% smaller than plain. Otherwise NO-GO (coverage alone still reported as the practical range).
- Reported: coverage of the model's own stated range on seed 3; per-project coverage; range in plain words
  ("80% of tickets land within x N of the estimate").

## Script
analysis/rank_conformal.py, written after this file.
