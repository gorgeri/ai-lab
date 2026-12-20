# Pre-registration: leader vs median (2026-12-02)

Written before any API call for this experiment.

**Question.** Does a "leader" agent that reads the 5 answers of the team and gives one final estimate beat the plain median of those 5 answers?

**Data.** The same 450 TAWOS tasks (6 projects x 75, seed 1) and the saved answers in `lore-generator/runs/eval-20261202-180921.jsonl`. Agents are not asked again.

**Variants.**
- LB: the leader reads the 5 answers of variant B (the same model asked 5 times, no lore).
- LL: the leader reads the 5 answers of variant Л (5 lore agents).
- Leader: model deepseek/deepseek-v4.1-flash, no lore, temperature 1.0, one call per task per variant, the same task prompt with the 8 examples, plus the 5 answers (estimate + first 200 characters of each answer text).

**Metric.** Error |log2(estimate / real)|. A missing number counts as 2.0, the same as in the main run.

**Primary comparison.** LB against the B median. The gain is the share by which the mean error goes down. The 95% bootstrap interval uses 10000 resamples over tasks (`lore/stats.compare`, seed 1).
- GO: the lower bound of the interval is above 0. The leader is reliably better.
- NO-GO: the lower bound is 0 or below.

**Secondary.**
- LL against the Л median.
- LL against LB.

**Guards.**
- At least 97% of the leader answers are parsed; otherwise the result is unreliable.
- Cost cap: $2.00.

**Exploratory.** Anything else, for example the correlation of errors or a split by project.
