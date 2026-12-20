# Label-structure check for the "1.1 independent voices" claim (2026-12-02, exploratory, $0)

**Data.** 450 TAWOS tasks, variant B (the same model asked 5 times). Signed error log2(estimate / real).

| Pair | Mean correlation of errors |
|---|---|
| agent – agent | 0.872 |
| agent – calculator T1 (median of the 8 prompt examples, no model) | 0.577 |
| agent – calculator T0 (project median, no model) | 0.540 |
| T0 – T1 | 0.777 |
| agent error – (−log2 real) | 0.673 |

**Reading.** A large part of the shared error is task and label structure. Every estimator, including one with no model, regresses toward the typical size: it overestimates small tickets and underestimates big ones. The agents share more than that (0.87 against 0.58), so the model adds dependence of its own. n_eff ≈ 1.1 overstates the dependence caused by the model alone.

**What this does not do.** It is not a real noise ceiling: there are no second human labels. Suggested by the llm-council Contrarian (`council-transcripts/research-direction-2026-12-02.md`).
