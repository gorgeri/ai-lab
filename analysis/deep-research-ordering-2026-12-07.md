# Literature check: "LLM orders tasks well, misses the team's scale" (2026-12-07)

Scope: our finding = one Claude Sonnet call with 8 recent labelled tasks gives 79-80% correct
order on same-project pairs whose labels differ by >= 2 scale steps (rules: 58-61%), within-project
Spearman 0.50-0.54 (recent median: 0.12-0.19), but |log2(est/label)| ~0.6 is only 11-17% better
than the recent median.

Verification: "arXiv OK" = record fetched from export.arxiv.org API today. "DOI OK" = record
fetched from Crossref or OpenAlex today. Numbers marked "read" were read in the paper's full
text (arXiv HTML). Numbers marked "abstract" come from the abstract only.

## 1. Has the split been reported for story point estimation?

Short answer: the idea is stated, but it has not been measured the way we measure it.

1. **Shetty, Balakrishnan, Xu, Xi, Yu. "Story Point Estimation Using Large Language Models." 2026.** arXiv:2603.06276 (arXiv OK; v2 HTML is titled "Agile Story Point Estimation with Large Language Models"). Closest paper. It uses 4 LLMs (Kimi, DeepSeek, Gemini, OpenAI) on the 16-project Choetkiertikul dataset, scores only Pearson and Spearman per project, and reports no MAE. Read:
   - Zero-shot per-project Spearman average: Kimi 0.411, DeepSeek 0.392, Gemini 0.347, OpenAI 0.354. The supervised baselines from Khan et al. score 0.313 (SBERT regression) and 0.340 (comparative).
   - 5-shot "Scale" examples: Spearman 0.452 (Kimi), 0.451 (DeepSeek).
   - Pairwise accuracy from pointwise zero-shot estimates, on random pairs with any label difference: DeepSeek 0.743, OpenAI 0.658, Kimi 0.649, Gemini 0.587. Direct pairwise prompting is worse (0.556-0.631).
   - Section V-D, "Ranking vs. Absolute Calibration", says LLMs are "better at preserving relative ordering than matching exact numerical magnitudes". The only evidence is Spearman >= Pearson (for example 0.411 vs 0.373). They do not compare absolute error against naive baselines, do not recalibrate, and do not use time-ordered few-shot examples.
   - Takeaway: the claim is already in print, but weakly supported. Our absolute-error-vs-median comparison is the missing half.

2. **Khan et al. "Efficient Story Point Estimation With Comparative Learning." 2025 (v3 2026).** arXiv:2507.14642 (arXiv OK). They train a model on pairwise judgments and get within-project Spearman 0.34 on 16 projects (23,313 issues). Read, Table 3, averages over 16 projects:
   - GPT2SP: Pearson 0.265, Spearman 0.257, MAE 2.59.
   - FastText-SVM: Pearson 0.186, Spearman 0.232, MAE 1.72.
   - SBERT-Regression: Pearson 0.318, Spearman 0.313, MAE 3.23.
   - The best ranker has the worst MAE and the weakest ranker has the best MAE. So their data already shows rank quality and absolute error coming apart, although they do not discuss it. Their comparative model outputs scores, not points, so it is not scored on the team's scale.

3. **Tawosi, Moussa, Sarro. "Agile Effort Estimation: Have We Solved the Problem Yet? Insights From a Replication Study." IEEE TSE 49(4), 2023.** DOI 10.1109/TSE.2022.3228739 (DOI OK); arXiv:2201.05401 (arXiv OK). The title the brief gave ("Deep Learning for Agile...") is not the real title. Read: Deep-SE beats the Median baseline with statistical significance in only 8 of 42 cases. It adds 31,960 TAWOS issues. Metrics are MAE, MdAE and SA only; no rank correlation. This supports our point: the median is a hard baseline on absolute error.

4. **Tawosi, Moussa, Sarro. GPT2SP replication.** arXiv:2209.00437 (arXiv OK); SANER 2024, DOI 10.1109/SANER60148.2024.00111 (DOI OK). Abstract: there was a bug in GPT2SP's MAE code. After the fix, GPT2SP beats the median baseline in only 6 of 16 projects within-project (3 significant). Uses MAE only.

