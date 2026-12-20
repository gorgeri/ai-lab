# Pre-registration: prompt language and temperature (2026-12-08)

Written before any model call of this run. Answers review findings M1 and m5 (analysis/fable-review-nt2027.md).

**Data.** Seed-1 tasks (tawos.build_tasks(P, 6, 75, 1)), first 25 tasks of each of the six projects: 150 tasks.
**Model.** DeepSeek v4.1 Flash (client default), no system prompt, condition B (five answers, same prompt), max_tokens 250.
**Arms.**
- RU-T1.0: original Russian prompt, temperature 1.0 (answers come from the cache of the main run, eval-20261202-180921).
- EN-T1.0: the same prompt translated into English, answer keyword "ESTIMATE:", temperature 1.0.
- RU-T0.3 and RU-T1.5: original Russian prompt at temperature 0.3 and 1.5.

**Measures** (analysis/decomp.py definitions): mean pairwise rho of signed log2 errors; partial rho given log2(label);
diversity share of individual MSE; median-of-5 absolute log2 error. Paired bootstrap over tasks, 10,000 rounds, seed 1.

**Decision rules.**
- H-L (language): "prompt language matters" if |partial rho EN - partial rho RU| >= 0.10, or the median-of-5 error
  difference EN - RU has a 95% interval excluding 0 with |D| >= 0.03. Otherwise: "no material language effect".
- H-T (temperature): "temperature buys independence" if partial rho at T=1.5 < 0.661 (the partial rho of the two
  model-free medians T0, T1 on the 450 seed-1 tasks) and its median-of-5 error is not worse than RU-T1.0 by >= 0.03
  with interval excluding 0. Otherwise: NO-GO. T=0.3 is reported descriptively.
- Missing answers: excluded from rho; counted as 2.0 in the error. Budget cap 1.50 USD.
