# Pre-registration: round 2, R1-R5 (2026-12-05)

Written before any of these numbers was computed and before any call of R2/R4. Rules, thresholds and holdouts copied unchanged from `analysis/fable-hypotheses-round2-2026-12-05.md` (written by a separate model that computed no outcomes). That file is the full text of the rules; this file freezes them.

House rules: error = |log2(estimate / team estimate)|, missing = 2.0; paired bootstrap over tasks, 10,000 rounds, seed 1, 95% interval. Fresh 450 = seed-2 sample of `confirm_run.py`; old 450 = seed 1; baseline on fresh = c1.

## R1 label-noise floor (0 calls)
Same-project pairs, TF-IDF cosine >= 0.90 (tokenizer of `tfidf_top`), both descriptions non-empty, each task in at most one pair (nearest partner; search window: 500 previous labelled tasks). d = mean |log2(sp_a/sp_b)|, bootstrap over pairs. PASS d >= 0.30 and lower bound > 0.20; FAIL upper bound < 0.20. Fewer than 150 pairs: lower threshold once to 0.80. Register on the 6 study projects, holdout on the other TAWOS projects; claim only if both pass. Report d at 0.80, 0.90, identical text, and for random same-project pairs.

## R2 capability ladder (900 calls)
Fresh 450, prompt byte-identical to c1, `--model haiku` and `--model opus`, one answer each.
(a) interval of error(c1) - error(opus) inside +/-0.04 (refuted if >= 0.03 with lower bound > 0).
(b) signed-error correlation Sonnet-Opus and Sonnet-Haiku both >= 0.75; below 0.60 for either = real independence.
(c) error(c1) - error(median of three) < 0.02 or interval includes 0; GO for mixing only if >= 0.02 with lower bound > 0.
Opus checked on 20 calls first.

## R3 gated retrieval (0 calls)
s = mean cosine of the 8 retrieved neighbours. Moderator on fresh: gain g = error(c1) - error(c3); top-third minus bottom-third of s (thirds within project) >= 0.06, lower bound > 0. Method: tau chosen on old 450 only (maximises mean error(d1) - error(gated) over candidate thresholds = observed s values), frozen, applied on fresh; GO if error(c1) - error(gated) >= 0.02, lower bound > 0.

## R4 more examples (900 calls)
Fresh 450, k16 and k32 most recent labelled prior tasks, same template and cuts.
GO: error(c1) - error(k32) >= 0.02, lower bound > 0; k16 between or beats c1 by >= 0.01, else "unstable".
NO-GO claim "8 are enough": interval of error(c1) - error(k32) inside +/-0.03.
Secondary: T16, T32 calculators.

## R5 edge vs description length (0 calls)
Edge = error(T1) - error(model) per task; L = word count of description after the 300-word cut; thirds within project. PASS edge(long) - edge(short) >= 0.08, lower bound > 0. "Length does not matter": upper bound < 0.08 and point < 0.03. Register on old 450 (B no. 1), holdout fresh 450 (c1); claim only if both pass.
