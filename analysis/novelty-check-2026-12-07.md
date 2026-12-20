# Novelty check: four ideas, plus three new ones (2026-12-07)

Scope: are ideas 6-9 from `next-steps-2026-12-07.md` already published? What would make each one clearly new? Which untested ideas could give a positive result? No LLM calls were made. Directions and papers already listed in `plateau-hypotheses-lit-2026-12-07.md` are not offered again as new. They are named only where an idea overlaps with them.

## How the search was done

- **arXiv API** (`https://export.arxiv.org/api/query?search_query=...`). It answered every query. Abstracts were read with `https://export.arxiv.org/api/query?id_list=<id>`. The human page is `https://arxiv.org/abs/<id>`.
- **OpenAlex** (`https://api.openalex.org/works?search=...`). Abstracts were read from the record at `https://api.openalex.org/works/doi:<doi>`, which stores the abstract as an inverted index.
- **Crossref** (`https://api.crossref.org/works?query.bibliographic=...`). Used for search and for one full abstract (SPERT-AR, `https://api.crossref.org/works/10.1002/spe.70108`).
- **Semantic Scholar** (`https://api.semanticscholar.org/graph/v1/paper/search?query=...`). It returned HTTP 429 (rate limit) on all but one query, even with 25-second pauses. The one query that ran ("LLM critic predicts error of another LLM estimate") found nothing relevant. Semantic Scholar coverage is therefore missing. arXiv, OpenAlex and Crossref were searched in its place.

Phrasings used (about 45 queries in all), grouped by idea:
- Idea 1: "label noise story point estimation", "inconsistent labels software effort estimation dataset", "cross-model consensus error label noise detection", "instances all models misclassify label noise hardness", "label errors ensemble of LLMs", "label noise effort estimation datasets", "LLM detect label errors software engineering dataset".
- Idea 2: "predict the error language model regression", "error predictor large language model", "assessor predict performance instance", "LLM numerical prediction correction", "critic numeric estimate LLM", "predicting the residual of a regression model with a second model", "LLM reviews another LLM numerical estimate".
- Idea 3: "clarifying questions uncertainty LLM", "selective clarification ambiguity", "missing information underspecified LLM questions", "user story ambiguity estimation", "requirements quality effort estimation", "just-enough documentation agile effort estimation", "number of clarifying questions as uncertainty measure".
- Idea 4: "moving windows software effort estimation", "concept drift software effort estimation", "story point drift", "velocity agile inflation", "story points changes agile", "relationship between story points and development effort", "time-aware story point estimation".
- New ideas: "adaptive bias correction forecasts recent errors", "outcome feedback effort estimates", "analogy-based effort estimation adjustment", "LLM effort person-hours", "LLM development time estimation hours".

Only papers whose abstract I read are cited. "Metadata only" marks the one case where I saw only title and authors.

Data fact that affects several tests: the local TAWOS files (`lore-generator/data/tawos/*.csv`) have only `issuekey, type, components, storypoint, title, description_text`. They hold no dates, no time spent and no change history. Rows are in creation order (per `lore/tawos.py`), so time order exists, but true dates and "work done" do not. The full TAWOS dump or the Pasuksmit et al. data would be needed for those. Downloading either needs David's approval.

---

## Idea 1. Shared-failure tasks are inconsistent labels (cross-model consensus error as a label-noise detector)

**Verdict: PARTLY DONE.**

What exists:
- Using an **ensemble of LLMs to flag mislabeled examples** is published, for NLP classification and Likert ratings. Nahum et al. find many label errors this way, and many of the LLMs' "mistakes" turn out to be label errors. Their data is not effort data and not regression, and their reference is human re-annotation.
- **Effort inconsistency in classic effort datasets** (similar cases with very different effort) is a known problem with its own filter (Filter-INC). That work uses project features and no language models.
- Vendrow et al. show that label errors in benchmarks hide real model failures. They also find problems on which frontier models consistently fail. The abstract does not say how they chose items to re-check, so I do not claim they used shared failure as a detector.
- Ahmed et al. use **model-model agreement** in software engineering to decide where LLMs can replace human annotators. That is agreement as a trust signal, not shared error against an existing label.
- Overlap with our own list: Direction 3 of the lit note already proposes **one** model's residual as a label auditor (Chong et al. 2022, Northcutt et al.).

