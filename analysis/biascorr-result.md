# Result: running bias correction from the model's recent errors (2026-12-07) -> NO-GO
Prereg: prereg-biascorr-2026-12-07.md. Script: biascorr.py. Output: biascorr-run.log. $0.

- 1,350 tasks (3 disjoint samples), Sonnet c1 setup. Raw error 0.619.
- Primary (K = 10, full correction): 0.638, gain -0.019 [-0.040, +0.003]; worse on every seed -> NO-GO.
- Lag-1 autocorrelation of signed errors per project: -0.13 to +0.08. The model's errors on a team carry no run-to-run
  pattern, so the recent past says nothing about the next error; a correction only adds noise (K = 5 is clearly worse,
  -0.055; K = 20 and half correction ~0).
- Reading: the weather-forecast transfer fails because there is no persistent per-team bias left to remove: the 8 recent
  examples already set the level. This also argues against idea 9 (team scale drift) as a large error source.
