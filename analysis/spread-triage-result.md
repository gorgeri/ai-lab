# Result: does agent disagreement flag risky tasks? (2026-12-07)

Prereg: prereg-spread-triage-2026-12-07.md (main test + addendum). Script: spread_triage.py. Full output: spread-triage-run.log. Cost $0.

## Main test: spread between answers -> NO-GO
| panel | sample | D (high - low spread half) | within-value D |
|---|---|---|---|
| DeepSeek, 5 repeats | seed 1 (discovery) | +0.205 [+0.079, +0.330] | +0.213 [+0.074, +0.309] |
| Sonnet, 5 repeats | seed 1 (discovery) | +0.045 [-0.085, +0.144] | +0.029 |
| Sonnet, 5 personas | seed 1 (discovery) | +0.085 [-0.012, +0.219] | +0.084 |
| six Claude answers (c1, c3, k16, k32, Opus, Haiku) | seed 2 (decision) | -0.000 [-0.108, +0.114] | +0.013 [-0.099, +0.112] |

Decision on seed 2: rules 1, 2, 3 all FAIL -> NO-GO.

## Addendum: distance from the usual size (r = |log2(estimate / T1)|) -> NO-GO
Seen in all four panels above (D_r +0.14 to +0.19), so registered and tested once on the untouched seed 3:
c1 D_r = +0.085 [-0.034, +0.207], within-value +0.044 [-0.058, +0.170] -> NO-GO (k16: +0.058, same picture).

## Reading (written after the runs)
- Claude's answers are too alike to carry a risk signal: in Sonnet's five repeats all five answers are equal on 77% of
  tasks, and when they do differ the difference does not tell which tasks are wrong. Even six different Claude setups
  (two example strategies, 8/16/32 examples, three model sizes) disagree in a way unrelated to error.
- DeepSeek's spread does carry a signal on seed 1 (low half 0.52 vs high half 0.73, also inside each size group). It was
  not tested on a fresh sample, so it stays a lead, not a finding: a less "certain" model may give more useful doubt.
- Distance from T1 looked stable on four panels but shrank to +0.085 on a fresh sample: the four panels shared tasks
  (seed 1 three times), so they were not four independent checks. Lesson for the paper: repeats on the same tasks
  overstate how stable a pattern is.
- Together with the earlier failures, the system has neither a way to get more accurate as a group nor a reliable signal
  of its own errors. The remaining explanation with evidence is the label ceiling (R1: the team disagrees with itself by
  ~0.30 log2 on near-identical tasks).
