# Result: prompt language, temperature and top-p (2026-12-08)

Preregs: prereg-lang-temp-2026-12-08.md, prereg-topp-2026-12-08.md. DeepSeek v4.1 Flash, condition B, 150 seed-1 tasks (25 per project).

| arm | answered | mean rho | partial rho | diversity share | median-of-5 abs err |
|---|---|---|---|---|---|
| RU-T1.0 | 750/750 | 0.889 | 0.794 | 8.8% | 0.643 |
| EN-T1.0 | 750/750 | 0.867 | 0.768 | 10.0% | 0.722 |
| RU-T0.3 | 750/750 | 0.943 | 0.890 | 4.6% | 0.653 |
| RU-T1.5 | 750/750 | 0.853 | 0.733 | 11.5% | 0.710 |
| RU-T1.0-P0.5 | 749/750 | 0.957 | 0.917 | 3.4% | 0.665 |
| RU-T1.0-P0.9 | 749/750 | 0.904 | 0.820 | 7.5% | 0.643 |
EN - RU error +0.079 [+0.011, +0.148]; partial rho diff -0.027
H-L: prompt language matters
T1.5 - T1.0 error +0.067 [+0.005, +0.131]; partial rho T1.5 0.733
H-T: NO-GO
RU-T1.0-P0.5 - RU-T1.0 error +0.022 [-0.022, +0.068]; partial rho 0.917
RU-T1.0-P0.9 - RU-T1.0 error -0.000 [-0.047, +0.048]; partial rho 0.820
H-P: NO-GO

Reading: language barely moves correlation but the English prompt is less accurate. Temperature and top-p trade correlation against accuracy: lower top-p or temperature makes answers more alike (top_p 0.5: partial rho 0.92), T1.5 makes them less alike and less accurate. H-L: language matters for accuracy; H-T NO-GO; H-P NO-GO.
