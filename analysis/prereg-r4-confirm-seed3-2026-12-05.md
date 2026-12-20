# Pre-registration: blind confirmation of R4 (16 examples) on a third sample (2026-12-05)

Written before any call of this run. R4 passed on the fresh 450 (c1 0.596, k16 0.555, k32 0.555; c1 - k16 = +0.041 [+0.011, +0.071]), see `analysis/round2-r24-result.md`. Because two earlier gains of similar size vanished on new data, the one positive result is confirmed once more on tasks never used before.

## Data
Same 6 projects, 75 tasks per project = 450, `random.Random(3)`, drawn from eligible tasks after removing the seed-1 and seed-2 samples (no overlap with any earlier run).

## Conditions (900 calls, Sonnet, same prompt template and flags)
- c1: 8 most recent labelled prior tasks.
- k16: 16 most recent labelled prior tasks (k32 gave the same error as k16 and costs twice the prompt, so only k16 is confirmed).

## Rule
GO if error(c1) - error(k16) >= 0.02 and the lower bound of the 95% paired bootstrap interval (tasks, 10,000 rounds, seed 1) > 0. Otherwise NO-GO.
Secondary: T16 (median of the 16 labels, no model) vs k16.