5. **Fu, Tantithamthavorn. "GPT2SP: A Transformer-Based Agile Story Point Estimation Approach." IEEE TSE 2023.** DOI 10.1109/TSE.2022.3158252 (DOI OK). I did not read the full text. Per the two replications above, it uses MAE-type metrics with no rank correlation. Its Spearman of about 0.26 is known only because Khan et al. re-ran it.

6. **Choetkiertikul et al. "A Deep Learning Model for Estimating Story Points" (Deep-SE). IEEE TSE 2019.** DOI 10.1109/TSE.2018.2792473 (DOI OK). This is the source of the 16-project dataset. Uses MAE, MdAE and SA.

7. **Tawosi, Alamir, Liu. "Search-based Optimisation of LLM Learning Shots for Story Point Estimation." SSBSE 2023.** arXiv:2403.08430 (arXiv OK); DOI 10.1007/978-3-031-48796-5_9 (DOI OK). Uses 3 TAWOS projects. Read: zero-shot LLM is worse than the Mean and Median baselines, and on MESOS even worse than random. Choosing shots by search cuts MAE by 59% vs zero-shot (abstract). Uses MAE only. This fits a scale problem (examples fix most of the error) but does not prove it.

8. Other 2025-2026 LLM story point papers. I found none that reports rank correlation or pair order, but I checked only abstracts, plus full-text grep where an arXiv HTML version exists.
   - Maha, Rahman, Roy. "Agile Story-Point Estimation: Is RAG a Better Way to Go?" 2026. arXiv:2604.03443 (arXiv OK). 23 projects; MAE and MdAE; no Spearman (full-text grep).
   - Bui, Dam, Hoda. "An LLM-based multi-agent framework for agile effort estimation." 2025. arXiv:2509.14483 (arXiv OK). MAE and MMRE; no rank metric (full-text grep).
   - Sepulveda Montoya et al. "Llama3SP." NLP Journal 2025. DOI 10.1016/j.nlp.2025.100189 (DOI OK). QLoRA fine-tune; matches GPT2SP on accuracy (abstract).
   - Guo, Mansor, Li et al. "Worthy-SP." IEEE Access 2026. DOI 10.1109/ACCESS.2026.3708443 (DOI OK). 5 TAWOS projects, chronological split, distributional prediction plus confidence; reports MAE (abstract).
   - Guo, Mansor, Li. "Configuration Factors for Compact LLM-Based Story Point Estimation." IET Software 2026. DOI 10.1049/sfw2/4640940 (DOI OK). 5 TAWOS projects; MAE (abstract).
   - Erbakan. "Comparative Evaluation of LLMs on Agile Story Point Estimation." AICCONF 2026. DOI 10.1109/AICCONF69182.2026.11600668 (DOI OK). Uses a private company dataset; reports 60.7% exact match for Claude Opus 4.6 "after calibration" (abstract; method unclear).
   - da Silva Neo et al. SBES 2025. DOI 10.5753/sbes.2025.11121 (DOI OK). Fine-tuned BERT vs zero-shot and few-shot LLM on Deep-SE data; MAE only.
   - Sezgin. RAG LLM story point estimation. Sci. Comput. Program. 2026. DOI 10.1016/j.scico.2026.103557 (DOI OK). Abstract not available; not checked.

## 2. Turning a good ranking into points on the team's scale with few labels

- **Isotonic regression** is the standard monotone recalibration method.
  - Zadrozny, Elkan, KDD 2002. DOI 10.1145/775047.775151 (DOI OK).
  - Niculescu-Mizil, Caruana, ICML 2005. DOI 10.1145/1102351.1102430 (DOI OK). From memory, not re-read: isotonic overfits on small calibration sets, and Platt (2 parameters) is better there.
  - With 8 labels, the isotonic fit is a 2-4 step function. It is cheap but noisy.
