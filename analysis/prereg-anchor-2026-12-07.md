# Pre-registration: place the task among its examples instead of naming a number (2026-12-07)

Written before any answer of this variant exists. Source: deep-research-ordering-2026-12-07.md, experiment 3.

## Why
The model orders tasks well (rank-conformal-result.md) and its error is limited by the order (oracle check). If the
model is asked only for the order, relative to the 8 examples it already sees, and the number is read from the team's
own labels, the answer may be closer to the team than a free number.

## Variant A (anchor placement)
Same 8 most recent labelled tasks of the project as in c1, but shown sorted by the team's points (ascending; ties in
their original order), with their points. Same title/description cuts as tawos.task_prompt. The model answers
"МЕСТО: k" = how many of the 8 examples are smaller than the new task (0-8). Estimate: with sorted labels L1..L8,
k = 0 -> L1, k = 8 -> L8, otherwise sqrt(L_k * L_(k+1)). Unparsed answer -> T1 (and counted).
Call: Sonnet, NEUTRAL system prompt, same flags as pairs_run.py.

## Data and comparison
Seed 3 (450 tasks, primary) and seed 2 (450, replication); comparator = the existing c1 answer on the same task
(free number, examples in time order). 900 new calls.

## Decision
Error = |log2(estimate / label)|, missing c1 answer = 2.0. D = error(c1) - error(A); paired bootstrap, 10,000 rounds,
seed 1. GO if on seed 3 D >= 0.03 with the interval above zero AND on seed 2 D > 0. Otherwise NO-GO.

## Reported, no decision
Ordering concordance (pairs 2+ steps apart, and any difference) of A vs c1; share of k = 0 and k = 8; parse failures.

## Script
analysis/anchor_run.py, written after this file.
