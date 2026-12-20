# Registered analysis of existing logs: H1-H4 (2026-12-05)

Written before any of these four numbers was computed. Rules copied unchanged from `analysis/fable-hypotheses-2026-12-05.md` (independent review by a separate model that looked only at log structure, not at outcomes). Thresholds are frozen here.

Status: these tasks were already analysed by the authors, so this is a registered analysis of existing logs, weaker than a blind prereg. Holdout: the same script on the fresh 450 tasks of `prereg-confirm-2026-12-05.md` where the data allow it (H2, H3 with single answer, H4), and DeepSeek logs for H2.

House rules: error = |log2(estimate / team estimate)|, missing = 2.0; paired bootstrap over tasks, 10,000 rounds, seed 1, 95% interval.

## H1. Anchoring elasticity
Condition D (d1..d5): x = log2(median label of the shown example set), y = log2(estimate), both centred within task; pooled within-task slope beta.
- PASS: beta >= 0.40 and lower bound > 0.25.
- FAIL: beta < 0.20 or interval includes 0.
- Otherwise: "partial anchoring", no claim.
Secondary: mean signed error d2 - d1; beta per project.

## H2. Stated range width predicts error
Sonnet B answer no. 1, w = log2(to / from) from the `ДИАПАЗОН` line; "wide" = w strictly above the project median.
- PASS: error(wide) - error(narrow) >= 0.08 and lower bound > 0, AND the count-weighted within-estimate-value difference (values with >= 20 tasks) is >= 0.04.
- Claimed only if DeepSeek B no. 1 also passes.
- If the difference < 0.03 with upper bound < 0.08: "the stated range carries no information about the error".
Secondary: share of team estimates inside the range; error on the 70% narrowest tasks vs all.

## H3. Stacking is mostly a bias correction
Leave-one-project-out, snapping as in `diverse_stats.py`. M0 raw D median; M1 + intercept; M2 + slope; M3 + T1.
- PASS (debiasing): error(M1) - error(M3) <= 0.015 and upper bound < 0.03.
- FAIL (T1 carries information): error(M1) - error(M3) >= 0.03 and lower bound > 0.
- Otherwise inconclusive.
Secondary: fitted slopes; same with B median.

## H4. Similar-examples gain is in the labels
T_sim = median label of the same 8 TF-IDF neighbours as d3, no model.
- (a) error(T1) - error(T_sim) >= 0.02, lower bound > 0.
- (b) error(T_sim) - error(d3) >= 0.03, lower bound > 0.
Readings as in the Fable note.

## H5 (900 calls, shuffled labels / title only)
Run only if H1 lands outside the "between" zone, with its own prereg.
