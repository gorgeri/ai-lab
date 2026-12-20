# Round 2 hypotheses (2026-12-05)

Read for this note: `confirm-result.md`, `fable-h1h4-result.md`, `prereg-confirm-2026-12-05.md`, `prereg-h5-ablation-2026-12-05.md`, `confirm_run.py`, structure of `runs/confirm-20261205.jsonl`. `h5-result.md` did not exist when this was written (`h5-run.log` showed 800/900), so nothing here depends on it; R5 says how its outcome changes the reading.

**Not computed.** I computed no error, correlation, similarity or pair count for any hypothesis below.

**Where round 1 leaves the paper.** The model reads the task and the analogies (H1 beta 0.19, H4(b) passed twice). The model beats the calculator by 11% and 17% on two samples. Nothing tried on top of a single answer survives a fresh sample: repeats, personas, leader, different examples, similar examples, stacking, stated range. Three questions stay open: how much of the 0.6 error is removable at all, whether another model errs differently, and whether more of the same information helps.

**House rules.** Error = |log2(estimate / team estimate)|, missing = 2.0. Paired bootstrap over tasks, 10,000 rounds, seed 1, 95% interval. "Fresh 450" = seed 2 sample of `confirm_run.py`; "old 450" = seed 1. Baseline on fresh = c1 (8 most recent, one Sonnet answer). 450 calls take about 9-12 minutes with 8 workers.

## Ranking (value / cost)

| # | Hypothesis | New calls | Sample | Type |
|---|---|---|---|---|
| R1 | Near-duplicate tasks with different labels set a floor of at least half the model's error | 0 | all 23 projects, 17 unseen as holdout | explanatory, ceiling |
| R2 | Capability ladder Haiku / Sonnet / Opus: same accuracy, same errors | 900 | fresh 450 | sharp negative, blind |
| R3 | Similar examples help only when the neighbours are really close (gated retrieval) | 0 | fit old, test fresh | moderator + method |
| R4 | More examples: 16 and 32 recent vs 8 | 900 | fresh 450 | positive, dose-response |
| R5 | The model's edge over the calculator grows with description length | 0 | fit old, test fresh | explanatory |

Total new calls: 1800 (R2 900, R4 900). Zero calls: R1, R3, R5.

---

## R1. Label-noise floor from near-duplicate tasks (0 calls)

**Claim and mechanism.** The draft lists as its first limitation that no second human estimate exists, so the reachable accuracy is unknown (3.6). TAWOS has an internal substitute: pairs of tasks in one project with almost the same text that received different story points. If the team disagrees with itself on such pairs by a large margin, a large part of the 0.59-0.63 error is not removable by any estimator. This fits the low ceiling noted at the top of `improve-ideas-lit.md` (correlations 0.34-0.45 in Shetty et al. and Khan et al.).

**Prediction and rule.** Pair = two labelled tasks of one project, TF-IDF cosine of title + description >= 0.90 (same tokenizer as `tfidf_top`), both descriptions non-empty. Each task enters at most one pair (its nearest partner). d = mean |log2(sp_a / sp_b)| over pairs, bootstrap over pairs.
- PASS (noise is a major share): d >= 0.30 and the lower bound is above 0.20.
- FAIL (labels are consistent): upper bound below 0.20. Then the model is far from the floor and the "information limit" reading needs other support.
- Otherwise inconclusive.
Guards: at least 150 pairs overall, else lower the threshold once to 0.80 and say so. Report d at 0.80, 0.90 and identical text, to show the trend as similarity goes to 1. Report d next to the same quantity for random same-project pairs (the no-information level).

**Design.** Register on the 6 study projects, holdout on the 17 other TAWOS projects in `lore-generator/data/tawos`, which no run has touched. Claim only if both pass. Secondary on the fresh 450: for tasks that have a prior near-duplicate, error of "copy the twin's label" vs error of c1.

**Cost.** 0 calls. TF-IDF over all pairs of one project is quadratic; restrict to a window of the 500 previous tasks if slow.

**Paper gain.** Pass: one sentence replaces the limitation: "the team disagrees with itself by d on near-identical tasks, so at most (0.6 - floor) is left for any method". It explains why every add-on failed. Near-duplicates are not true repeats, so d is an upper estimate of the noise and the text must say "at most". Fail: the residual error is real signal that the model misses, and R4 and R5 become the main line.

## R2. Capability ladder: Haiku, Sonnet, Opus (900 calls)

**Claim and mechanism.** Draft 3.5.3 says a stronger model is not more accurate, from one pair (DeepSeek vs Sonnet, old sample, error correlation 0.84). Kim et al. (lit review) report correlated errors across models, more so for stronger ones. A three-step ladder on blind tasks tests both parts: accuracy does not rise with capability, and a model of another size is not an independent voice.

**Prediction and rule.** Fresh 450, prompt and examples byte-identical to c1, one answer each from `--model haiku` and `--model opus`.
- (a) Accuracy flat: the interval of error(c1) - error(opus) lies inside +/-0.04. Refuted if the difference is >= 0.03 with lower bound above 0.
- (b) Errors shared: Pearson correlation of signed log2 errors, Sonnet-Opus and Sonnet-Haiku, both >= 0.75 (prediction). Below 0.60 for either = a real source of independence.
- (c) No ensemble gain: error(c1) - error(median of the three) < 0.02 or the interval includes 0. GO for mixing only if >= 0.02 with lower bound above 0.
Secondary: error(haiku) - error(c1); T1 - haiku (does the cheapest model still beat the calculator).

