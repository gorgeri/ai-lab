# Pre-registration: different examples per agent (2026-12-03)

Written before any call of this run. Literature basis: analysis/improve-ideas-lit.md, ideas 2 and 3.

## Question
Our five repeats (B) read the same 8 examples and their errors correlate 0.96 (Sonnet). Does giving each of five agents a different set of 8 examples make their errors less correlated and the median more accurate?

## Data and model
Same 450 TAWOS tasks (6 projects x 75, seed 1), same prompt template, same neutral system prompt as B. Model: Claude Sonnet 5.5 via `claude -p` (subscription). Examples are drawn only from tasks of the same project that come before the target task (no leakage).

## Condition D (five agents, five example sets)
- d1: 8 most recent prior tasks. This is exactly B answer no. 1, reused, not re-run.
- d2: range-covering: 8 prior tasks spread over the distinct point values of the project.
- d3: most similar: 8 prior tasks with the highest TF-IDF cosine similarity of title + description.
- d4, d5: 8 random prior tasks from before the 8 most recent (seeded by task id).
Group answer: median of the five.

## Primary decision (both required for GO)
(a) Mean pairwise Pearson correlation of signed log2 errors among the five D members is below 0.75.
(b) Mean error of D median is lower than mean error of B median (existing run) by at least 0.02 (absolute, log2 units), and the 95% paired bootstrap interval (tasks, 10,000 rounds, seed 1) of the difference excludes zero.
If (a) holds and (b) fails: diversity bought with worse members, NO-GO.

## Secondary (reported, no decision)
- Each single example strategy (d2, d3, d4) vs d1 (most recent): mean error, bootstrap interval.
- Stacking (idea 1): log2 regression of truth on D median and T1, fit on 5 projects, tested on the 6th, rotated; compared with D median.
- n_eff = 5 / (1 + 4 rho) for D.

## Error measure
|log2(estimate / team estimate)|, missing answer = 2.0. Same scoring code as the earlier runs.

## Cost
1800 new calls (4 x 450), about 1% of the weekly subscription limit.

## Note added before launch
The prompt template is kept byte-identical to B, so d2-d5 prompts still call the examples "recent" (недавних). Only the example set changes.
