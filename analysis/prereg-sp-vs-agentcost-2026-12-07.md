# Pre-registration: do human story points predict measured agent cost? (2026-12-07)

Written before David rated any task. Closest prior work: arXiv 2604.22750 (SWE-bench difficulty buckets set by
annotators after the fact vs token cost); here the points are set blind, before seeing the run, by the person who
assigns the work (novelty-agent-cost-2026-12-07.md).

## Data
- 50 of David's own Claude Code agent tasks (data-raw/agent-runs.jsonl, 794 eligible distinct task texts, at least
  150 characters of task text and 2 turns). Sample: 10 random tasks from each fifth of output tokens, random.Random(11),
  order shuffled. Sheet data-raw/sp-sheet.md shows only the task text; the key file maps row number to the run.
- David rates each on 1, 2, 3, 5, 8, 13, 21 without looking at the runs. Rows left blank are dropped (count reported).

## Measures
- Target: log2(output tokens) of the run. Secondary targets: log2(turns), log2(wall time).
- Primary: Spearman rho between David's points and log2(output tokens); 95% interval by bootstrap over tasks,
  10,000 rounds, seed 1.
- Comparator (reported): the same Sonnet call as in the paper asked for points on the same 50 texts with no examples
  (neutral prompt); its rho with the same target.

## Decision
GO ("human points carry real information about agent cost") if rho >= 0.30 and the interval excludes zero.
Reported either way: rho next to the agent's own run-to-run noise (agent-cost-prelim-2026-12-07.md) and next to
r = 0.39, the best model self-estimate in arXiv 2604.22750 (not the same measure; context only).

## Script
analysis/sp_agentcost.py, written after the ratings come back.

## Addendum, 2026-12-07, before any model answer on these tasks
David asked to go on without waiting for his ratings. The comparator is run now on all 794 eligible agent tasks (the 50
sheet tasks included). Exploratory, no decision: Spearman of the model's points with log2(output tokens), log2(turns),
log2(wall time) on all 794, with the same bootstrap. The primary test (David's points) stays as written.
Prompt (Russian, like the paper; no examples): rate the task for a team of AI coding agents on 1, 2, 3, 5, 8, 13, 21;
answer "ОЦЕНКА: <number>". Task text = the sheet's cleaned text, first 900 characters.
