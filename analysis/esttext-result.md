# Result: estimation-time text vs final text (2026-12-07)

Rules: prereg-esttext-2026-12-07.md. Script: analysis/esttext_run.py. Logs: esttext-run.log (1400/1400 answers),
esttext-stats.log. Data: TAWOS MySQL dump Change_Log (figshare DOI 10.5522/04/21308124).

## Main result: H-B NO-GO, in the opposite direction
G = error(final text) - error(old text), label = final story points.

| sample | n | error old text | error final text | G |
|---|---|---|---|---|
| study | 400 | 0.671 | 0.615 | -0.056 [-0.108, -0.004] |
| replication | 300 | 0.710 | 0.670 | -0.040 [-0.097, +0.017] |

With the label the team set first, the two texts are equal (G +0.004 study, +0.013 replication; intervals over zero).
The bigger the text change, the more the final text helps (over 50% change: G -0.084 / -0.068).

Plain reading: text edits after planning and changes to the points go together. The final text fits the final points
and the first text fits the first points. Scoring the model on the final text against the final points, as the paper
does, is consistent; text drift does not explain the plateau.

## Data findings worth a line in the paper
- In the dump, Estimation_Date equals Creation_Date and Description_Changed_After_Estimation is 0 for every issue, so
  neither can be used; the estimation time has to be rebuilt from Change_Log.
- Points change after the first estimate on 22% (study) / 17% (other) of these tasks, by |log2(final/first)| 0.27 /
  0.21 on average. The "label" is itself a moving target, another source of the noise floor.
