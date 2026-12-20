# v3 extra statistics (2026-12-17, existing logs, 0 USD)

Errors e = log2(estimate/label). MAE = mean |e|. SA = 1 - MAE/MAE(T0), T0 = project median of earlier estimates.

Baselines on 450 tasks: MAE T0 0.734, T1 0.711 (SA of T1 3.1%)
DeepSeek B repeats: answer-1 MAE 0.654 (SA 10.9%), median-of-5 MAE 0.627 (SA 14.6%)
Sonnet B repeats: answer-1 MAE 0.635 (SA 13.5%), median-of-5 MAE 0.633 (SA 13.8%)

## Eq. 4 check: mean of m, observed vs predicted from b, sigma^2, rho

| set | m | b | sigma^2 | rho | obs MSE mean | pred MSE | obs D | pred D | limit b^2+rho*sigma^2 |
|---|---|---|---|---|---|---|---|---|---|
| DeepSeek B repeats | 5 | 0.209 | 0.864 | 0.872 | 0.819 | 0.819 | 0.089 | 0.088 | 0.797 |
| Sonnet B repeats | 5 | 0.227 | 0.736 | 0.955 | 0.761 | 0.761 | 0.027 | 0.026 | 0.755 |
| Seven models, one answer | 7 | 0.224 | 0.819 | 0.820 | 0.742 | 0.743 | 0.147 | 0.126 | 0.722 |

## Within-project correlations (equal project weight)

| set | pooled partial rho | within raw rho | within partial rho | within Spearman | project range partial |
|---|---|---|---|---|---|
| DeepSeek B repeats | 0.766 | 0.847 | 0.751 | 0.828 | 0.61-0.83 |
| Sonnet B repeats | 0.922 | 0.943 | 0.911 | 0.934 | 0.84-0.94 |
| Seven models, one answer | 0.717 | 0.801 | 0.689 | 0.769 | 0.57-0.74 |

## Seven models on 450 tasks: accuracy, SA, subsets

| estimator | MAE | SA vs T0 |
|---|---|---|
| Gemini | 0.589 | 19.7% |
| GPT | 0.623 | 15.1% |
| Sonnet | 0.635 | 13.5% |
| Llama | 0.646 | 12.0% |
| DeepSeek | 0.654 | 10.9% |
| Mistral | 0.719 | 1.9% |
| Qwen | 0.747 | -1.8% |
| median of 7 | 0.622 | 15.2% |
| T1 | 0.711 | 3.1% |
| T0 | 0.734 | 0.0% |

Median of 7 vs average single model (0.659): gain +0.037 (+5.6%), project-stratified 95% [+0.016, +0.058]
Median of 7 vs best model (Gemini): gain -0.033, [-0.082, +0.015]

| k models | subsets | mean MAE of median | min | max |
|---|---|---|---|---|
| 1 | 7 | 0.659 | 0.589 | 0.747 |
| 2 | 21 | 0.651 | 0.601 | 0.731 |
| 3 | 35 | 0.632 | 0.583 | 0.708 |
| 4 | 35 | 0.632 | 0.594 | 0.678 |
| 5 | 21 | 0.624 | 0.598 | 0.657 |
| 6 | 7 | 0.624 | 0.612 | 0.641 |
| 7 | 1 | 0.622 | 0.622 | 0.622 |

## Repeats of one model: MAE of the median of m answers (mean over subsets)

| model | m=1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| DeepSeek B repeats | 0.658 | 0.656 | 0.640 | 0.640 | 0.627 |
| Sonnet B repeats | 0.640 | 0.640 | 0.633 | 0.633 | 0.633 |

## Prompt changes (DeepSeek, 148 tasks with 5 answers in every arm): partial rho vs RU-T1.0

| arm | partial rho | diff vs RU-T1.0 | 95% CI (project-stratified task bootstrap, 500) |
|---|---|---|---|
| EN-T1.0 | 0.768 | -0.031 | [-0.074, +0.011] |
| RU-T0.3 | 0.893 | +0.094 | [+0.061, +0.131] |
| RU-T1.0 | 0.799 | — | — |
| RU-T1.0-P0.5 | 0.919 | +0.119 | [+0.059, +0.179] |
| RU-T1.0-P0.9 | 0.821 | +0.022 | [-0.011, +0.053] |
| RU-T1.5 | 0.738 | -0.061 | [-0.105, -0.023] |

## Eq. 4 out of sample (leave one project out)

| set | project | predicted MSE of mean | observed | predicted gain ceiling G_inf | rel. error |
|---|---|---|---|---|---|
| DeepSeek B repeats | DM | 1.235 | 1.236 | 10.1% | 0.1% |
| DeepSeek B repeats | DNN | 0.816 | 0.809 | 9.5% | 0.9% |
| DeepSeek B repeats | EVG | 0.446 | 0.391 | 8.8% | 14.1% |
| DeepSeek B repeats | MULE | 0.984 | 0.985 | 12.5% | 0.1% |
| DeepSeek B repeats | TIMOB | 0.944 | 0.964 | 13.4% | 2.1% |
| DeepSeek B repeats | TISTUD | 0.522 | 0.529 | 12.2% | 1.3% |
| DeepSeek B repeats | mean | | | | 3.1% |
| Sonnet B repeats | DM | 1.041 | 1.050 | 3.7% | 0.8% |
| Sonnet B repeats | DNN | 0.815 | 0.813 | 3.6% | 0.2% |
| Sonnet B repeats | EVG | 0.448 | 0.421 | 2.8% | 6.5% |
| Sonnet B repeats | MULE | 0.972 | 0.986 | 4.3% | 1.5% |
| Sonnet B repeats | TIMOB | 0.871 | 0.875 | 4.7% | 0.4% |
| Sonnet B repeats | TISTUD | 0.425 | 0.422 | 4.4% | 0.7% |
| Sonnet B repeats | mean | | | | 1.7% |
| Seven models, one answer | DM | 1.058 | 1.063 | 15.2% | 0.5% |
| Seven models, one answer | DNN | 0.799 | 0.783 | 13.6% | 2.0% |
| Seven models, one answer | EVG | 0.402 | 0.343 | 13.4% | 17.1% |
| Seven models, one answer | MULE | 0.929 | 0.949 | 17.3% | 2.1% |
| Seven models, one answer | TIMOB | 0.807 | 0.848 | 19.1% | 4.9% |
| Seven models, one answer | TISTUD | 0.462 | 0.463 | 18.0% | 0.3% |
| Seven models, one answer | mean | | | | 4.5% |

Gain ceiling G_inf = (1-rho)sigma^2/(b^2+sigma^2), gain at m = G_inf(1-1/m):
DeepSeek B repeats: G_inf 12.2%, at m=5 9.7%, observed MSE gain of the mean 9.7% (single-member MSE 0.908)
Sonnet B repeats: G_inf 4.2%, at m=5 3.4%, observed MSE gain of the mean 3.4% (single-member MSE 0.788)
Seven models, one answer: G_inf 17.0%, at m=7 14.5%, observed MSE gain of the mean 14.7% (single-member MSE 0.869)