Gap: nobody has tested, on effort or story-point data, whether **tasks that all models (or all agents) get wrong** are the tasks where the team is out of line with its own near-duplicates. Nobody has tested either whether consensus across models adds anything over one model's residual. That second question is the new part, and our 0.83-0.96 error correlation makes it sharp.

Closest papers:
1. Nahum, O., Calderon, N., Keller, O., Szpektor, I., & Reichart, R. (2024). Are LLMs Better than Reported? Detecting Label Errors and Mitigating Their Effect on Model Performance. arXiv:2410.18889. Opened: https://export.arxiv.org/api/query?id_list=2410.18889 (abstract read).
2. Phannachitta, P., Keung, J., Bennin, K. E., Monden, A., & Matsumoto, K. (2016). Filter-INC: Handling Effort-Inconsistency in Software Effort Estimation Datasets. APSEC 2016. DOI 10.1109/apsec.2016.035. Opened: https://api.openalex.org/works/doi:10.1109/apsec.2016.035 (abstract read).
3. Vendrow, J., Vendrow, E., Beery, S., & Madry, A. (2025). Do Large Language Model Benchmarks Test Reliability? arXiv:2502.03461. Opened via the arXiv API (abstract read).
Also relevant: Ahmed, T., Devanbu, P., Treude, C., & Pradel, M. (2025). Can LLMs Replace Manual Annotation of Software Engineering Artifacts? MSR 2025. DOI 10.1109/msr66628.2025.00086. Opened: OpenAlex record (abstract read).

**How to make it clearly new.**
1. Use regression on effort labels, not classification.
2. Use an independent reference that needs no re-annotation: the median label of the task's near-duplicates in the same project (from R1).
3. Make the head-to-head test the contribution: cross-model shared error vs one model's residual vs T1's residual. If consensus does not beat one model, that is itself a clean finding. It means correlated errors make a second model useless even for auditing.
4. Turn the negative result around. The errors that all agents share are mostly label problems, and that is why adding agents cannot help.

**Cheapest test: $0.** Use the existing answers from every model and agent on the old and fresh tasks, plus the R1 near-duplicate graph (cosine ≥ 0.90).
- Target: the task's label differs from its neighbours' median label by ≥ 1 log2.
- Scores: (a) the minimum |error| across models, which is high only if all fail; (b) the Sonnet residual alone; (c) the T1 residual.
- Report the AUC of each score with a bootstrap interval, per project.
- If too few tasks have neighbours, use the planned near-duplicate pairs run (about 940 calls, already budgeted in `next-steps`). Run both tests together.

**PASS lets the paper claim:** "Tasks on which all LLMs fail are mostly tasks the team estimated out of line with its own history (AUC X). Shared failure is a label-audit signal, which explains why adding agents does not help." The claim gets stronger if (a) beats (b).

---

## Idea 2. Adversary agent that predicts the first agent's error

**Verdict: PARTLY DONE.**

What exists:
- **Assessors**, meaning separate models that predict another model's success on each instance, are an established line of work (Pacchiardi et al., 2024). They predict correctness from instance features, mostly for classification and QA, not the signed size of a numeric error.
- **Self-evaluation** (Kadavath et al.: models can predict P(True) for their own answers) is published. So is its limit: Huang et al. show that LLMs cannot reliably fix their own reasoning without outside feedback.
- Our own list already has a feature-based residual model (Direction 7, learning to defer) and a failed linear stack.

Gap: nothing found where a **second LLM reads the first LLM's numeric estimate and predicts the direction and size of its residual** for a regression task, used to correct the estimate. The idea is new in that narrow form. The prior is weak, though. Kim et al. (already in the paper) and our 0.83-0.87 cross-model correlation say that a second model mostly shares the first one's blind spots. And the stack already showed that no linear signal in the answers or T1 predicts the residual.

Closest papers:
1. Pacchiardi, L., Cheke, L. G., & Hernández-Orallo, J. (2024). 100 instances is all you need: predicting the success of a new LLM on unseen data by testing on a few instances. arXiv:2409.03563. Opened via the arXiv API (abstract read).
2. Kadavath, S., Conerly, T., Askell, A., et al. (2022). Language Models (Mostly) Know What They Know. arXiv:2207.05221. Opened via the arXiv API (abstract read).
3. Huang, J., Chen, X., Mishra, S., et al. (2023). Large Language Models Cannot Self-Correct Reasoning Yet. arXiv:2310.01798. Found by title search on the arXiv API (metadata only).

