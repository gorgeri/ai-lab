# Error decomposition and correlation floor (2026-12-08, exploratory re-analysis of existing logs, 0 USD)

MSE in log2 units. Mean-of-5 MSE = individual MSE - diversity (Krogh-Vedelsby identity for the mean). Partial rho removes the shared term -log2(label) by regressing each error on log2(label).

## DeepSeek v4.1 Flash (eval-20261202-180921.jsonl), 450 tasks
| condition | indiv. MSE | diversity | mean-of-5 MSE | diversity share | median-of-5 abs err | mean rho | partial rho (label removed) |
|---|---|---|---|---|---|---|---|
| B repeats | 0.908 | 0.089 | 0.819 | 9.8% | 0.627 | 0.872 | 0.766 |
| N neutral text | 0.922 | 0.089 | 0.834 | 9.6% | 0.630 | 0.874 | 0.778 |
| P personas | 0.967 | 0.098 | 0.869 | 10.1% | 0.673 | 0.862 | 0.745 |

Floor: rho(T0, T1) = 0.777; rho(answer1, T1) = 0.556; rho(answer1, answer2) = 0.874; partial given label: T0-T1 0.661, answer1-answer2 0.772
Independent raters scored against one noisy label (label sd 0.266 from 0.30 twin disagreement): expected rho = sL^2/var(e) = 0.083 at the observed error variance 0.855; 0.5 if rater noise equals label noise
median of 5 vs answer 1: gain +0.027 (+4.1%); task bootstrap [-0.004, +0.059]; project-stratified [-0.004, +0.058]
median of answers 2-5 vs answer 1: gain +0.012 (+1.8%); task bootstrap [-0.023, +0.049]; project-stratified [-0.023, +0.047]

| project | tasks | median-of-5 B abs err | T1 abs err | rho B repeats | partial rho |
|---|---|---|---|---|---|
| DM | 75 | 0.854 | 0.943 | 0.872 | 0.764 |
| DNN | 75 | 0.597 | 0.634 | 0.861 | 0.794 |
| EVG | 75 | 0.430 | 0.438 | 0.698 | 0.614 |
| MULE | 75 | 0.690 | 0.987 | 0.878 | 0.754 |
| TIMOB | 75 | 0.697 | 0.830 | 0.891 | 0.746 |
| TISTUD | 75 | 0.494 | 0.436 | 0.881 | 0.833 |

## Claude Sonnet 5.5 (sonnet-20261203.jsonl), 450 tasks
| condition | indiv. MSE | diversity | mean-of-5 MSE | diversity share | median-of-5 abs err | mean rho | partial rho (label removed) |
|---|---|---|---|---|---|---|---|
| B repeats | 0.788 | 0.027 | 0.761 | 3.4% | 0.633 | 0.955 | 0.922 |
| N neutral text | 0.790 | 0.028 | 0.762 | 3.5% | 0.627 | 0.953 | 0.920 |
| P personas | 0.834 | 0.049 | 0.785 | 5.9% | 0.646 | 0.914 | 0.850 |

Floor: rho(T0, T1) = 0.777; rho(answer1, T1) = 0.595; rho(answer1, answer2) = 0.953; partial given label: T0-T1 0.661, answer1-answer2 0.919
Independent raters scored against one noisy label (label sd 0.266 from 0.30 twin disagreement): expected rho = sL^2/var(e) = 0.095 at the observed error variance 0.747; 0.5 if rater noise equals label noise
median of 5 vs answer 1: gain +0.002 (+0.4%); task bootstrap [-0.016, +0.020]; project-stratified [-0.016, +0.020]
median of answers 2-5 vs answer 1: gain +0.001 (+0.2%); task bootstrap [-0.020, +0.022]; project-stratified [-0.020, +0.022]

| project | tasks | median-of-5 B abs err | T1 abs err | rho B repeats | partial rho |
|---|---|---|---|---|---|
| DM | 75 | 0.771 | 0.943 | 0.965 | 0.942 |
| DNN | 75 | 0.638 | 0.634 | 0.952 | 0.927 |
| EVG | 75 | 0.424 | 0.438 | 0.865 | 0.842 |
| MULE | 75 | 0.777 | 0.987 | 0.971 | 0.916 |
| TIMOB | 75 | 0.758 | 0.830 | 0.958 | 0.916 |
| TISTUD | 75 | 0.427 | 0.436 | 0.946 | 0.921 |

API-equivalent cost of all answers in this log: 69.08 USD

## Seven model families, one answer each, 450 tasks answered by all
mean rho 0.820 (range 0.781-0.887); mean partial rho given label 0.717 (range 0.669-0.808)
decomposition: individual MSE 0.889, diversity 0.147 (16.6%), mean-of-7 MSE 0.742
| | DeepSeek v4.1 Flash | Claude Sonnet 5.5 | GPT-6.1 Terra | Llama 4 Maverick | Mistral Large | Qwen3 Coder | Gemini 3.8 Flash |
|---|---|---|---|---|---|---|---|
| DeepSeek v4.1 Flash | 1.00 | 0.83 | 0.80 | 0.78 | 0.87 | 0.83 | 0.80 |
| Claude Sonnet 5.5 | 0.83 | 1.00 | 0.86 | 0.79 | 0.84 | 0.83 | 0.85 |
| GPT-6.1 Terra | 0.80 | 0.86 | 1.00 | 0.81 | 0.80 | 0.79 | 0.87 |
| Llama 4 Maverick | 0.78 | 0.79 | 0.81 | 1.00 | 0.81 | 0.78 | 0.82 |
| Mistral Large | 0.87 | 0.84 | 0.80 | 0.81 | 1.00 | 0.89 | 0.79 |
| Qwen3 Coder | 0.83 | 0.83 | 0.79 | 0.78 | 0.89 | 1.00 | 0.78 |
| Gemini 3.8 Flash | 0.80 | 0.85 | 0.87 | 0.82 | 0.79 | 0.78 | 1.00 |
figure: analysis/fig/crossfamily-heatmap.png
DeepSeek: partial rho repeats - partial rho(T0,T1) = +0.105 [+0.043, +0.171] (1000 task bootstrap, seed 1)
Sonnet: partial rho repeats - partial rho(T0,T1) = +0.261 [+0.205, +0.321] (1000 task bootstrap, seed 1)
