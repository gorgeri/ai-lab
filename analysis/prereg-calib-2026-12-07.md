# Pre-registration: put the model's order onto the team's scale (2026-12-07)

Written before any number of this test was computed. $0: existing single Sonnet answers only.

## Why
rank-conformal-result.md: the model orders tasks within a project well (79-80% of clearly different pairs) but its
absolute points are only 11-17% better than the recent median (T1). If the weakness is the team's scale, a monotone
map from the model's estimate to the team's labels, learned from the project's own earlier tasks, should cut the
absolute error while keeping the order.

## Data
Single Sonnet answer, 8 recent examples, neutral prompt, on three disjoint samples of the six study projects:
seed 1 (sonnet-20261203.jsonl, variant B, no 1), seed 2 (confirm-20261205.jsonl, no 1), seed 3 (r4confirm-20261205.jsonl,
variant c1). 1,350 tasks, about 225 per project. A missing answer: the task is used neither for training nor scored on
the model (it keeps its error 2.0 for the raw and calibrated model alike).

## Method
For a test task, training pairs = all tasks of the same project from any of the three samples that come earlier in
time (lower index in the project) and have an answer: x = log2(model estimate), y = log2(team label).
Isotonic regression (pool adjacent violators, non-decreasing) of y on x; the prediction for the test task is the
fitted value at its x (step function, nearest fitted x if outside the range; ties in x averaged). If fewer than 15
training pairs exist, the prediction is the raw model estimate. Calibrated estimate = 2^prediction.

## Decision
Error = |log2(estimate / label)|. D = error(raw) - error(calibrated), paired bootstrap over tasks, 10,000 rounds, seed 1.
Primary: seed 3 tasks. Replication: seed 2 tasks. GO if on seed 3 D >= 0.03 with the interval above zero AND on seed 2
D > 0. Otherwise NO-GO.

## Reported, no decision
- Calibrated error next to T1 and to the raw model; share of tasks with the fallback.
- Ordering concordance of the calibrated estimate (pairs 2+ steps apart) to show the order is kept.
- Seed 1 tasks scored the same way (little training history: exploratory).

## Script
analysis/calib.py, written after this file.
