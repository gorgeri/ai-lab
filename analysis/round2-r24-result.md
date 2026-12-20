parsed: c1 450, haiku 450, opus 450, k16 450, k32 450
| condition | mean error |
|---|---|
| c1 | 0.596 |
| haiku | 0.685 |
| opus | 0.601 |
| k16 | 0.555 |
| k32 | 0.555 |
| median3 | 0.594 |
| T8 | 0.721 |
| T16 | 0.689 |
| T32 | 0.704 |

## R2 capability ladder
(a) c1 - opus = -0.005 [-0.049, +0.039] -> inconclusive
(b) signed-error correlation Sonnet-Opus 0.87, Sonnet-Haiku 0.86, Haiku-Opus 0.83 -> shared (both >= 0.75)
(c) c1 - median of three = +0.002 [-0.022, +0.025] -> no ensemble gain
secondary: haiku - c1 = +0.089 [+0.044, +0.135]
secondary: T1 - haiku = +0.036 [-0.041, +0.114]

## R4 more examples
c1 - k32 = +0.041 [+0.008, +0.075]; c1 - k16 = +0.041 [+0.011, +0.071] -> GO
secondary: T16 - k16 = +0.134 [+0.070, +0.197]
secondary: T32 - k32 = +0.149 [+0.086, +0.214]
