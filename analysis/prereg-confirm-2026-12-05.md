> **RECONSTRUCTED, NOT THE ORIGINAL.** The original pre-registration (written 2026-12-05 ~10:48, before the run) was overwritten by mistake on 2026-12-05 21:27 and could not be recovered. This text was rewritten afterwards from `analysis/confirm_stats.py` and `analysis/confirm-result.md`. The frozen weights below are identical to those in `confirm_stats.py` (line 10). Known difference: the original H2 compared the stacked formula on the recent-examples answer (S1) with c1; S3 (stacked on similar-examples answers) was secondary. Variant names in the data are `C` with no=1 (recent) and no=3 (similar), not R/S. The authoritative result is `analysis/confirm-result.md`.

# Pre-registration: confirmation on fresh tasks (2026-12-05)

Written before any call of this run. Follows the exploratory findings in analysis/diverse-result.md.

## Question
Two things looked better than the current approach on the first 450 tasks, but they were chosen on those same tasks:
1. Showing the agent the 8 most similar past tasks (TF-IDF) instead of the 8 most recent: 0.604 vs 0.635.
2. Combining the agent's answer with T1 (median of the 8 recent examples) by a fixed formula: 0.588.
Do they hold on 450 new tasks?

## Data
Same 6 TAWOS projects. 75 new tasks per project, drawn with seed 2 from eligible tasks, excluding every task used in the first sample. Examples come only from tasks before the target task.

## Conditions (Claude Sonnet 5.5, `claude -p`, same template and neutral system prompt as before, one answer per task)
- R: 8 most recent prior tasks (current approach, single agent).
- S: 8 most similar prior tasks by TF-IDF cosine of title + description (same code as diverse_run.py, d3).

## Frozen combination formulas (fitted on the first 450 tasks, not refitted)
log2(estimate) = a + b * log2(agent answer) + c * log2(T1), then snapped to the nearest value of the project scale.
- C_R (on R answers): a = -0.1529, b = 0.6652, c = 0.3225
- C_S (on S answers): a = -0.1705, b = 0.7013, c = 0.2880

## Primary hypotheses (two tests, Bonferroni: 97.5% intervals)
H1: S beats R. GO if mean error of R minus S is at least 0.02 and its 97.5% paired bootstrap interval (tasks, 10,000 rounds, seed 1) excludes zero.
H2: C_S beats R. Same rule.

## Secondary (reported, no decision)
C_R vs R; C_S vs S; error correlation between R and S answers.

## Error measure
|log2(estimate / team estimate)|, missing or unreadable answer = 2.0.

## Cost
900 calls, about 0.5% of the weekly subscription limit.
