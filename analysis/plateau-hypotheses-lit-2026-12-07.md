# Plateau: new research directions, with literature (2026-12-07)

Scope: 8 directions that could turn "groups of LLM agents do not beat one agent" into a useful contribution. None repeats the ruled-out list (more agents, personas, debate, diverse examples, stacking, more examples, bigger model, similar-example retrieval, stated range width). The main session is testing agent disagreement as a risk signal. Directions 6 and 7 touch that topic, and each one says how it differs.

No LLM calls were made for this note. Every reference below was checked today on a page I opened. "Abstract read" means I saw the abstract or the full first page. "Metadata only" means I confirmed title, authors, year and venue but could not reach the text. arXiv records were opened through the arXiv API (`https://export.arxiv.org/api/query?id_list=<id>`). The matching human page is `https://arxiv.org/abs/<id>`. DOIs were opened at `https://api.crossref.org/works/<doi>`, and some abstracts came from `https://api.semanticscholar.org/graph/v1/paper/DOI:<doi>`.

References already in `paper/references.md` are not offered as new. Some papers below were cited in `analysis/improve-ideas-lit.md` but are not yet in the paper's list (Shetty et al., Khan et al.). I reuse them because they bear on new questions.

## Read this first: the noise floor is probably lower than "half"

The R1 result says near-duplicate tasks differ by d = 0.30 log2. That is the gap between **two** noisy labels. If each label carries independent noise of the same size, the noise in **one** label is smaller. Under a normal approximation, the expected gap between two labels is 2σ/√π. So d = 0.30 gives σ ≈ 0.27, and the expected error of a perfect predictor against one noisy label is σ·√(2/π) ≈ **0.21**, not 0.30.

On the same approximation, label noise would explain about 0.21 of the 0.60 mean error, roughly a third. In squared-error terms it would explain only about 12% of the error variance. Near-duplicates can also differ in true size, which would make even 0.21 an upper bound. Story points are discrete, so the normal approximation is rough. Direction 1 computes the floor directly on the data. Until then, "up to half the error is noise" should not go in the paper.

---

## 1. Noise-ceiling accounting: report what share of the *reducible* error the model removes

**Hypothesis.** On the 450 tasks, the irreducible floor is about 0.21, estimated from near-duplicate pairs. On that scale the model removes at least 20% of the reducible gap between T1 and the floor. Falsified if the 95% bootstrap interval for the share removed includes 10% or less.

The arithmetic: share removed = (0.72 − 0.60) / (0.72 − floor). With a floor of 0.21 that is 24%. With a floor of 0.30 it would be 29%.

**Why it might work.** Neuroscience has the same problem. Neuron responses vary on repeated identical stimuli, so raw scores make a model that captures all the systematic signal look poor. Schoppe et al. separate explainable variance from response variability and score models against the explainable part only. Gordon et al. do the same for crowdsourced labels: they estimate how consistent each annotator is with themselves, separate stable opinions from noise, and find that standard metrics greatly overstate performance. Grimstad and Jørgensen show that software estimators are inconsistent with themselves. Seven professionals estimated the same tasks months apart. The same estimator's two estimates of one task differed by up to 71% on average, and the two estimates correlated at only 0.7. So team labels are noisy by nature, not by accident.

- Schoppe, O., Harper, N. S., Willmore, B. D. B., King, A. J., & Schnupp, J. W. H. (2016). Measuring the Performance of Neural Models. *Frontiers in Computational Neuroscience*. DOI 10.3389/fncom.2016.00010. Opened: https://api.crossref.org/works/10.3389/fncom.2016.00010 (metadata) and https://api.semanticscholar.org/graph/v1/paper/DOI:10.3389/fncom.2016.00010 (abstract read).
- Gordon, M. L., Zhou, K., Patel, K., Hashimoto, T., & Bernstein, M. S. (2021). The Disagreement Deconvolution: Bringing Machine Learning Performance Metrics In Line With Reality. *CHI 2021*. DOI 10.1145/3411764.3445423. Opened: https://api.crossref.org/works/10.1145/3411764.3445423 (metadata) and the Semantic Scholar record for that DOI (abstract read).
- Grimstad, S., & Jørgensen, M. (2007). Inconsistency of expert judgment-based estimates of software development effort. *Journal of Systems and Software*, 80(11), 1770-1777. DOI 10.1016/j.jss.2007.03.001. Opened: https://api.crossref.org/works/10.1016/j.jss.2007.03.001 (metadata) and the authors' PDF at https://cms.simula.no/sites/default/files/publications/Grimstad.2007.1.pdf (abstract read). The abstract says only six of the sixty tasks were estimated twice, so the 71% figure rests on those six.

