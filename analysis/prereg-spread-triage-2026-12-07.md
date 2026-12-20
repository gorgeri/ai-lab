# Pre-registration: does agent disagreement flag risky tasks? (2026-12-07)

Written before any spread number was computed. $0: existing answers only, no new model calls.

## Why
Groups of agents are not more accurate than one agent (errors correlate 0.83-0.96). A group can still be useful if the
amount it disagrees tells us which tasks to trust. This differs from the failed H2 (fable-h1h4-result.md): H2 used the
range ONE answer states; here we use the spread BETWEEN several answers. Practical reading: estimate the low-spread half
automatically, send the high-spread half to the team's planning poker.

## Measures
- Panel: several answers for the same task. Spread s = population standard deviation of log2(estimate) over the panel's
  parsed answers (a task needs at least 3 parsed answers, else it is dropped and the count is reported).
- Group estimate: median of the panel's parsed answers. Error: |log2(group / team estimate)|.
- Split: sort tasks by s; ties broken by a seeded shuffle (random.Random(1)) before a stable sort. Low half = first
  floor(n/2) tasks, high half = the rest.
- D = mean error(high half) - mean error(low half). 95% interval: bootstrap over tasks, 10,000 rounds, seed 1, the
  split recomputed inside each round (same tie-break shuffle).

## Data
- Discovery (seed-1 sample, 450 tasks), reported, no decision: DeepSeek B (5 repeats), Sonnet B, Sonnet P (personas).
- Confirmation (fresh seed-2 sample, 450 tasks, no overlap with seed 1): panel of six Claude answers that already exist:
  c1, c3 (confirm-20261205.jsonl), k16, k32, opus, haiku (round2-20261205.jsonl).

## Decision (confirmation panel only)
GO only if all three hold:
1. D >= 0.10 log2 and the 95% interval excludes zero.
2. Not just task size: within-value control. Group tasks by the panel median rounded to the project scale value; inside
   every group with at least 20 tasks, split by s at the group median the same way; the task-weighted mean of the
   per-group D is > 0 and its bootstrap interval (groups resampled within, seed 1) excludes zero.
3. Beats a no-model risk score: the same split by r = |log2(group / T1)| (distance from the recent typical size) gives a
   smaller D than spread does (report both D values; rule: point estimate of D_spread > D_r).
Otherwise NO-GO. If 1 holds and 2 fails: "spread is only a proxy for task size", NO-GO.

## Secondary (reported, no decision)
- Spearman correlation between s and error.
- Error of the low-spread half next to T1 and to a single agent (c1) on the same tasks.
- Share of tasks with s = 0 (all answers equal), and their error.
- Risk-coverage table: error of the trusted set at coverage 25/50/75/100%.

## Script
analysis/spread_triage.py, written after this file.

## Addendum, 2026-12-07, written after the seed-1/seed-2 run above and before any seed-3 number was computed
Result of the main test: NO-GO (spread-triage-result.md). Side observation, not registered as primary: the no-model
score r = |log2(estimate / T1)| split errors in all four panels (D_r +0.14 to +0.19). New claim, tested once on the
untouched third sample (seed 3, r4confirm-20261205.jsonl, tasks rebuilt with the code of r4confirm_run.py):
- Estimate = c1 (single Sonnet answer, 8 recent examples); T1 = median of the same 8 labels; r = |log2(c1 / T1)|.
- Same split, D_r, bootstrap and within-value control (groups = c1 value) as above.
- GO if D_r >= 0.10 with the 95% interval excluding zero AND the within-value D_r > 0 with its interval excluding zero.
- Secondary: the same for k16.
Plain reading if GO: "when the model departs from the team's usual size, check that estimate by hand".
