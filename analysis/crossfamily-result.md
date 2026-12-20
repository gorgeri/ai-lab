# Cross-family error correlation: result (2026-12-08)

Prereg: prereg-crossfamily-2026-12-08.md (with amendment for Gemini reasoning). Script: crossfamily_run.py.
Answers: lore-generator/runs/crossfamily-20261208.jsonl, 450 tasks x 5 new models, all answered. Cost about 2.2 USD.
Full output: crossfamily-stats.log.

| model | error |
|---|---|
| gemini-3.8-flash (low reasoning) | 0.589 |
| gpt-6.1-terra | 0.623 |
| claude-sonnet-5.5 | 0.635 |
| llama-4-maverick | 0.646 |
| deepseek-v4.1-flash | 0.654 |
| mistral-large-2512 | 0.719 |
| qwen3-coder | 0.747 |

Pairwise rho of signed errors 0.78-0.89, mean 0.82 (new-model pairs 0.82, new only 0.81, DeepSeek-Sonnet 0.83);
n_eff = 1.18 of 7.

- **H-X1 (mean rho < 0.75): NO-GO.**
- **H-X2 (7-family median vs Sonnet, D >= 0.03, CI > 0): NO-GO.** D = +0.013 [-0.021, +0.045]; median 0.622.

Models from five more developers make largely the same errors. Gemini's lower error is a single exploratory
observation (it also used reasoning) and is not a pre-registered result.
