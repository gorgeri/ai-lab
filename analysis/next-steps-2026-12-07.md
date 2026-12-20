# Next steps after the professor meeting (2026-12-07)

Everything David asked for on 2026-12-07 (chat + voice call), in one place. Status is updated as work lands.

## Where the work stands
- Professor (meeting 2026-12-07): the negative result is fine; ideally the paper ALSO has a way out. He will review the
  EN + UA drafts (paper/draft.pdf, paper/draft.uk.pdf, sent to David 2026-12-07).
- Settled negatives (all pre-registered, see analysis/*-result.md): groups, personas, debate, leader, diverse examples,
  stacking, similar examples, 16 examples, bigger model, stated range, spread between agents, distance from T1.
- Label noise from near-duplicates is at most ~28% of the model's squared error, so at least two thirds is removable.
- Stable positive: the model is 11-17% more accurate than no-model calculations, because it reads the text.

## David's goal
Come back with a result that is a solution, not only another negative. Ideas must be new: not already tested in
published work.

## Hypotheses on the table
From plateau-hypotheses-lit-2026-12-07.md (methods known in literature, new only as applied here):
1. Model orders tasks within a project correctly (ranking, not absolute points). $0.
2. Model is more consistent than the team on near-identical tasks. Needs model answers on pair tasks (~940 calls).
3. Model as an auditor of inconsistent team labels. Same data as 2.
4. Conformal intervals instead of the model's own range; learning-to-defer rule. $0.
5. DeepSeek spread as a risk signal on fresh tasks (~2250 cheap calls).

New ideas from our own data (novelty being checked -> novelty-check-2026-12-07.md):
6. Shared-failure tasks = inconsistent labels: tasks all models fail on are the ones the team labels inconsistently.
7. Adversary agent that predicts the first agent's error (independence by construction, not by personas).
8. Question-asking agent: the information the model says it lacks predicts its error (new risk signal).
9. Team scale drift: points-per-work changes over time; a time correction reduces error.

## David's idea: transfer a method from another field
Take a method that works in another field and move it into story-point estimation. Sources to mine:
- Forecasting / superforecasting (aggregation with extremizing, track records of forecasters).
- Medicine: inter-rater reliability and adjudication of disagreeing diagnoses (label audit, idea 3).
- Psychometrics: comparative judgment (pairwise "which is bigger", Bradley-Terry), item response theory
  (task "difficulty" and rater "severity" estimated together: could separate team bias from task size).
- Crowdsourcing: Dawid-Skene models of annotator reliability (estimate the true label from noisy raters).
- Weather / climate ensembles: multi-model ensembles with bias correction per model.
Item response theory and Dawid-Skene are the most promising: both are built exactly for "noisy raters + hidden truth".

## Agent scaling laws (David's question)
Yes, there is published work. Chen et al. 2024, "Are More LLM Calls All You Need? Towards Scaling Laws of Compound
Inference Systems", arXiv:2403.02419 (verified on the arXiv API): more calls with voting is not monotone; it helps on
easy questions and can hurt on hard ones. Already cited in the paper: Li et al. 2024 "More Agents Is All You Need"
(gains grow with agents on reasoning tasks) and Kim et al. 2025 "Correlated Errors in LLMs" (models share errors).
Our result fits Chen et al. and Kim et al.: with errors correlated 0.87-0.96, more agents cannot help.

## Tools / access David asked about
- Google Scholar: no API; open through Chrome (Claude in Chrome) when needed. Check what is behind paywalls.
- Find out which paid subscriptions would give better data/search (David is willing to buy). Report options with price;
  David buys himself.
- Paper sources are in Zotero (paper/references.bib).

## Order of work
1. Near-duplicate pairs run (ideas 2, 3, 6) -> prereg-pairs-2026-12-07.md.
2. Novelty check result -> pick 1-2 NEW ideas, prereg, test at $0 where possible.
3. Item response theory / Dawid-Skene transfer (idea from another field) on existing labels, $0.
4. Add any confirmed result to both paper versions, rebuild, send to David.

## Novelty check result (novelty-check-2026-12-07.md)
Ideas 6-9 are all PARTLY DONE: the general method exists, never applied to story points. Top by value/cost:
1. Idea 6 (shared failures = inconsistent labels), $0, closest: Nahum et al. 2024 arXiv:2410.18889 (LLM ensemble flags label
   errors in NLP), Filter-INC DOI 10.1109/apsec.2016.035 (inconsistent labels in effort data, no LLM). Runs on the pairs data.
2. NEW B: score the model against the ticket text as it was at estimation time (Pasuksmit et al. 2022,
   DOI 10.1007/s10664-022-10192-9: ~10% of items get points raised 58-100% after planning). Needs a change-history
   download -> ask David first.
3. NEW A: correct each estimate by the model's recent errors on the same team (weather-forecast bias correction), $0.
IRT / Dawid-Skene transfer (David's other-field idea) was not covered by this check.

## Results 2026-12-07 evening
- Spread triage NO-GO (spread-triage-result.md); bias correction NO-GO (biascorr-result.md); pairs consistency NO-GO
  (pairs-result.md). Twin label beats the model 0.32 vs 0.54 on near-identical tasks.
- Open, needs David: idea "estimate against the ticket text at estimation time" (change-history download).

## Ideas from a second conversation (2026-12-07, 18:13, colleague who teaches at a university)
- Negative result is publishable as is (e.g. a Ukrainian conference proceedings).
- Point raised: a fully accurate estimate means already knowing how to solve the task; estimation is a decision under
  uncertainty, so a ceiling is expected.
- David's real use case: estimates are control numbers for a top-level "CEO" agent that assigns work to other agents
  (which model, how much budget). The agents finish tasks faster than they estimate them.
- New direction that follows (not yet checked for novelty): predict the AGENT's own execution cost (tokens, steps,
  wall time, pass/fail) from the task text, with ground truth taken from the agent office's own run logs. Labels are
  measured, not human judgements, so the label noise that caps the TAWOS work is absent. Variant: "try first, then
  estimate": a short probe run of the agent as the estimate.
- Formal verification (Lean) and quantum LLMs came up; not applicable to effort estimation, not pursued.
- Agent-cost direction: novelty check says methods are done (novelty-agent-cost-2026-12-07.md); first look at David's
  own 827 agent tasks in agent-cost-prelim-2026-12-07.md. Open step: David rates ~50 of his tasks blind in story
  points, then test whether his points predict measured agent cost.

## Results 2026-12-07 night
- POSITIVE: within-project ordering GO on two fresh samples (rank-conformal-result.md): model 0.79-0.80 vs no-model
  0.58-0.61; Spearman 0.50-0.54 vs T1 0.12-0.19. This is the candidate "way out" for the paper.
- Conformal ranges: x2 range covers 83% of fresh tasks; adaptive width fails (NO-GO).
- Estimation-time text: NO-GO; final text helps against final points (esttext-result.md). 17-22% of points change.
- Agent-cost: Sonnet points on David's 794 agent tasks running (sp_agentcost.py); David's blind sheet pending.
- Quantum kernel (colleague's idea, simulated, quantum-kernel-result.md): NO-GO; no better than a classical kernel,
  both far behind the LLM.
- Agent cost: Sonnet points vs real cost Spearman 0.48, but text length alone 0.52; beyond length +0.18
  (agent-cost-prelim-2026-12-07.md). David's sheet still the primary test.
- Isotonic calibration to the team scale: NO-GO (calib-result.md). Ordering holds for DeepSeek too and grows with
  distance; weakest on neighbouring sizes (0.64-0.66), where team noise is of the same order.
- Deep research (deep-research-ordering-2026-12-07.md): ordering finding PARTLY DONE; closest Shetty et al. 2026
  arXiv:2603.06276 (Spearman ~0.45, pair accuracy up to 0.743, no baseline comparison). Oracle check: absolute error is
  limited by the order, not by the scale; paper wording corrected (3.5.12, ref [26]). Memorisation: 0/50.
- Next candidates: anchor-placement prompt (place the task among the 8 sorted examples, ~450-900 calls); a second
  human estimate for a sample (only real way below the noise floor); David's blind sheet for agent cost.

## Anchor placement (done, 2026-12-07)
NO-GO for absolute error (seed 3 D +0.038 [-0.007, +0.082], seed 2 -0.027). Ordering +0.02 on both samples. See anchor-result.md.
