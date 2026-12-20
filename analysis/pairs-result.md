# Result: is the model more consistent than the team on near-identical tasks? (2026-12-07) -> NO-GO
Prereg: prereg-pairs-2026-12-07.md. Script: pairs_run.py. Run: pairs-run.log (940/940 answers). Stats: pairs-stats.log.

| set | pairs | team disagreement d | model m | T1 t | d - m | model error | T1 error | twin label as estimate |
|---|---|---|---|---|---|---|---|---|
| study (6 projects) | 321 | 0.321 | 0.280 | 0.302 | +0.040 [-0.037, +0.115] | 0.545 | 0.698 | 0.321 |
| replication (17 projects) | 149 | 0.373 | 0.453 | 0.415 | -0.080 [-0.204, +0.046] | 0.532 | 0.717 | 0.373 |

H-A NO-GO: the model is not more consistent than the team (on the replication set it is even less consistent). Its
accuracy advantage over T1 replicates on both sets (+0.15, +0.19, intervals above zero), as everywhere else.

Audit (idea 6): of pairs where the team differs two times or more, the model agrees with itself on 31/49 (study) and
12/29 (replication), and sides with the later label 71% / 42%: no consistent direction, no usable label audit.

## Reading (after the run)
- The strongest number is the second-human baseline: the label of a near-identical earlier ticket predicts the team's
  estimate with error 0.32-0.37, the model (which did not see the twin) 0.53-0.55. A human judgement of nearly the same
  work is far closer than the model. This agrees with the corrected noise floor (at least two thirds of the error is
  removable) and says where the missing information is: in the team's own past decisions on similar work.
- Practical lead (exploratory, not registered): when a near-identical earlier ticket exists, reuse its points. Coverage
  is small (about 5% of sampled tasks have a partner at cosine >= 0.80), so the overall gain would be small.
