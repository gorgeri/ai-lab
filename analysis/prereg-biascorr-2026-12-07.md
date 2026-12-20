# Pre-registration: correct the model by its own recent errors on the same team (2026-12-07)

Written before any number of this test was computed. $0, existing answers. Idea "NEW A" of novelty-check-2026-12-07.md
(transfer from weather forecasting: running bias correction of a forecast model).

## Data
All single Sonnet answers with the c1 setup (8 most recent examples, neutral prompt) on the three disjoint samples:
seed 1 (sonnet-20261203.jsonl, variant B no. 1), seed 2 (confirm-20261205.jsonl, c1), seed 3 (r4confirm-20261205.jsonl,
c1). Per project 225 tasks, ordered by their position in the project (creation order).

## Method
For task i of a project: b_i = mean signed error log2(est / real) of the K = 10 latest earlier tasks of the same project
in this pooled set (labels of earlier tasks are known at estimation time, so no leakage). Corrected estimate:
log2(est) - b_i, snapped to the nearest value of the task's scale. Tasks with fewer than K earlier tasks keep the raw
estimate (counted).

## Decision
Gain = mean error(raw) - mean error(corrected) over all 1,350 tasks. GO if gain >= 0.02 and the 95% paired bootstrap
interval (tasks, 10,000 rounds, seed 1) is above zero, AND the gain is positive on at least 2 of the 3 seeds separately.

## Early stop / secondary (reported)
- Lag-1 autocorrelation of signed errors within project (if ~0, a gain is not expected).
- K = 5 and K = 20; half correction (log2(est) - 0.5 b_i).
- The same correction applied to T1 (does the team's drift alone explain it?).

## Script
analysis/biascorr.py.