- **Platt-like / linear on log scale**: fit log2(label) = a + b*log2(est) on the 8 anchors, with shrinkage of b toward 1 and a toward 0. It has 2 parameters, which suits n=8. Platt 1999 is a book chapter without a DOI (UNVERIFIED id).
- **Quantile mapping / equipercentile equating**: place the target's model estimate among the model estimates of the anchors, then output the label at that quantile of the anchors' labels. This uses only the order, so it is exactly "rank the backlog, team sets the scale". It is the cheapest option: no fitting, and it is robust to LLM scale bias.
  - Kolen, Brennan. "Test Equating, Scaling, and Linking." Springer 2004. DOI 10.1007/978-1-4757-4310-4 (DOI OK).
- **Rank-then-calibrate in learning to rank**:
  - Yan et al. "Scale Calibration of Deep Ranking Models." KDD 2022. DOI 10.1145/3534678.3539072 (DOI OK).
  - Bai et al. "Regression Compatible Listwise Objectives for Calibrated Ranking." 2022. arXiv:2211.01494 (arXiv OK).
  - Both train a model that ranks well and is also on scale. They are not usable with a frozen LLM and 8 labels.
- **Calibrated regression and conformal prediction** give intervals, not better points.
  - Kuleshov et al. 2018. arXiv:1807.00263 (arXiv OK): recalibration of regression CDFs.
  - Angelopoulos, Bates. arXiv:2107.07511 (arXiv OK): split conformal intervals.
  - Romano et al. CQR. arXiv:1905.03222 (arXiv OK).
  - Split conformal on log-ratio residuals from earlier tasks in the project would give an honest "3-8 points" style range. Cheap and useful for a paper, but it does not fix the point error.
- **Use in SE estimation**: I found no story point paper that applies isotonic, quantile mapping or conformal recalibration to LLM outputs.
  - The nearest thing is Shetty's scale-spanning few-shot selection, which is in-context calibration.
  - OpenAlex also lists PARC (J. Appl. Sci. Technol. Trends 2026, DOI 10.38094/jastt811307, DOI OK) with prediction intervals on classic COCOMO-type datasets. Abstract only; weak venue.

Recommendation: run quantile mapping first (no parameters), then linear-log with shrinkage, then
isotonic. Calibrate only on the same 8 anchors that are already in the prompt, so there is no
leakage and no new labels.

## 3. Agile practice support for "rank the backlog, team sets the scale"

- Cohn, "Agile Estimating and Planning", Prentice Hall 2005, ISBN 0131479415. A book with no DOI; the ISBN was confirmed from a Crossref review record. Its core arguments: story points are relative and team-specific, triangulate against reference stories, do not compare across teams. These are the standard citations for "the order is portable, the scale is not".
- Jorgensen. "Relative Estimation of Software Development Effort: It Matters with What and How You Compare." IEEE Software 30(2), 2013. DOI 10.1109/MS.2012.70 (DOI OK). Abstract: relative estimation is common, but people judge tasks as more similar than they are, and the result depends on the direction of the comparison and on difference vs ratio. Relative judgment is natural, but mapping it to a magnitude is where the bias enters. Cite this as support and as a caveat.
- Usman, Mendes, Weidt et al. "Effort estimation in agile software development: a systematic literature review." PROMISE 2014. DOI 10.1145/2639490.2639503 (DOI OK). Expert judgment, planning poker and story points dominate agile practice.
- Optional: Haugen, AGILE 2006, DOI 10.1109/AGILE.2006.16 (DOI OK), on planning poker.
- Affinity estimation, T-shirt sizing and #NoEstimates (Duarte's 2015 book, UNVERIFIED id) are practitioner sources only. Use them as framing, not as evidence.

## 4. Other domains: LLM pointwise scores rank well but are miscalibrated

