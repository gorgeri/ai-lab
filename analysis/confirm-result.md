tasks 450; parsed c1 450/450, c3 450/450

| condition | mean error |
|---|---|
| c1 | 0.596 |
| c3 | 0.586 |
| S1 | 0.609 |
| S3 | 0.577 |
| T1 | 0.721 |
| T0 | 0.750 |

## Primary (97.5% intervals, Bonferroni for 2 tests)
H1 similar examples: c1 - c3 = +0.009 [-0.039, +0.059]; rule >= 0.02 and lo > 0 -> NO-GO
H2 stacking: c1 - S1 = -0.014 [-0.050, +0.021]; rule >= 0.02 and lo > 0 -> NO-GO

## Secondary (95% intervals)
- c1 - S3 = +0.019 [-0.027, +0.064] (+3%)
- T1 - c1 = +0.125 [+0.059, +0.190] (+17%)
- T0 - c1 = +0.154 [+0.082, +0.225] (+21%)
- c3 - S3 = +0.009 [-0.024, +0.041] (+2%)

| project | c1 | c3 | S1 | S3 | T1 |
|---|---|---|---|---|---|
| DM | 0.873 | 0.815 | 0.816 | 0.737 | 0.889 |
| DNN | 0.407 | 0.430 | 0.395 | 0.451 | 0.505 |
| EVG | 0.445 | 0.391 | 0.368 | 0.314 | 0.515 |
| MULE | 0.663 | 0.656 | 0.711 | 0.687 | 0.825 |
| TIMOB | 0.682 | 0.716 | 0.811 | 0.789 | 0.976 |
| TISTUD | 0.504 | 0.509 | 0.556 | 0.483 | 0.616 |

## Holdout of registered analyses (fresh 450)
H4: T1 0.721, T_sim 0.782, c3 0.586
H4(a) T1 - T_sim = -0.061 [-0.129, +0.005] -> FAIL
H4(b) T_sim - c3 = +0.196 [+0.137, +0.255] -> PASS
H2 (c1 ranges, parsed 450/450): error wide 0.586 vs narrow 0.599, diff -0.012