**Cheapest test.** $0. Use the R1 near-duplicate pairs (cosine ≥ 0.90, n = 203). Compute the floor directly. One way is to split each pair at random into "truth" and "estimate" and take the mean |log2| gap, then halve the variance (do not halve the gap). Report the floor with a bootstrap interval. Then report T1, the model and the floor on one scale. Also re-score the model in squared log2 error and show the noise share there.

**What a PASS lets the paper claim.** "After removing label noise, the LLM closes X% of the reducible gap over a strong baseline." That is a fair effect size. It also replaces the current loose "up to half is noise" sentence with a measured number.

## 2. The model is more self-consistent than the team

**Hypothesis.** On near-duplicate task pairs, the model's two estimates differ by less than the team's two labels: d_model < d_team = 0.30. Falsified if the paired bootstrap interval for d_team − d_model includes zero or is negative.

**Why it might work.** Grimstad and Jørgensen (above) find large inconsistency in human estimators. The same paper's introduction notes that in medicine, simple models often beat expert judgment partly because models are more consistent. A temperature-0 model, or the median of repeats, given near-identical text should give near-identical numbers. This is the flip side of the plateau result: agents that correlate at 0.87-0.96 are, by the same token, very consistent.

- Grimstad & Jørgensen (2007), as above.
- Shepperd, M., Mair, C., & Jørgensen, M. (2018). An Experimental Evaluation of a De-biasing Intervention for Professional Software Developers. arXiv:1804.03919. Opened: https://arxiv.org/abs/1804.03919v1 (abstract read). This paper backs the wider point that human estimates move with irrelevant inputs: numeric anchors had a robust Cohen's d of 1.19.

**Cheapest test.** $0 if any near-duplicate pairs fall inside the 450 or the fresh 450 sets that already have model answers. If fewer than about 40 pairs are covered, run the model on the 203 R1 pairs: about 406 tasks × 5 repeats ≈ 2,000 calls on the cheapest model. Use the same 8 examples for both tasks in a pair, so that only the text differs.

**What a PASS lets the paper claim.** "The LLM does not beat the team's labels, but it is more consistent than the team is with itself." That is a practical result. A consistent second opinion can flag a team's own drift, which leads into Direction 3.

## 3. The model as an auditor of inconsistent team labels