**How to make it clearly new.**
- Predict the **signed residual against a noisy human label** (regression), not correctness.
- Measure "independence by construction" directly. Report the correlation between the adversary-corrected error and the original error, next to the 0.87-0.96 baseline. A drop in that correlation is the novel quantity even if mean error does not move.
- Give the adversary information the first agent lacked. Information it already had gives no independence. Examples: the first agent's error on the 8 examples, or the team's recent residual trend.

**Cheapest test.**
- First, a $0 pre-check: fit a logistic model on existing features to predict the residual's sign on tasks with |residual| ≥ 1. If nothing beats 55%, skip the LLM run.
- Otherwise: 450 old tasks to fix the prompt, plus 450 fresh tasks to test, about 900 calls on a cheap model from a different family. The adversary answers "team label is higher / lower / about the same, by how many scale steps".
- PASS threshold: direction accuracy ≥ 60% on fresh tasks with |residual| ≥ 1, and the corrected error lower than the raw error (paired bootstrap).

**PASS lets the paper claim:** "A critic that sees the answer can predict where the estimator is wrong, which agents given only personas cannot do." Honest odds: low.

---

## Idea 3. Question-asking agent: missing-information questions as a risk signal

**Verdict: PARTLY DONE.**

What exists:
- **LLMs asking clarifying questions when input is ambiguous** is a large, active area: CLAM (Kuhn et al.), Edwards & Schuster on underspecified SWE-bench, Suri et al. with value-of-information question choice. Edwards & Schuster report that their agents ask more on complex issues and fewer on simple ones.
- On the software-effort side, Pasuksmit et al. surveyed 121 practitioners on which documented information matters for estimates. Their review names **information quality** as a main reason for inaccurate agile estimates. Their DocWarn tool predicts which work items will have documentation changes (AUC 0.75).
- SPERT-AR (2026) detects ambiguity in user stories and rewrites them with GPT-4 before estimation. It reports 29.5% lower MAE on ten GitLab projects with labels held fixed.

Gap: nothing found that uses the **number or type of the model's own missing-information questions as a predictor of estimation error** on story points, or on any numeric estimation task. Clarification papers measure whether asking improves the final answer. They do not use the questions as an error predictor for a numeric estimate against a human label. SPERT-AR uses ambiguity to rewrite the input, not as a risk score.

Closest papers:
1. Edwards, N., & Schuster, S. (2026). Ask or Assume? Uncertainty-Aware Clarification-Seeking in Coding Agents. arXiv:2603.26233. Opened via the arXiv API (abstract read).
2. Younas, W., Zhao, J., Iqbal, T., Lodhi, M. A., & Chen, R. (2026). SPERT-AR: A Unified Framework for Resolving User Story Ambiguities to Improve Story Point Estimation. *Software: Practice and Experience*. DOI 10.1002/spe.70108. Opened: https://api.crossref.org/works/10.1002/spe.70108 (abstract read).
3. Pasuksmit, J., Thongtanunam, P., & Karunasekera, S. (2021). Towards Just-Enough Documentation for Agile Effort Estimation: What Information Should Be Documented? ICSME 2021. DOI 10.1109/icsme52107.2021.00017. Opened: OpenAlex record (abstract read).
Also read: Kuhn, Gal & Farquhar (2022), CLAM, arXiv:2212.07769. Suri et al. (2025), arXiv:2511.08798. Naszadi, Manggala & Monz (2023), Aligning Predictive Uncertainty with Clarification Questions in Grounded Dialog, DOI 10.18653/v1/2023.findings-emnlp.999 (OpenAlex abstract read). Pasuksmit et al. (2024), SLR, ACM Computing Surveys, DOI 10.1145/3663365 (OpenAlex abstract read). Pasuksmit et al. (2022), DocWarn, MSR, DOI 10.1145/3524842.3528445 (OpenAlex abstract read).

**How to make it clearly new.**
- Code each question into Pasuksmit's practitioner categories: acceptance criteria, scope, dependencies, UI, definition of done. That ties a new LLM signal to an established human taxonomy.
- Test whether the question **type** (for example, "scope unclear") predicts **signed** error, beyond text length and the stated range. That would show the signal is not just "short tickets are hard".
- Caution: stated range width and agent spread already failed as risk signals. This idea is only worth running if it adds something those lacked, namely content about what is missing.