- Thakur et al. "Judging the Judges: Evaluating Alignment and Vulnerabilities in LLMs-as-Judges." 2024. arXiv:2406.12624 (arXiv OK). Abstract: 13 judges; judge scores can differ by up to 5 points from human scores, yet the ranking of the 9 exam-taker models is reasonable even for small judges. This is the cleanest "good order, wrong scale" statement.
- Liusie, Manakul, Gales. "LLM Comparative Assessment." EACL 2024. DOI 10.18653/v1/2024.eacl-long.8 (DOI OK). Pairwise comparison beats absolute scoring for NLG evaluation with mid-size LLMs.
- Liu et al. "Aligning with Human Judgement: The Role of Pairwise Preference in LLM Evaluators" (PairS). 2024. arXiv:2403.16950 (arXiv OK). Direct scores are misaligned, and existing calibration fixes are not enough; pairwise ranking does better.
- Background, not core:
  - Qin et al., Pairwise Ranking Prompting, arXiv:2306.17563 (arXiv OK).
  - Vacareanu et al., "LLM is secretly a capable regressor", arXiv:2404.07544 (arXiv OK). This one cuts against us: with numeric in-context examples, LLMs can be well scaled.
- Caveat: the Shetty RQ3 result runs the other way to these NLG papers. For story points, the pairs implied by pointwise estimates were more accurate than direct pairwise prompts. Do not claim that pairwise prompting will help us.

## Verdict

**PARTLY DONE.**

The closest paper is Shetty et al. 2026 (arXiv:2603.06276). It reports within-project Spearman
of about 0.45 (5-shot) and 74% pair accuracy (DeepSeek, zero-shot, any label difference). It
explicitly says LLMs order tasks better than they match the scale. Khan et al. Table 3 shows,
without comment, that rank quality and MAE come apart.

What is new in our work:
- Absolute error is measured against naive time-ordered baselines (recent median, TF-IDF nearest neighbour) on fresh TAWOS samples, showing the ranking gain mostly does not reach absolute error.
- The few-shot setup is time-ordered (8 recent tasks), so there is no leakage.
- Replication across 2 samples.

Shetty only inferred the split from Spearman >= Pearson.

Why to be skeptical:
- A within-project Spearman of 0.5 explains about 25% of rank variance. Even a perfect monotone calibration may cut absolute error only modestly. The 11-17% gain may be roughly what that correlation allows, not proof of a specific "scale weakness". This must be bounded (experiment 1).
- The >= 2-step pair filter inflates accuracy compared with Shetty's any-difference pairs. Report both.
- The recent median is nearly constant within a window, so its low Spearman (0.12-0.19) is a weak ranking baseline by construction. The TF-IDF nearest neighbour is the fair ranking rival.
- TAWOS and the Choetkiertikul data are public Jira issues. Contamination is possible and has not been tested.

## Next experiments, ranked by value/cost

1. **Recalibrate the existing answers, cost $0.** Use the 3 x 450 tasks already run. For each task, map the model estimate onto the scale of its 8 prompt anchors in three ways: (a) quantile mapping, (b) linear-log with shrinkage, (c) isotonic.
   - Report |log2| error vs the recent median.
   - Also compute a ceiling: per-project isotonic fit on the test labels themselves. This shows the most that monotone calibration could achieve given Spearman 0.5.
   - If (a) or (b) closes much of the gap to the ceiling, the paper's claim becomes "rank with the LLM, scale with the team's anchors" and is shown with numbers. If even the ceiling stays near a 15% gain, rewrite the claim as "ranking signal too weak to move absolute error".
2. **Shetty-comparable metrics plus robustness, cost $0.**
   - Pair accuracy on all pairs with any label difference.
   - Per-project mean Spearman and Pearson.
   - Bootstrap CIs over projects.
   - Same metrics for TF-IDF nearest neighbour and for a "model estimate with project-mean shift". This gives a direct number-to-number comparison with Shetty (0.743 / 0.45) and closes the pair-filter objection.
3. **Anchor-placement prompt plus contamination probe, cheap via subscription, about 450-900 calls.** Ask the model to place the target between the 8 sorted anchors ("bigger than which ones?") and read the label from neighbouring anchors. This is native rank-then-scale. Compare against pointwise + quantile mapping from experiment 1. Add a 50-issue probe: ask the model to complete the issue key and summary, to test whether it has memorised TAWOS. Run this only after experiment 1, since experiment 1 may make it unnecessary.
