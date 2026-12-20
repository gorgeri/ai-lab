# Pre-registration: is the model more consistent than the team on near-identical tasks? (2026-12-07)

Written before any model call of this run. Ideas 2, 3, 6 of next-steps-2026-12-07.md.

## Data
- Pairs: near-identical tasks from round2-r135-result.md R1 code (TF-IDF cosine >= 0.80, greedy, each task in at most one
  pair, partner searched among the 500 earlier tasks). Study set: the 6 study projects (321 pairs). Replication set: the
  17 other TAWOS projects (149 pairs). Both sets were used for R1 (labels only); no model answers exist for them.
- Model: Claude Sonnet via `claude -p`, same neutral system prompt and prompt template as c1. Each pair task gets the 8
  most recent earlier tasks with points as examples, WITH ITS TWIN REMOVED (so the model cannot copy the twin's label).
  ~940 calls, about 0.5% of the weekly subscription limit.
- Team disagreement d = |log2(sp_i / sp_j)|. Model disagreement m = |log2(est_i / est_j)|. T1 disagreement t = same for
  T1 (median of the same 8 examples). Pairs with a missing model answer are dropped and counted.

## Primary (H-A): the model is more consistent than the team, and not by ignoring the task
On the study set: Delta = mean(d) - mean(m) >= 0.05 with 95% paired bootstrap interval (pairs, 10,000 rounds, seed 1)
above zero, AND the model's mean error against the team labels on these tasks is lower than T1's (same bootstrap,
interval above zero). Replication set: the same two conditions must hold with intervals above zero.
GO only if both sets pass.

## Secondary (reported, no decision)
- Second-human baseline: mean d (the twin's label used as an estimate) next to the model's mean error. Shows how far the
  model is from a second human estimate of nearly the same work.
- Idea 6 / label audit: among pairs with d >= 1 (team estimates differ two times or more), the share where the model's two
  answers agree within 0.5 log2; and in those pairs, which team label the model sides with (closer label), against the
  share expected by chance (50%).
- t (T1 disagreement) next to m.

## Script
analysis/pairs_run.py (resumable; `--stats` for the numbers), written after this file.