**Cheapest test.**
- First, a $0 pre-check on existing answers: does |error| rise with short descriptions, or with no "acceptance"/"steps" wording? Report the AUC for top-quartile error. If text length alone gives AUC ≥ 0.60, the question signal must beat that, not 0.5.
- Then: 450 fresh tasks × 1 call on a cheap model ("list the information you would need to estimate this ticket; one question per line"). That is about 450 calls, plus 450 for a repeat if stability matters.
- PASS: AUC ≥ 0.60 for top-quartile error, and above the text-length AUC (paired bootstrap).

**PASS lets the paper claim:** "The LLM cannot give a better number, but it can say which tickets lack the information an estimate needs, and those tickets have larger error." This links to practitioner findings and is directly useful in grooming. Honest odds: low to moderate.

---

## Idea 4. Team scale drift: points-per-work changes over time

**Verdict: PARTLY DONE.**

What exists:
- Non-stationarity in effort data is well studied. Lokan & Mendes show that a **moving window** of recent projects can improve accuracy. Minku & Yao show that past models become more or less useful over time, and they weight them dynamically.
- On TAWOS itself, Tawosi et al. (ESEM 2022, 37 projects) find that SP correlates strongly with development time in only 7% of projects. They also find estimates are often **not consistent throughout a project**. That is scale drift measured directly, though not linked to any model's error.
- Pasuksmit et al. find that about 10% of work items get their SP changed after sprint planning, usually up by 58-100%.

Gap: nobody has measured what share of an **LLM's** story-point error is drift, or shown that a time correction reduces it. Our setup already gives the model the 8 **most recent** examples, which is a moving window, so most drift may already be absorbed. Expect a small effect.

Closest papers:
1. Tawosi, V., Moussa, R., & Sarro, F. (2022). On the Relationship Between Story Points and Development Effort in Agile Open-Source Software. ESEM 2022. DOI 10.1145/3544902.3546238. Opened: OpenAlex record (abstract read).
2. Lokan, C., & Mendes, E. (2009). Applying moving windows to software effort estimation. ESEM 2009. DOI 10.1109/esem.2009.5316019. Opened: OpenAlex record (abstract read).
3. Minku, L. L., & Yao, X. (2016). Which models of the past are relevant to the present? A software effort estimation approach to exploiting useful past models. *Automated Software Engineering*. DOI 10.1007/s10515-016-0209-7. Opened: OpenAlex record (abstract read).
Also: Pasuksmit, Thongtanunam & Karunasekera (2022). Story points changes in agile iterative development. *Empirical Software Engineering*. DOI 10.1007/s10664-022-10192-9 (OpenAlex abstract read).

**How to make it clearly new.** Decompose the LLM's signed residual into three parts: (a) a slow drift common to the team, (b) a part specific to the window, and (c) the rest. Show that (a) is smaller for the LLM than for T1, because the recent examples absorb it. This new idea and new idea A below use the same script.

**Cheapest test: $0, but limited.** The local CSVs have no dates or time spent, so "points per unit of work" cannot be computed. What can be done:
- Spearman correlation of the signed log2 residual with row position inside each project.
- The same for the T1 residual.
- A rolling mean of the label over time, to see whether the team's scale moves at all.

The true points-per-work test needs resolution times from the full TAWOS dump (free download, needs approval). PASS: |Spearman| ≥ 0.15 with an interval that excludes 0 in at least 3 of 6 projects, and the time correction lowers fresh-set error.

**PASS lets the paper claim:** "Part of the error is the team's own scale moving over time, and a time correction removes it." Honest odds: low, because recent examples already act as a moving window.

---

## New ideas (searched the same way; nothing found that does them)

### A. Online per-team bias correction from the model's own track record (weather-forecasting transfer)

**Idea.** Weather and air-quality forecasters do not trust raw model output. They correct each new forecast by the model's **recent** errors at that station, with a Kalman filter or an adaptive bias-correction model. Do the same per team: before scoring task t, shift the model's log2 estimate by an exponentially weighted mean of its signed residuals on that project's earlier labelled tasks. This differs from what was tested. The failed recalibration and stack fit **one static** correction across projects, leaving one project out. This correction is **local and keeps updating**, so it can follow a moving team-model bias.

**Verdict: NEW** as applied to LLM effort estimation. Bias correction from recent errors is standard in forecasting. For effort estimation, moving windows (Lokan & Mendes) choose training data; they do not correct the output. Gruschke & Jørgensen studied outcome feedback for human estimators and found that it helped little without explicit strategies. Nothing found that applies online residual correction to LLM story points.

