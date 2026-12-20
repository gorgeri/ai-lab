# Pre-registration: "sleep" memory consolidation in Sprint Sim (2026-12-02)

Written before any API call for this experiment.

**Question.** Do agents that "sleep" between sprints, compressing all their retro lessons into a short set of rules, estimate better than agents that keep only the last 3 raw lessons?

**Setup.** Sprint Sim (lore-lab), 4 projects (mesos, springxd, titanium, appceleratorstudio), 10 sprints x 10 tickets, 5 lore agents (3 DeepSeek + 2 Qwen, team seed 1), no discussion. Available data: 4 projects x 10 sprints = 400 tickets. Late sprints 6-10 give 200 tickets.

**Variants.**
- M0 = S0: no memory. Reused from `runs/sprint-full-*`.
- M1 = S1: raw memory, the last 3 retro lessons. Reused from `runs/sprint-full-*`.
- M2 = S4 "sleep": after each retro, one call per agent rewrites ALL its lessons so far into at most 60 words of durable rules. Only that text is carried forward.
- M3 = S4p placebo: the words of all lessons so far, shuffled at random and cut to 60 words. Same source words and the same length cap, no meaning.

M2 and M3 are run fresh now. M0 and M1 are reused, so there is a time confound: an earlier run, the same models and seed. This is stated as a limitation.

**Metric.**
- Primary: team MAE in story points (median of the 5 members), the same as SPRINT-REPORT, on the late sprints 6-10.
- Also reported: |log2(team / truth)|.

**Primary comparison.** M2 against M1 on the late sprints.
- Cluster bootstrap over (project, sprint) clusters: 20 clusters, 10000 resamples, seed 1.
- 95% CI of MAE(M2) - MAE(M1).

**GO / NO-GO.**
- GO: the upper bound of the CI for M2 - M1 is below 0, AND the upper bound for M2 - M3 is below 0. Sleep beats raw memory, and the gain is not just the length cap.
- NO-GO: otherwise.
- If the CI for M2 - M1 is entirely above 0, sleep hurts.

**Power note.** The earlier S3-vs-S0 test had MDE 0.308 MAE with n=200. Effects smaller than about 0.3 points will likely read as NO-GO / inconclusive.

**Cost cap.** $4.00 for M2 and M3 together. The earlier runs cost about $0.22 per variant per project, so the estimate is about $1.9.

**Exploratory.**
- Per-project splits.
- Page decomposition.
- n_eff.
- Lesson lengths.
- Early sprints 1-5.