**Hypothesis.** Among tasks whose team label is out of line with its own near-duplicates (differs from the median of its neighbours' labels by ≥ 1 log2), the model's residual |log2(model / label)| is larger than on the other tasks. Falsified if the AUC for flagging these tasks is below 0.60 or not above the AUC of the T1 residual |log2(T1 / label)|.

How this differs from the main session's work: the main session asks whether agents' spread predicts the **model's** error. This direction asks whether the model–label gap predicts a **label** problem, judged against an independent reference (neighbour labels).

**Why it might work.** Chong et al. show that ranking examples by a pretrained language model's out-of-sample loss finds real label errors well. On real, crowd-verified errors it beat earlier detection methods by 9-36 points of absolute area under the precision-recall curve. Northcutt et al. find at least 3.3% label errors on average in the test sets of 10 common benchmarks, enough to change which model looks best. Neither paper uses regression or effort data, so the size of the effect here is unknown.

- Chong, D., Hong, J., & Manning, C. D. (2022). Detecting Label Errors by using Pre-Trained Language Models. arXiv:2205.12702. Opened: https://arxiv.org/abs/2205.12702 via the arXiv API (abstract read).
- Northcutt, C. G., Athalye, A., & Mueller, J. (2021). Pervasive Label Errors in Test Sets Destabilize Machine Learning Benchmarks. arXiv:2103.14749. Opened via the arXiv API (abstract read).
- Northcutt, C. G., Jiang, L., & Chuang, I. L. (2019). Confident Learning: Estimating Uncertainty in Dataset Labels. arXiv:1911.00068. Opened via the arXiv API (abstract read). This is the standard method if you want a second, non-LLM detector to compare against.

**Cheapest test.** $0. Use existing model answers on the 900 tasks (old 450 + fresh 450) and the near-duplicate graph from R1. The reference label is the median of each task's neighbours, excluding the task itself. Report the AUC for the model residual and for the T1 residual, with a bootstrap interval, separately for each project.

**What a PASS lets the paper claim.** "The LLM is not a better estimator, but it is a usable label-audit tool: large model–team gaps point to tickets the team estimated out of line with its own history." That use does not need the model to beat the team.

## 4. Score relative size within a project or sprint, not absolute points

**Hypothesis.** For pairs of tasks from the same project and time window whose labels differ by ≥ 2 scale steps, the model's existing point estimates put the pair in the right order at least 70% of the time. T1 is near-constant within a window, so it sits near 50%. Falsified if the model is below 65%, or if its interval overlaps T1's.

**Why it might work.** Story points mean something only relative to one team. Khan et al. trained a model only on "which of two items needs more effort" judgments and got a mean Spearman of 0.34 across 16 projects. That is close to regression models trained on the points themselves. In their human study, developers judged pairs faster, felt more confident, and agreed about as well. Shepperd and MacDonell argue that an estimation method should be judged against a guessing baseline with effect sizes, not raw error alone. A ranking metric with a clear 50% chance level does that. An absolute log2 error mixes a scale offset with ordering skill. A ranking score isolates ordering skill, and ordering is what sprint planning uses.

- Khan, M. M., Xi, X., Meneely, A., Tang, Y., & Yu, Z. (2025). Efficient Story Point Estimation With Comparative Learning. arXiv:2507.14642. Opened via the arXiv API (abstract read).
- Shepperd, M., & MacDonell, S. (2012). Evaluating prediction systems in software project estimation. *Information and Software Technology*. DOI 10.1016/j.infsof.2011.12.008. Opened: Crossref record (metadata) and the Semantic Scholar record (abstract read). Its finding that even the strongest published results have at most a medium effect size over random guessing also fits the honest framing below.

**Cheapest test.** $0. Use existing per-task answers. TAWOS has a sprint table. If our task files carry no sprint id, re-join it from the TAWOS dump. Otherwise use a 4-week creation-date window per project. Report pairwise ordering accuracy and Kendall's τ within each window, for the model, T1 and the noise ceiling. The ceiling is the ordering accuracy of a near-duplicate's label used as the prediction.

**What a PASS lets the paper claim.** "On the question planning actually asks, which ticket is bigger, the LLM clearly beats the strongest simple baseline, even though its absolute error does not." That is the main positive practical result candidate.

## 5. Ask for pairwise comparisons explicitly, then fit a scale (Bradley–Terry)

**Hypothesis.** Points rebuilt from explicit LLM pairwise judgments, with each target compared against 4 anchor tasks with known labels and the scale fitted by Bradley–Terry, give a lower error than direct estimation on the same tasks, by at least 0.03 log2. Falsified if the paired interval includes zero.

**Why it might work, and why it might not.** Liusie et al. found that LLM comparative assessment beat absolute scoring for moderate-sized open models on text-quality grading. They also found strong position bias and proposed fixes. Qin et al. reached state-of-the-art document ranking with pairwise prompts on open models. Against this, Shetty et al. tested exactly this question on story points: pairwise judgments were **not** easier for LLMs to predict than the points themselves. However, using comparisons as few-shot examples did help. So the prior is weak. Run this only if Direction 4 shows ordering signal.

- Liusie, A., Manakul, P., & Gales, M. J. F. (2023). LLM Comparative Assessment: Zero-shot NLG Evaluation through Pairwise Comparisons using Large Language Models. arXiv:2307.07889. Opened via the arXiv API (abstract read).
- Qin, Z., Jagerman, R., Hui, K., Zhuang, H., Wu, J., Yan, L., et al. (2023). Large Language Models are Effective Text Rankers with Pairwise Ranking Prompting. arXiv:2306.17563. Opened via the arXiv API (abstract read).
- Shetty, P. P., Balakrishnan, A., Xu, M., Xi, X., & Yu, Z. (2026). Story Point Estimation Using Large Language Models. arXiv:2603.06276. Opened via the arXiv API (abstract read).
- Bradley, R. A., & Terry, M. E. (1952). Rank Analysis of Incomplete Block Designs: I. The Method of Paired Comparisons. *Biometrika*, 39, 324ff. DOI 10.2307/2334029. Opened: Crossref record (metadata only).

**Cheapest test.** 150 fresh tasks × 4 anchors × 2 orders (to cancel position bias) = 1,200 calls on the cheapest model. Anchors are taken from the same project's past tasks, spread across the label range. Fit the Bradley–Terry scale on the anchors' known labels, then snap to the project's point scale.

**What a PASS lets the paper claim.** "The plateau is partly a problem of how the question is asked: relative judgments carry signal that absolute estimates waste." A FAIL that agrees with Shetty et al. is still worth one paragraph, as an independent replication of their negative result.

## 6. Conformal prediction intervals instead of the model's stated range

**Hypothesis.** A split-conformal 80% interval around the model's log2 estimate, calibrated separately for each project, covers 76-84% of fresh tasks. Making its width depend on one $0 feature, the log2 spread of the 8 example labels, gives intervals at least 10% narrower on average with the same coverage. Falsified if coverage on fresh tasks falls outside 76-84%, or if the adaptive version is not narrower.

How this differs from what was ruled out: the stated range failed as a **risk signal**. Here the model's range is not used at all. The interval comes from past residuals and carries a coverage guarantee. The width feature is the spread of the example labels, not agent spread, so it does not duplicate the main session.

**Why it might work.** Conformal prediction gives intervals with guaranteed finite-sample coverage for any black-box model, with no assumptions about the error distribution. Angelopoulos and Bates is the practical guide. Romano et al. show that plain conformal intervals can be needlessly wide because their width barely varies across inputs. Their conformalized quantile regression adapts the width and keeps the guarantee.

- Angelopoulos, A. N., & Bates, S. (2021). A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification. arXiv:2107.07511. Opened via the arXiv API (abstract read).
- Romano, Y., Patterson, E., & Candès, E. J. (2019). Conformalized Quantile Regression. arXiv:1905.03222. Opened via the arXiv API (abstract read).

**Cheapest test.** $0. Calibrate on the old 450 and test on the fresh 450, then leave one project out. Report coverage and mean width in story-point units, for example "80% of tickets land within ×1.9 of the estimate". Report the same for the model's stated range (its coverage only, not its use as a signal).

**What a PASS lets the paper claim.** "The model cannot give a better single number, but it can give an honest range with known coverage." Planners can use that directly, for example as a sprint buffer.

## 7. Learning to defer: which tickets to hand back to humans, under a fixed review budget

**Hypothesis.** A small model fitted to predict the LLM's absolute residual from features we already have can choose which tasks to send to humans. Using 20% deferral, it lowers the error on the kept 80% by at least 0.05 log2 relative to random deferral, on fresh tasks. The features are project, text length, the spread of the example labels, the LLM's distance from T1, and the stated range. Falsified if the interval for the gain includes zero.

How this differs from the main session: agent spread is a single signal. This learns a deferral rule from several cheap signals, and it can include agent spread as one input once the main session reports. Its value is the comparison: does a learned rule beat agent spread alone?

**Why it might work.** Madras et al. show that a model which knows a human decision-maker is downstream should learn when to "pass". Doing so improves the combined system's accuracy, even if the model's own accuracy gets worse. Mozannar and Sontag give a consistent way to learn a predictor together with a rule for deferring to an expert. Denis et al. extend the reject option to regression. With a fixed rejection rate, the best rule abstains where the estimated conditional variance is highest, which is exactly the residual model proposed here. Bansal et al. warn that human-AI teams reach better-than-either performance only sometimes, and that explanations made people accept AI advice whether or not it was right.

- Madras, D., Pitassi, T., & Zemel, R. (2017/2018). Predict Responsibly: Improving Fairness and Accuracy by Learning to Defer. arXiv:1711.06664. Opened via the arXiv API (abstract read).
- Mozannar, H., & Sontag, D. (2020). Consistent Estimators for Learning to Defer to an Expert. arXiv:2006.01862. Opened via the arXiv API (abstract read).
- Denis, C., Hebiri, M., & Zaoui, A. (2020). Regression with reject option and application to kNN. arXiv:2006.16597. Opened via the arXiv API (abstract read).
- Bansal, G., Wu, T., Zhou, J., Fok, R., Nushi, B., & Kamar, E. (2020/2021). Does the Whole Exceed its Parts? The Effect of AI Explanations on Complementary Team Performance. arXiv:2006.14779. Opened via the arXiv API (abstract read).
- Background only, for the main session's framing: Geifman, Y., & El-Yaniv, R. (2017). Selective Classification for Deep Neural Networks. arXiv:1705.08500. Opened via the arXiv API (abstract read).

**Cheapest test.** $0. Fit on the old 450 and test on the fresh 450. Plot error against coverage (100% down to 50%) for the learned rule, agent spread alone, example-label spread alone, and random. We have no real human estimates, so state that the deferred tasks are scored only on how much error they remove from the kept set, not on how well a human would do on them.

**What a PASS lets the paper claim.** "Even when the model's typical error cannot be lowered, a cheap rule can choose the 20% of tickets where humans should not trust it." That is a deployable triage rule.

## 8. The LLM as one voter in planning poker: anchoring risk (needs humans)

**Hypothesis.** When developers see the LLM's estimate before they vote, their estimates move toward it. The weight given to the advice is at least 0.3, and it is as large when the LLM is wrong by ≥ 1 log2 as when it is right. Falsified if the weight of advice is below 0.15, or if it is clearly smaller when the LLM is wrong.

**Why it might work.** Effort estimates are strongly pulled by numbers shown beforehand. Shepperd, Mair and Jørgensen measured a robust d of 1.19 for anchors on professional developers, and a de-biasing workshop only cut it to 0.72. Løhre and Jørgensen report strong numerical-anchor effects on effort estimates (metadata only: I could not reach the abstract). Bansal et al. found that explanations raised acceptance of AI advice regardless of whether it was correct. Vodrahalli et al. (over 1,100 participants) found that once people heed advice, they use AI and human advice in the same way. With our model's error at about 0.60 log2, an anchored team could get worse, not better. This is also the most likely real-world deployment.

- Shepperd, Mair & Jørgensen (2018), arXiv:1804.03919, as above.
- Løhre, E., & Jørgensen, M. (2016). Numerical anchors and their strong effects on software development effort estimates. *Journal of Systems and Software*, 116, 49-56. DOI 10.1016/j.jss.2015.03.015. Opened: Crossref record (metadata only, no abstract reachable).
- Vodrahalli, K., Daneshjou, R., Gerstenberg, T., & Zou, J. (2021). Do Humans Trust Advice More if it Comes from AI? An Analysis of Human-AI Interactions. arXiv:2107.07015. Opened via the arXiv API (abstract read).
- Bansal et al. (2021), arXiv:2006.14779, as above.

**Cheapest test.** No LLM calls, since we reuse existing answers, but it needs people. Pilot: 8-12 developers, 20 TAWOS tickets, a within-subject design. Each person estimates 10 tickets with the LLM's number shown and 10 without, with the sets counterbalanced. Pick tickets where the LLM is right and wrong in equal numbers. Measure the weight of advice: (final − own prior) / (LLM − own prior). One hour per person.

**What a PASS lets the paper claim.** "Adding an LLM to planning poker is risky: its estimates anchor teams about as strongly when wrong as when right." That is a safety-of-use result that follows directly from "the model is no better than the team". The literature suggests a PASS is likely, so this is a confirmation study, not a discovery.

---

## Ranked shortlist (value / cost)

1. **Noise-ceiling accounting (Direction 1).** $0, about one hour. It fixes the "half is noise" number, which is probably closer to a third, and gives a fair effect size. Every other result depends on it.
2. **Within-project ranking accuracy (Direction 4).** $0. It is the best candidate for the one positive practical result: the LLM orders tickets well, even though its absolute points do not beat T1. If it passes, Direction 5 becomes worth its 1,200 calls.
3. **Model more consistent than the team (Direction 2), plus the label audit (Direction 3).** $0 if pairs overlap with existing answers, otherwise about 2,000 cheap calls. Both use the same R1 near-duplicate graph, so run them together. Conformal intervals (Direction 6, $0) are a close fourth and the easiest practical add-on.

## Honest framing (5 lines)

Groups of LLM agents did not beat one agent at story points, because their errors are 0.83-0.96 correlated, even across model families. This is a clean, pre-registered negative result.
A measured label-noise floor (about 0.2 log2 per label, from the team's own near-duplicates) puts the 0.60 error in context: part of the error cannot be removed by any estimator, and published predictors show the same low ceiling.
Against that floor, the model closes a modest, quantified share of the reducible gap over a strong median-of-examples baseline. It is useful where planning needs it (ordering tickets, consistency, honest ranges), not as a source of absolute points.
The practical message is to use one LLM as a consistent second opinion and label auditor, with conformal ranges and a deferral rule, and not as a crowd, a replacement, or an unblinded voter in planning poker.
Every claim is limited to six open-source TAWOS projects, and the noise floor is an estimate from near-duplicates, not from true re-estimates.