**Design.** Same flags as `confirm_run.py`, only `--model` changes. Record the model id returned in the JSON. Same provider, so this is a ladder of size, not of family; the cross-provider point stays the DeepSeek pair on the old sample.

**Cost.** 900 calls. Opus uses more of the subscription limit per call than Sonnet; check on 20 calls first.

**Paper gain.** Pass on (a)-(c): the claim "model strength is not the limit" rests on three models and a blind sample, and (c) closes the paper's own future-work item "use models of different families" for same-provider models. Fail on (a): Opus is better, the conclusion in 3.5.3 is rewritten. Fail on (b) with pass on (c): low correlation without gain, the same pattern as condition D.

## R3. Gated retrieval: similar examples help when neighbours are close (0 calls)

**Claim and mechanism.** Similar examples failed on average (+0.009) but the per-project table is uneven: DM and EVG gain, TIMOB loses. H4(b) shows the model reads the analogies, so far-off "nearest" tasks are just eight worse examples than recent ones. The moderator is the similarity itself: s = mean cosine of the 8 retrieved neighbours.

**Prediction and rule.**
- Moderator: on the fresh 450, gain g = error(c1) - error(c3). g in the top third of s minus g in the bottom third >= 0.06, lower bound above 0 (resample tasks). Thirds cut within project.
- Method: choose a threshold tau on the old 450 only (the value of s that maximises mean error(d1) - error(gated), d1 and d3 as inputs), freeze it, then on the fresh 450 use c3 if s >= tau, else c1. GO if error(c1) - error(gated) >= 0.02 with lower bound above 0.
Six projects are too few to test a project-level moderator; report per-project mean s against per-project gain as a table only.

**Design.** All answers exist (d1, d3, c1, c3). tau is fixed from old data before the fresh errors are joined. True blind test, if both pass: seed 3 sample, 900 calls, outside this round's budget.

**Cost.** 0 calls.

**Paper gain.** Pass: explains the project pattern and gives a cheap rule ("retrieve only when something close exists"), in line with Maha et al. finding no average gain for retrieval. Fail: the project differences are noise at 75 tasks per project, and the paper should say so and not interpret the table.

## R4. More examples: 16 and 32 recent vs 8 (900 calls)

**Claim and mechanism.** The model extracts 17% over the calculator from 8 examples and reads them (H4(b)). Vacareanu et al. (lit review, idea 3) report that in-context regression keeps improving with more examples. Against: T0 (all history) is worse than T1 (last 8), so older labels are worth less. The count of examples is the one prompt variable never varied.

**Prediction and rule.** Fresh 450, k16 = 16 most recent, k32 = 32 most recent prior tasks, same template (the "{n}" field changes), same cuts of 40/120 words per example.
- GO: error(c1) - error(k32) >= 0.02 with lower bound above 0.
- Dose-response guard: error(k16) lies between, or k16 also beats c1 by >= 0.01. A k32 gain with k16 worse than c1 is reported as unstable.
- NO-GO with a claim: the interval of error(c1) - error(k32) lies inside +/-0.03 ("8 examples are enough").
Secondary: calculators T16 and T32 (medians of the labels, no model); slope of log2 estimate on log2 team estimate for 8, 16, 32.

**Design.** `eligible` guarantees 40 prior tasks but only 8 with labels; tasks with fewer than 32 labelled prior tasks get all they have, and the count is reported. Prompts reach about 5,000 words at k = 32.

**Cost.** 900 calls, about 20 minutes; longer prompts use more of the limit.

**Paper gain.** Pass: the first positive result that survives a blind sample, and it fits the paper's message: more information helps, more agents do not. Fail: "eight examples are enough", a practical number for readers, and with R1 the conclusion that the prompt is not short of examples.

## R5. The model's edge grows with description length (0 calls)

**Claim and mechanism.** If the model reads the task, its advantage over the label-only calculator should be larger where there is more to read. Edge = error(T1) - error(model), per task. Using the edge and not the raw error removes most of the "big tasks have long descriptions and large errors" confound, because T1 suffers from the same task size.

**Prediction and rule.** L = word count of the target description after the 300-word cut. Thirds of L within project.
- PASS: edge(long third) - edge(short third) >= 0.08 with lower bound above 0.
- "Length does not matter": upper bound below 0.08 and point estimate below 0.03.
Register on the old 450 (B answer no. 1), holdout on the fresh 450 (c1). Claim only if both pass.

**Design.** Existing logs. Link to H5-T: if title-only harms, R5 should pass (two views of one effect). If title-only does not harm, expect R5 to fail, and the model's 17% edge must come from the title and the examples; say so in 3.5.3.

**Cost.** 0 calls.

**Paper gain.** Pass: observational support for "information in the prompt is the limit", and practical advice (short tickets get calculator-level estimates). Fail together with a harmless title-only: the description is not where the signal is, which narrows the next study to titles and examples.

---

## Order of work

1. R1, R3, R5 in one script, rules written to a prereg first (0 calls). R1 first: it sets how the other results are read.
2. R2 and R4 on the fresh 450 (1800 calls, about 45 minutes).
3. If R3 or R4 passes, the blind confirmation is a seed 3 sample in the next round.

## Limits

- R3 and R5 use fresh-sample answers whose aggregate errors the authors have seen; only the splits are new. R2 and R4 are blind for the new conditions, with c1 as an already known baseline.
- R1 measures disagreement on near-duplicates, not on identical tasks, so it bounds the noise from above.
- Thresholds (0.30, 0.04, 0.75, 0.06, 0.02, 0.08) are my choices, sized to interval half-widths seen so far (0.035-0.07). Change them before the scripts run, not after.
- No new literature was opened; references are those verified in `improve-ideas-lit.md`.
