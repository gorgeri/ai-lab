# New testable hypotheses for the paper (2026-12-05)

Scope: 3-5 hypotheses beyond the confirmation run of "similar examples" and "stacking" on fresh tasks (running separately, not proposed here). Read for this note: `paper/draft.uk.md`, all `analysis/*-result.md`, `noise-check.md`, `sleep-pilot.md`, the four preregs, `improve-ideas-lit.md`, `fable-review.md`, `tawos.py`, `diverse_run.py`, `diverse_stats.py`.

**What I did and did not look at.** I checked log structure only: the `ДИАПАЗОН` line parses in 2250/2250 Sonnet B answers, 2250/2250 DeepSeek B answers and 1800/1800 D answers. I computed no error, correlation or slope for any hypothesis below. The authors have already seen these 450 tasks, so every zero-call test here is "registered analysis of existing logs", weaker than a blind prereg. Each one names a holdout.

**House rules used everywhere.** Error = |log2(estimate / team estimate)|, missing = 2.0. Paired bootstrap over tasks, 10,000 rounds, seed 1, 95% interval. Same 450 tasks (6 x 75, seed 1) unless stated. Cost: 8 workers, about 1.2 s per call effective, so 450 calls take about 9 minutes.

## Ranking (value for the paper / cost)

| # | Hypothesis | New calls | Minutes | Type |
|---|---|---|---|---|
| 1 | Anchoring elasticity: the estimate follows the labels of the shown examples | 0 | 5 (script) | explanatory |
| 2 | The model's own range width predicts its error | 0 | 5 (script) | positive, practical |
| 3 | Stacking is mostly a bias correction | 0 | 5 (script) | protects the positive claim |
| 4 | The "similar examples" gain is in the labels, not in the reading | 0 | 5 (script) | explanatory |
| 5 | Shuffled example labels and a title-only task barely hurt | 900 | 18 | explanatory, causal |

Zero new calls: H1, H2, H3, H4.

---

## H1. Anchoring elasticity (0 calls)

**Claim and mechanism.** The estimate is driven by the label distribution of the 8 shown examples more than by the task text. This would explain three results with one number: repeats correlate 0.96 because they share one anchor, different example sets drop it only to 0.85 (`diverse-result.md`), and the agent correlates 0.60 with T1, a calculator that sees labels only (`noise-check.md`, draft Table 3). It also explains why range-covering examples hurt (0.726 vs 0.635), against Shetty et al. in `improve-ideas-lit.md` idea 3: a set that includes the top of the scale pulls every estimate up.

**Prediction and rule.** Condition D is a natural experiment: the task text is fixed and the example set varies five ways. For each task take the five members d1..d5, x = log2(median label of the shown set), y = log2(estimate), both centred within the task. Pooled within-task slope beta of y on x.
- PASS (anchoring): beta >= 0.40 and the lower bound of the interval (resampling tasks) is above 0.25.
- FAIL (model reads the task): beta < 0.20 or the interval includes 0.
- Between: report as "partial anchoring", no claim.
Secondary, no decision: mean signed error of d2 minus d1 (predicted >= +0.15, the range-covering overshoot); beta per project (same sign in at least 5 of 6).

**Design.** Rebuild the d2-d5 example sets with the functions in `diverse_run.py` (deterministic, seeded by task id). Estimates from `runs/diverse-20261203.jsonl`, d1 from B answer no. 1 in `runs/sonnet-20261203.jsonl`. Tasks where all five sets have the same median contribute nothing and stay in. Holdout: the same slope on the D members of the fresh-450 run if it logs them.

**Cost.** 0 calls, one script of about 40 lines.

**Paper gain.** Pass: section 3.5.2 gets a measured cause ("a one-step change in the examples' median moves the estimate by beta steps"), and the range-covering failure becomes a finding that contradicts Shetty et al. with a mechanism. Fail: the draft sentence "the bottleneck is the information in the prompt" must point at the task text, not the examples, and H5 becomes the main test.

## H2. The model's range width predicts its error (0 calls)

**Claim and mechanism.** Every answer already contains `ДИАПАЗОН: from-to`, never analysed. If a wide range marks tasks where the model is wrong, a single agent can say which estimates to distrust. That is a practical positive result next to the negative one: extra agents do not lower the error, but one agent's own range tells where a human should look. The lit review has no evidence on this for story points, so the effect size is unknown.

**Prediction and rule.** Sonnet B answer no. 1. w = log2(to / from). A task is "wide" if w is strictly above the median w of its project.
- PASS: mean error(wide) - mean error(narrow) >= 0.08 and the interval lower bound is above 0 (resample tasks, recompute both group means).
- FAIL otherwise. If the difference is below 0.03 with an upper bound below 0.08, state "the stated range carries no information about the error".
Guard against the trivial reading (wide range = large estimate = large task, and large tasks are underestimated): the same difference inside each estimate value with at least 20 tasks, weighted by count, must keep its sign and stay above 0.04. Secondary: share of tasks with the team estimate inside the range; error on the 70% narrowest tasks vs all 450 (risk-coverage).

**Design.** Existing logs only. Built-in replication on a second model: the same rule on DeepSeek B no. 1 (`runs/eval-20261202-180921.jsonl`). Claim it only if both models pass. Holdout: fresh-450 answers.

**Cost.** 0 calls.

**Paper gain.** Pass: a constructive section ("what to do instead of adding agents") with a risk-coverage figure. Fail: a second sharp negative, "the model does not know when it is wrong", which strengthens the title claim. Both outcomes are publishable.

