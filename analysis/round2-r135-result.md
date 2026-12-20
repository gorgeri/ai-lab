## R1 label-noise floor from near-duplicates
study projects (register): identical: n 47, d 0.273 [0.122, 0.453]; >=0.90: n 203, d 0.300 [0.227, 0.380]; >=0.80: n 321, d 0.321 [0.260, 0.386]; random pairs d 0.972 -> rule on >=0.90: PASS
other 17 projects (holdout): identical: n 30, d 0.428 [0.142, 0.761]; >=0.90: n 88, d 0.301 [0.176, 0.445]; >=0.80: n 149, d 0.373 [0.267, 0.483]; random pairs d 1.126 -> rule on >=0.80: PASS
R1 claim: PASS

## R3 gated retrieval
tau (fit on old 450, frozen) = 0.2507; share of fresh tasks using similar examples: 33%
moderator (fresh): gain top third -0.015, bottom -0.028; diff +0.013 [-0.091, +0.118] -> FAIL
method (fresh): gated 0.604 vs c1 0.596; c1 - gated = -0.008 [-0.033, +0.017] -> NO-GO
per project (fresh): DM s 0.217 gain +0.058; DNN s 0.233 gain -0.023; EVG s 0.213 gain +0.053; MULE s 0.204 gain +0.007; TIMOB s 0.227 gain -0.035; TISTUD s 0.254 gain -0.004

## R5 model edge vs description length
old 450 (register): edge short +0.050, mid +0.078, long +0.101; long - short +0.051 [-0.108, +0.214] -> INCONCLUSIVE
fresh 450 (holdout): edge short +0.144, mid +0.134, long +0.099; long - short -0.045 [-0.206, +0.120] -> INCONCLUSIVE
R5 claim: not claimed

## Notes (after the run)
- R1 was first computed with a bug in `dot` (it multiplied the larger vector by itself, so every cosine was ~1; output showed 1930 "identical" pairs with d above random pairs). Fixed and rerun before any reading; R3 and R5 use a separate cosine and were unaffected. Numbers above are the fixed run.
- R1 reading: on near-identical tasks the team disagrees with itself by d = 0.30 log2 (about 1.23x), vs 0.97 for random pairs of the same project. Holdout on 17 untouched projects: 0.37 at the 0.80 threshold (fewer than 150 pairs at 0.90, threshold lowered once as registered). Near-duplicates are not true repeats, so this is an upper estimate of label noise: up to about half of the model's 0.60 error may be noise in the team estimates themselves.
- R3: no moderator, gated retrieval NO-GO. The per-project pattern (DM, EVG gain; TIMOB loses) is not explained by similarity level.
- R5: inconclusive both times, and the direction flips between samples; the model's edge over T1 does not depend clearly on description length.

## Correction, 2026-12-07 (after the run, no new data)
The reading above ("up to about half of the model's 0.60 error may be noise") is too high. d is the gap between TWO noisy
labels, so one label carries half of its square: mean d^2 on the 203 pairs at >=0.90 is 0.410, per-label noise variance
0.205. That is 28% of c1's mean squared error on seed 2 (0.730) and 20% of T1's (1.005). At least two thirds of the
model's error is removable in principle; the model removes about a third of T1's removable error (0.80 -> 0.53).
Computed in the session of 2026-12-07; numbers reproduced from r135.py's pair code.
