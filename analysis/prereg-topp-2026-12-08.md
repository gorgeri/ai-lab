# Pre-registration: top-p (2026-12-08)

Written before any model call of this run. Extends prereg-lang-temp-2026-12-08.md (same tasks, model, condition,
measures and script, analysis/langtemp_run.py). Suggested by the supervisor's reviewer report (limitation 2: temperature and top-p).

**Arms.** Original prompt, temperature 1.0, nucleus sampling top_p = 0.5 and top_p = 0.9. Reference: RU-T1.0 (top_p not
set, provider default 1.0), already collected.

**Decision rule (H-P).** "top-p buys independence" if, for either value, the partial rho is below 0.661 and the
median-of-5 error is not worse than RU-T1.0 by >= 0.03 with a 95% interval excluding 0. Otherwise NO-GO. Budget cap 1.00 USD.