## H3. Stacking is mostly a bias correction (0 calls)

**Claim and mechanism.** The post-hoc stacking gain (0.588 vs 0.633) may come from the intercept alone. Both models overestimate by about +0.2 log2 (draft 3.5.2), and `improve-ideas-lit.md` idea 1 puts the value of removing that bias at about 3% of the error. If a one-number shift recovers most of the gain, T1 adds little and the honest name of the method is "debiasing", not "combining information".

**Prediction and rule.** Same leave-one-project-out loop and snapping as `diverse_stats.py`, four nested models on log2 scale: M0 raw D median; M1 D median + intercept; M2 intercept + slope; M3 intercept + slope + T1 (the current stack).
- PASS (debiasing): error(M1) - error(M3) <= 0.015 and the interval upper bound is below 0.03.
- FAIL (T1 carries information): error(M1) - error(M3) >= 0.03 and the lower bound is above 0.
- Otherwise inconclusive.
Secondary: fitted slope on the model in M2 and M3. A slope at or below 1 closes the "extremizing" idea, as the lit review predicted. Repeat with B median in place of D median.

**Design.** Existing logs. Rerun unchanged on the fresh-450 logs when they arrive; that run is the holdout.

**Cost.** 0 calls, about 20 lines added to `diverse_stats.py`.

**Paper gain.** A reviewer will ask this as soon as stacking is shown. Pass: the method shrinks to "subtract a per-model constant learned on other projects", simpler and easier to defend. Fail: evidence that the model and the calculator hold different information (their errors correlate 0.6), the first working source of independence in the paper.

## H4. The "similar examples" gain is in the labels (0 calls)

**Claim and mechanism.** d3 (8 TF-IDF nearest tasks) scored 0.604 vs 0.635. Either the model reads the analogies, or the neighbours' labels alone are better than the recent ones. A calculator separates the two: T_sim = median label of the same 8 nearest tasks, no model. Tawosi et al. and Maha et al. (lit review, idea 3, "evidence against") predict that similarity alone gives little.

**Prediction and rule.**
- (a) error(T1) - error(T_sim) >= 0.02 with the lower bound above 0: neighbours' labels carry signal without a model.
- (b) error(T_sim) - error(d3) >= 0.03 with the lower bound above 0: the model adds value on top of its own examples.
Readings: (a) pass and (b) fail = "labels, a no-LLM analogy estimator is enough"; (a) fail and (b) pass = "reading"; both pass = both; both fail = the d3 gain is likely noise, which is a warning for the confirmation run.

**Design.** `tfidf_top` from `diverse_run.py` gives the same 8 neighbours as d3. Uses only tasks created earlier, so no leakage. Add T_sim as a third input to the H3 stack as a secondary line.

**Cost.** 0 calls.

**Paper gain.** Tells the reader what kind of result the confirmation run confirms. The both-fail outcome protects the paper from publishing a noise finding.

## H5. Shuffled labels and a title-only task (900 calls)

**Claim and mechanism.** Two causal ablations of "what in the prompt does the model use". (S) Same 8 recent examples, labels permuted among them (derangement seeded by task id): the label distribution and T1 stay identical, the text-to-label mapping is destroyed. (T) Same prompt, target description removed, title kept. If H1 holds, S should cost little. T tests the draft's sentence that the limit is the information in the prompt (3.5.3).

**Prediction and rule.** Baseline: Sonnet B answer no. 1 (d1). Margin 0.03 for both.
- S: predicted "no reliance on the mapping": error(S) - error(d1) has an upper bound below 0.03. Harm = difference >= 0.03 with lower bound above 0.
- T: predicted harm: error(T) - error(d1) >= 0.03 with lower bound above 0. "Description not used" = upper bound below 0.03.
- Anything else is inconclusive.
Placebo for run-day drift, free: error(B no. 2) - error(B no. 1) must lie inside +/-0.01, otherwise add 450 fresh d1 calls.

**Design.** Template byte-identical to B except the changed field. Same neutral system prompt, same `claude -p` flags as `diverse_run.py`. Tasks whose 8 labels are all equal are unchanged under S and stay in.

**Cost.** 900 calls, about 18 minutes.

**Paper gain.** S passes: together with H1, a strong statement that examples act as an anchor, not as analogies, which explains why personas, repeats, a leader and a stronger model all fail. S fails: the model does learn the mapping, so better example selection is a real lever and the confirmation run has a mechanism. T decides whether the "information limit" sentence stays in the conclusions or is cut.

---

## Order of work

1. One script for H1-H4 on existing logs (about an hour, 0 calls). Write the four rules into a `prereg-*.md` first.
2. Rerun the same script unchanged on the fresh-450 logs as the holdout.
3. H5 only if H1 lands outside the "between" zone; it is the causal check of H1.

## Limits of this note

- Zero-call tests reuse tasks the authors have already analysed. Only the fresh-450 rerun and the DeepSeek replication (H2) are independent evidence.
- H1 is within-task but not randomised: the example strategies differ in more than the label median (similarity, recency). H5-S is the clean version.
- Thresholds (0.40, 0.08, 0.015, 0.02, 0.03) are my choices, sized to the bootstrap half-widths seen so far (about 0.04-0.05 for single-answer comparisons). Change them before the script runs, not after.
- No new literature was opened for this note. References are the ones already verified in `improve-ideas-lit.md`.