Closest papers:
1. Delle Monache, L., Nipen, T., Deng, X., Zhou, Y., & Stull, R. (2006). Ozone ensemble forecasts: 2. A Kalman filter predictor bias correction. *JGR Atmospheres*. DOI 10.1029/2005jd006311. Opened: OpenAlex record (abstract read).
2. Mouatadid, S., Orenstein, P., Flaspohler, G., et al. (2023). Adaptive bias correction for improved subseasonal forecasting. *Nature Communications*. DOI 10.1038/s41467-023-38874-y. Opened: OpenAlex record (abstract read).
3. Gruschke, T., & Jørgensen, M. (2008). The role of outcome feedback in improving the uncertainty assessment of software development effort estimates. *ACM TOSEM*. DOI 10.1145/13487689.13487693. Opened: OpenAlex record (abstract read).

**Cheapest test: $0.**
- For each project, order the existing answers by creation order. Use the old and fresh sets together and score only the fresh tasks.
- Correction = EWMA of signed residuals of earlier tasks, with half-life h ∈ {5, 10, 20}. Choose h on the old set only.
- Also run a 1-D Kalman version with the noise ratio fitted on the old set.
- Compare with raw Sonnet and with the static intercept.
- Pre-check: if the lag-1 autocorrelation of signed residuals is about 0 in every project, stop.
- PASS: error on the fresh set lower by ≥ 0.03 log2, with a paired bootstrap interval that excludes 0.

Risk: our sampled tasks are sparse in time inside each project, so "recent" residuals may be months old. A full test would need model answers on the tasks just before each test task: 8 per test task, about 3,600 cheap calls. Run that only if the $0 version shows any autocorrelation.

**PASS lets the paper claim:** "The model's error against a team is not random. It drifts, and a forecasting-style bias correction using only the team's past labels removes part of it." This is a deployable fix that needs no extra LLM calls.

### B. Score against the ticket as it was when estimated (text and points at estimation time)

**Idea.** TAWOS gives the **final** description and the **final** story points. The team estimated on an **earlier** text and set an **earlier** value. About 10% of items change SP after planning, usually up by 58-100% (Pasuksmit et al., 2022). For those items alone that is a 0.66-1.0 log2 jump. The text often changes in scope too (DocWarn). The model reads final text and is scored against a label that may come from a different version of the ticket. Two tests follow:
1. Is the model's error concentrated on items whose SP or description changed after first estimation?
2. Does scoring against the **initial** SP, using the **initial** text, lower the error? That would show that part of the "plateau" is a mismatch in the benchmark, not a limit of the model.

**Verdict: PARTLY DONE on the human/data side, NEW for LLM evaluation.** Pasuksmit et al. measured SP changes and documentation changes and built predictors for both. Their review warns about data leakage and indirect validation in automated estimators. Nothing found that measures how much LLM story-point error these changes explain, or that re-scores an LLM against the labels and text at estimation time.

Closest papers:
1. Pasuksmit, J., Thongtanunam, P., & Karunasekera, S. (2022). Story points changes in agile iterative development: An empirical study and a prediction approach. *Empirical Software Engineering*. DOI 10.1007/s10664-022-10192-9. Opened: OpenAlex record (abstract read).
2. Pasuksmit, J., Thongtanunam, P., & Karunasekera, S. (2022). Towards reliable agile iterative planning via predicting documentation changes of work items (DocWarn). MSR 2022. DOI 10.1145/3524842.3528445. Opened: OpenAlex record (abstract read).
3. Pasuksmit, J., Thongtanunam, P., & Karunasekera, S. (2024). A Systematic Literature Review on Reasons and Approaches for Accurate Effort Estimations in Agile. *ACM Computing Surveys*. DOI 10.1145/3663365. Opened: OpenAlex record (abstract read).

**Cheapest test: $0 in LLM calls, but it needs change history.** The local CSVs have none. Options:
- (a) The full TAWOS dump. The dataset paper's abstract (DOI 10.1145/3524842.3528029, read on OpenAlex) does not say whether change logs are included, so check before relying on it.
- (b) The data Pasuksmit et al. say they publish.
- (c) The public Jira changelog API for the six projects' issues.

