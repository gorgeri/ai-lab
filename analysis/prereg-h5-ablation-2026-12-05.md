# Pre-registration: H5 ablations, shuffled labels and title only (2026-12-05)

Written before any call of this run. Rules copied unchanged from H5 in `analysis/fable-hypotheses-2026-12-05.md`. Trigger: H1 (anchoring elasticity) landed outside its "between" zone (beta 0.188, FAIL), see `analysis/fable-h1h4-result.md`.

## Data and model
Same 450 TAWOS tasks (6 x 75, seed 1). Claude Sonnet 5.5 via `claude -p`, neutral system prompt, same flags as `diverse_run.py`. Prompt template byte-identical to B except the changed field.

## Conditions (900 calls)
- S (shuffled labels): the same 8 most recent examples, their team estimates permuted among them by a derangement seeded by task id (`random.Random("<task id>:S")`). The label multiset and T1 are unchanged; the text-to-label mapping is destroyed. Tasks whose 8 labels are all equal are unchanged and stay in.
- T (title only): the same prompt with the target task's description replaced by an empty string; the title is kept.

## Baseline
Sonnet B answer no. 1 (d1) from `runs/sonnet-20261203.jsonl`. Margin 0.03 for both.

## Rules (paired bootstrap over tasks, 10,000 rounds, seed 1, 95% interval)
- S: "no reliance on the mapping" if the upper bound of error(S) - error(d1) is below 0.03. "Harm" if the difference is >= 0.03 with lower bound > 0. Otherwise inconclusive.
- T: "harm" if error(T) - error(d1) >= 0.03 with lower bound > 0. "Description not used" if the upper bound is below 0.03. Otherwise inconclusive.
- Drift placebo (free): error(B no. 2) - error(B no. 1) must lie within +/-0.01; otherwise note it.

## Prediction from H1/H4 (written before the run)
H1 failed and H4(b) passed, so the model appears to read the examples' content. Expected: S harms (>= 0.03), T harms.

## Cost
900 calls, about 0.5% of the weekly subscription limit, about 25 minutes.
