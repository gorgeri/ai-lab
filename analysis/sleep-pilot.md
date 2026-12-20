# Sleep experiment: result (2026-12-02)

Tickets answered by all 4 variants: 400; late sprints 6-10: 200.

| Variant | MAE late | log2 err late | MAE all |
|---|---|---|---|
| M0 no memory | 1.750 | 0.623 | 1.865 |
| M1 raw last-3 | 1.615 | 0.610 | 1.750 |
| M2 sleep | 1.730 | 0.635 | 1.823 |
| M3 placebo | 1.785 | 0.635 | 1.900 |

## Pre-registered comparisons (late sprints, MAE, cluster bootstrap over project x sprint)

- M2 sleep - M1 raw last-3: +0.115 [-0.065, +0.285], clusters 20
- M2 sleep - M3 placebo: -0.055 [-0.260, +0.160], clusters 20
- M1 raw last-3 - M0 no memory: -0.135 [-0.380, +0.100], clusters 20

**Verdict (mechanical):** NO-GO.

## Exploratory

- log2 metric, M2 - M1: +0.025 [-0.020, +0.069]
- M0 no memory: mean error correlation 0.77, n_eff 1.23 of 5
- M1 raw last-3: mean error correlation 0.65, n_eff 1.39 of 5
- M2 sleep: mean error correlation 0.68, n_eff 1.35 of 5
- M3 placebo: mean error correlation 0.72, n_eff 1.29 of 5
- mesos: M1 1.14, M2 1.18, M3 1.10
- springxd: M1 1.52, M2 1.66, M3 1.66
- titanium: M1 2.34, M2 2.32, M3 2.48
- appceleratorstudio: M1 1.46, M2 1.76, M3 1.90

Limitations: M0/M1 reused from an earlier run (time confound); 4 projects, one team seed; MDE about 0.3 MAE at n=200, so small effects read as NO-GO.

## Notes

- **Preregistration.** `analysis/prereg-sleep-2026-12-02.md` was written at 21:30:09. The run started at 21:30:30 (`lore-lab/runs/sleep-start.txt`).
- **Cost.** M2 + M3 on 4 projects: $0.368 + $0.385 + $0.419 + $0.399 = $1.57 (cap $4.00).
- **In plain words.** Sleep (compressing lessons into rules) did not beat the raw last 3 lessons. If anything it is worse: +0.115 MAE, with a CI from −0.065 to +0.285. It also did not beat the placebo of shuffled words.
- **Exploratory.** Memory of any kind lowers the error correlation from 0.77 to 0.65–0.72, which means slightly more independent voices: 1.23 → 1.35–1.39 of 5. This was not pre-registered and needs its own test.
- **This is the full planned data, not a pilot.** It covers 200 late tickets. It is still underpowered for effects below about 0.3 MAE.