Each needs David's approval to download. Then:
- Flag the 900 scored tasks as changed or unchanged.
- Compare the model's |error| between the two groups (Mann-Whitney test, effect size).
- Re-score the changed tasks against their initial SP.

Optional follow-up: re-run the model on the initial text of changed tasks only. That is about 90 tasks, roughly 100 calls.

PASS: changed items have |error| at least 0.2 log2 higher, and re-scoring against the initial SP lowers overall error by ≥ 0.02.

**PASS lets the paper claim:** "Part of the apparent plateau is a benchmark artifact. The model is scored on final text against labels set on earlier text. Scored at estimation time, the model's advantage over the baseline grows." This is a positive, $0, field-wide correction to how story-point benchmarks are built.

### C. Estimate in a universal unit, then map to each team's scale with many past tickets

**Idea.** Story points are relative to each team. Eight in-context examples give the model a weak hint of the team's scale, and 16 did not help, perhaps because the model cannot fit a scale in context. Split the two jobs instead:
1. Ask the model only for **ideal developer-hours**, with no examples. It has seen hours in pretraining and has not seen this team's points.
2. Learn a per-project **monotone (isotonic) map** from log-hours to log-points on about 100 earlier tickets.

The map does the team-specific part with far more data than fits in a prompt.

**Verdict: NEW as far as found.** No paper found that elicits LLM hours and maps them to story points with per-team isotonic calibration. Khan et al. (comparative learning) and Shetty et al. are the nearest LLM work and are already in our notes. Risk: Tawosi et al. (2022) find SP correlates strongly with development time in only 7% of TAWOS projects. That warns that hours and points may not map cleanly. The map only needs a monotone link to the model's **perceived** size, though, not to real time.

Closest papers:
1. Tawosi, V., Moussa, R., & Sarro, F. (2022). ESEM, DOI 10.1145/3544902.3546238 (as above).
2. Azzeh, M., Nassif, A. B., & Minku, L. L. (2015). An empirical evaluation of ensemble adjustment methods for analogy-based effort estimation. *JSS*. DOI 10.1016/j.jss.2015.01.028. Opened: OpenAlex record (metadata only; no abstract). This is the classic "estimate, then adjust to local data" line.

**Cheapest test.** About 600 calls (6 projects × 100 calibration tickets) plus 450 fresh tasks, roughly 1,050 calls on the cheapest model. Compare the mapped estimate with Sonnet with 8 examples on the same fresh tasks. A cheap control: apply the same isotonic map to Sonnet's existing answers, at $0, to separate "the map" from "the hours prompt". PASS: fresh-set error lower than Sonnet with 8 examples by ≥ 0.03 log2 (paired bootstrap).

**PASS lets the paper claim:** "The bottleneck is learning the team's scale, not reading the ticket. A universal-unit estimate plus a scale learned from team history beats in-context examples." Honest odds: low to moderate.

---

## Summary table

| Idea | Verdict | LLM cost | Chance of positive | Novelty |
|---|---|---|---|---|
| 1 Shared failure = label inconsistency | PARTLY DONE | $0 (or the ~940 already planned) | moderate-high | medium |
| 2 Adversary predicts residual | PARTLY DONE | ~900 calls | low | medium |
| 3 Missing-info questions as risk | PARTLY DONE | ~450 calls | low-moderate | medium |
| 4 Team scale drift | PARTLY DONE | $0 (limited without dates) | low | low-medium |
| A Online bias correction | NEW | $0 (3,600 for full version) | low-moderate | high |
| B Estimation-time text and points | PARTLY DONE / NEW for LLMs | $0 (needs change-log download) | moderate | high |
| C Universal unit + team map | NEW | ~1,050 calls | low-moderate | medium-high |

## Ranked top 3, by (chance of a positive result × novelty) / cost

1. **Idea 1, shared failure as a label-noise detector.** $0 on existing answers plus the R1 graph. Expect a positive result; the open question is whether consensus beats one model. It turns the correlated-errors negative into a use. Run it together with the planned near-duplicate pairs run.
2. **New B, score at estimation time.** $0 in LLM calls, but it needs a change-log download (David's approval). It is the most likely way to show that part of the plateau is an artifact of how the benchmark is built. The finding would apply to every TAWOS story-point study.
3. **New A, online per-team bias correction.** $0 and the most novel transfer, from weather forecasting. Stop early if residuals show no autocorrelation. It shares one script with the $0 part of idea 4, so a single run checks both.
