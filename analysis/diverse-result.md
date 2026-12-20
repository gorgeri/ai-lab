D answers parsed: 1800/1800

## Primary
(a) mean pairwise error correlation in D: 0.85 (B: 0.96); n_eff 1.13; rule < 0.75 -> FAIL
(b) error B median 0.633, D median 0.648; B - D = -0.016 [-0.050, +0.019]; rule >= 0.02 and lo > 0 -> FAIL

## Secondary: single example strategies vs d1 (most recent)
- d2 range-covering: 0.726 vs d1 0.635; d1 - d2 = -0.091 [-0.133, -0.051]
- d3 most similar (TF-IDF): 0.604 vs d1 0.635; d1 - d3 = +0.031 [-0.013, +0.075]
- d4 random older: 0.713 vs d1 0.635; d1 - d4 = -0.078 [-0.123, -0.035]
- d5 random older 2: 0.662 vs d1 0.635; d1 - d5 = -0.027 [-0.073, +0.018]

## Secondary: stacking D median + T1, leave-one-project-out
stacked 0.588 vs D median 0.648; D - stacked = +0.060 [+0.016, +0.104]
stacked vs B median: B - stacked = +0.044 [-0.001, +0.090]
