## H1 anchoring elasticity
beta 0.188 [0.160, 0.217] -> FAIL
secondary: mean signed error d2 - d1 = +0.074
beta per project: DM 0.11, DNN 0.28, EVG 0.13, MULE 0.17, TIMOB 0.28, TISTUD 0.38

## H2 stated range width predicts error
Sonnet: parsed ranges 450/450; error wide 0.632, narrow 0.636; diff -0.004 [-0.126, +0.115]; within-value -0.035 (4 values) -> FAIL
   team estimate inside range 83%; error on 70% narrowest 0.661 vs all 0.635
DeepSeek: parsed ranges 450/450; error wide 0.553, narrow 0.711; diff -0.158 [-0.277, -0.039]; within-value -0.192 (4 values) -> NO INFO
   team estimate inside range 82%; error on 70% narrowest 0.717 vs all 0.654
H2 claim (both models): FAIL

## H3 stacking = bias correction?
D median (primary): M0 0.647, M1 0.697, M2 0.767, M3 0.588; M1 - M3 = +0.109 [+0.063, +0.155] -> FAIL (T1 carries information); slope M2 0.89, M3 0.68
B median (secondary): M0 0.633, M1 0.633, M2 0.751, M3 0.601; M1 - M3 = +0.032 [-0.000, +0.065] -> INCONCLUSIVE; slope M2 0.87, M3 0.67

## H4 similar-examples gain
T1 0.711, T_sim 0.723, d3 0.604
(a) T1 - T_sim = -0.012 [-0.075, +0.051] -> FAIL
(b) T_sim - d3 = +0.119 [+0.057, +0.183] -> PASS
reading: reading: the model uses the analogies

## Reading (written after the run)
- H1 FAIL (beta 0.19, rule >= 0.40): changing the examples' median by one log2 step moves the estimate by only 0.19 steps. The model is not mainly anchored on the labels; it reads the task. Range-covering examples still push estimates up (+0.07 signed).
- H2 FAIL for Sonnet (no difference). DeepSeek goes the opposite way: wide ranges have LOWER error (-0.16). The script labelled it "NO INFO" because the rule only foresaw a positive direction; the honest label is "reverse, not predicted". Either way the stated range is not a usable risk signal.
- H3 FAIL (T1 carries information): intercept alone (M1 0.697) is worse than the raw median (0.647); T1 brings it to 0.588. With leave-one-project-out, T1 supplies the project's own size level, which a global intercept and slope cannot. Fitted slope on the model 0.68 (< 1): no extremizing.
- H4: (a) FAIL, (b) PASS. Labels of the similar tasks alone (T_sim 0.723) are no better than T1; the model on the same examples gets 0.604. The gain from similar examples comes from the model reading the analogies.
- Consequence by the H5 trigger rule: H1 is outside the "between" zone, so H5 runs (prereg-h5-ablation-2026-12-05.md).
