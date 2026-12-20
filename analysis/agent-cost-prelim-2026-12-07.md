# Agent cost from David's own agent runs: first look (2026-12-07, $0, descriptive, not pre-registered)

## Data
- analysis/agent_runs_extract.py -> data-raw/agent-runs.jsonl (local only, prompts are private).
- Source: Claude Code subagent transcripts (~/.claude/projects/*/*/subagents/**), 2026-11 and 2026-12.
  Hermes office logs are too small (10 kanban tasks, 8 sessions), not used.
- 1457 runs; minus arena pointer-only briefs and duplicate copies of the same run: 866 runs, 827 distinct task texts.
- Measured per run: output tokens, total input tokens, assistant turns, tool calls, tool errors, wall time, model.
- Spread is wide: output tokens p10 ~3.8k, median ~22k, p90 ~83k; wall time p10 26 s, median 144 s, p90 17 min.

## Run-to-run noise (same task text run more than once, 23 tasks, mostly 3 runs each)
| target | rerun noise, mean |log2 ratio| per task | median | spread of all tasks around the median |
|---|---|---|---|
| output tokens | 0.83 | 0.52 | 1.91 |
| assistant turns | 0.74 | 0.48 | 1.38 |
| wall time | 1.01 | 0.68 | 1.89 |
- For comparison, TAWOS human labels on near-identical tickets differ by 0.32-0.37 (pairs-result.md) against a
  spread of about 0.7 (T1 error). Agent cost labels are noisier per task than human story points, but the range of
  tasks is wider, so the share of variance that is noise is similar in size. n = 23 rerun tasks: treat as a first look.
- Fits arXiv 2604.22750 (up to 30x token difference between runs of the same SWE-bench task).

## Novelty (novelty-agent-cost-2026-12-07.md)
Predicting agent cost from the text, probe runs and routing are all done. Open and narrow: do human story points set
before the work predict measured agent cost, and how does agent run-to-run noise compare with human label noise.
The second part is answered above at $0. The first needs David to give blind story points to a sample of these tasks.

## Model points vs measured agent cost (2026-12-07, exploratory addendum of prereg-sp-vs-agentcost)
sp_agentcost.py, sp-agentcost-stats.log. Sonnet gave points (1-21) to 789 of 794 of David's agent tasks, no examples.
- Spearman with log2(output tokens) +0.481 [+0.417, +0.538]; turns +0.454; wall time +0.513.
- Text length alone: +0.520 with output tokens. Model points follow length (Spearman 0.60 with it).
- Post-hoc: partial Spearman of model points with output tokens, controlling for text length: +0.176.
Plain reading: the model's sense of task size carries a little information about the agent's real cost beyond
"longer brief = more work", but most of what it captures is length. Same order as arXiv 2604.22750 (r up to 0.39).
David's blind points still pending (primary test).
