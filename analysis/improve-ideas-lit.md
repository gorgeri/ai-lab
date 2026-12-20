# Ideas to reduce the estimation error: literature check (2026-12-03)

Scope: methods with published evidence that could lower |log2(estimate/true)| on our 450 TAWOS tasks, ranked by expected gain per dollar. Every reference below was opened today (arXiv API or Crossref). "Abstract read" means I saw the abstract or full text; "metadata only" means I confirmed title, authors and venue but did not read the result.

## Read this first: the ceiling is low

Published story-point predictors carry little signal. Shetty et al. report average Pearson correlations of about 0.38 (zero-shot) to 0.45 (few-shot) for DeepSeek across 16 projects. Khan et al. report 0.34 Spearman for a trained model. Tawosi et al. found that Deep-SE beats the plain median baseline with significance in only 8 of 42 cases and conclude that "semantic similarity is not enough". With signal this weak, pulling estimates toward the typical size is the statistically correct behaviour, not a defect. A realistic total gain from everything below is 5-10%, not 30%.

Simple arithmetic used below (standard result, e.g. Clemen 1989): averaging n equally good estimators whose errors correlate ρ leaves a share (1+(n-1)ρ)/n of the error variance. For n=5: ρ=0.87 leaves 90%, ρ=0.60 leaves 68%.

## Top 5 ideas

### 1. Stack what we already have (cost: $0)

**What.** Fit a small regression in log2 space that combines the DeepSeek median, the Sonnet median, the "median of 8 examples" calculator and the project median, then snap to the project scale. Fit it to minimise absolute error and evaluate leave-one-project-out.

**Evidence.** Stacking (training a second model on the outputs of the first ones) is Wolpert 1992. Clemen 1989 reviews decades of forecast combination showing that combining helps most when errors are weakly correlated. No paper I found tests this on LLM story points, so the effect size here is unknown.

**Why it fits our failure mode.** Our least correlated pair is agent vs calculator (0.6), not agent vs agent (0.87) or model vs model (0.84). The intercept also removes the +0.2 log2 bias, which alone is worth roughly 3% of the error (my estimate, assuming roughly normal errors with spread 0.8).

**Cost.** Zero API calls. `recalib.py` already does an exploratory version; the missing part is a pre-registered test on tasks not used for fitting.

**Falsify.** Pre-register: fit on 5 projects, test on the 6th, rotate. GO if the mean paired difference against the plain 5-repeat median is at least 0.02 with a task-clustered bootstrap 95% interval excluding zero. Otherwise NO-GO.

### 2. Give each agent different examples, then take the median (cost: about $1)

**What.** Instead of 5 repeats of one prompt, run 5 agents that each see a different set of 8 examples (most recent, most similar, range-covering, two random older draws). Aggregate by median.

**Evidence.** Khalifa et al. split demonstrations into buckets and combine predictions; best variant beats plain concatenation by up to 2.4 average points on 12 language tasks. Niimi reports that example choice plus more output diversity cuts RMSE by 10.5% against random one-shot selection in an LLM ensemble. Pitis et al. show that prompt ensembles built from different few-shot sets beat single-prompt self-consistency on GSM8k and AQuA. Wood et al. prove that diversity is a real term in ensemble error, but one to trade off, not to maximise. None of these is a regression task on story points.

**Why it fits.** Our repeats are near-copies (n_eff about 1.1) because they read the same 8 examples. The example set is the only input we can change cheaply, and the calculator result shows it drives a large share of the error.

**Cost.** 450 x 5 calls on DeepSeek Flash.

**Falsify.** Two rules, both required. (a) Mean pairwise error correlation between members falls below 0.75. (b) Ensemble median beats the same-prompt 5-repeat median by at least 0.02, bootstrap interval excluding zero. If (a) holds and (b) fails, diversity was bought with worse members.

### 3. Better examples: cover the scale, add similar tasks, use more than 8 (cost: under $1)

**What.** Replace "8 most recent" with examples chosen to span small, medium and large tickets, optionally mixed with the nearest past tasks by text similarity, and test 16-24 examples.

**Evidence, for.** Liu et al. (KATE): retrieving semantically similar examples consistently beats random selection for GPT-3. Shetty et al.: few-shot examples covering a broad range of point values beat examples matching the most frequent values, on average across four LLMs. Tawosi, Alamir and Liu: searching for the best example set improved MAE by 59.34% on three datasets, but against zero-shot only. Vacareanu et al.: LLM regression from in-context examples keeps improving as examples are added.

**Evidence, against.** Maha et al. tested retrieval-augmented story-point estimation on 23 projects with two embedding models and found no statistically significant advantage over baselines. Tawosi et al. (replication) conclude similarity alone does not separate stories by size. Analogy-based estimation (Shepperd and Schofield 1997) is the classical version of this idea; I verified metadata only.

**Why it fits.** Range-covering examples show the model what a large ticket looks like, which targets the underestimation of large tasks directly. Pure similarity retrieval is the weaker half of this idea.

**Cost.** 450 calls per variant. Similarity by TF-IDF or a small CPU sentence encoder. Retrieve only tasks created before the target task, otherwise the result leaks.

**Falsify.** GO if a variant beats "8 most recent" by at least 0.03, interval excluding zero, and the slope of estimate on true size (log2) moves toward 1. Three variants, so require the same sign in at least 5 of 6 projects.

### 4. Add a third and fourth model family, but select (cost: $1-3)

**What.** Add two cheap models from other providers and average only those that pass a quality bar on a held-out slice.

**Evidence.** Schoenegger et al.: a crowd of 12 LLMs was statistically indistinguishable from 925 human forecasters on 31 questions. Mannes, Soll and Larrick: averaging a few selected good judges often beats the whole crowd (metadata only). Against: Kim et al. measured over 350 LLMs and found substantially correlated errors, with larger and more accurate models correlating most, even across providers.

**Why it fits, weakly.** We already measured 0.84 between two unrelated models. The arithmetic gives at most about 4% from averaging two such models, and Kim et al. predict the same for further models.

**Falsify.** NO-GO immediately if a new model's error correlation with DeepSeek is above 0.8 on the first 100 tasks. Otherwise the rule from idea 2.

### 5. Ask for comparisons instead of a number (cost: about $1)

**What.** One ensemble member answers "is this task bigger or smaller than example X" for each example and the estimate is placed between its neighbours. This is a different output format, used as a diverse member, not a replacement.

**Evidence.** Shetty et al.: comparative judgments used as few-shot examples improve correlation over zero-shot for all four models, but LLMs do not predict comparisons more easily than direct points. Khan et al.: a model trained on comparisons reaches 0.34 Spearman, similar to regression.

**Why it might fit.** It removes the scale-anchoring step where the +0.2 bias may enter. Evidence is thin; lowest rank.

**Falsify.** Useful only if its error correlation with the direct-number agent is below 0.7 and adding it to the idea 2 ensemble improves error by at least 0.01.

## Verified references

Abstract or full text read:
- Shetty et al., Story Point Estimation Using Large Language Models. arXiv:2603.06276
- Maha et al., Agile Story-Point Estimation: Is RAG a Better Way to Go? arXiv:2604.03443
- Tawosi, Moussa, Sarro, Agile Effort Estimation: Have We Solved the Problem Yet? Insights From a Replication Study. arXiv:2201.05401, DOI 10.1109/TSE.2022.3228739
- Tawosi, Alamir, Liu, Search-based Optimisation of LLM Learning Shots for Story Point Estimation. arXiv:2403.08430
- Khan et al., Efficient Story Point Estimation With Comparative Learning. arXiv:2507.14642
- Bui et al., An LLM-based multi-agent framework for agile effort estimation. arXiv:2509.14483
- Liu et al., What Makes Good In-Context Examples for GPT-3? arXiv:2101.06804
- Khalifa et al., Exploring Demonstration Ensembling for In-context Learning. arXiv:2308.08780
- Pitis et al., Boosted Prompt Ensembles for Large Language Models. arXiv:2304.05970
- Niimi, Stable LLM Ensemble: Interaction between Example Representativeness and Diversity. arXiv:2510.13143
- Lau et al., Dipper: Diversity in Prompts for Producing LLM Ensembles in Reasoning Tasks. arXiv:2412.15238
- Wood et al., A Unified Theory of Diversity in Ensemble Learning. arXiv:2301.03962
- Kim et al., Correlated Errors in Large Language Models. arXiv:2506.07962
- Schoenegger et al., Wisdom of the Silicon Crowd. arXiv:2402.19379
- Halawi et al., Approaching Human-Level Forecasting with Language Models. arXiv:2402.18563
- Vacareanu et al., From Words to Numbers: Your LLM Is Secretly A Capable Regressor. arXiv:2404.07544

Metadata only (title, authors, venue confirmed; claims about content are from memory and unverified):
- Satopää et al. 2014, Combining multiple probability predictions using a simple logit model. DOI 10.1016/j.ijforecast.2013.09.009
- Baron et al. 2014, Two Reasons to Make Aggregated Probability Forecasts More Extreme. DOI 10.1287/deca.2014.0293
- Wolpert 1992, Stacked generalization. DOI 10.1016/S0893-6080(05)80023-1
- Clemen 1989, Combining forecasts: A review and annotated bibliography. DOI 10.1016/0169-2070(89)90012-5
- Mannes, Soll, Larrick 2014, The wisdom of select crowds. DOI 10.1037/a0036677
- Davis-Stober et al. 2014, When is a crowd wise? DOI 10.1037/dec0000004
- Shepperd, Schofield 1997, Estimating software project effort using analogies. DOI 10.1109/32.637387
- Fu, Tantithamthavorn, GPT2SP. DOI 10.1109/TSE.2022.3158252
- Choetkiertikul et al., A Deep Learning Model for Estimating Story Points (Deep-SE). arXiv:1609.00489, DOI 10.1109/TSE.2018.2792473
- Tawosi, Moussa, Sarro 2024, replication of the GPT2SP study. DOI 10.1109/SANER60148.2024.00111
- Tawosi, Al-Subaihin, Sarro 2022, Investigating the Effectiveness of Clustering for Story Point Estimation. DOI 10.1109/SANER53432.2022.00101
- Tawosi et al., A Versatile Dataset of Agile Open Source Software Projects (TAWOS). arXiv:2202.00979

## Looks good, likely will not help here

- **Extremizing / de-shrinkage (Baron, Satopää).** These papers are about probability forecasts from people who hold different private information (from memory, unverified). Our agents share one prompt, so there is no hidden information to recover. With correlations to truth near 0.4, stretching estimates away from the centre should raise absolute error. If idea 1 is run, the fitted slope answers this for free: a slope at or below 1 kills extremizing.
- **More repeats of the same prompt (self-consistency, "more agents").** Already measured: ρ=0.87-0.96, nothing left to average out.
- **Stronger model.** Already measured; Kim et al. add that stronger models err more alike.
- **Discussion, leader, layered agents (Mixture-of-Agents, Bui et al.).** Bui et al. claim gains for a multi-agent estimator, but our own runs show discussion halves diversity without lowering error.
- **Personas or prompt paraphrases (Dipper-style).** Dipper's gains are on math reasoning with small models. Our personas changed nothing; wording changes do not change information.
- **Fine-tuned text models (Deep-SE, GPT2SP).** Need training per project and, per the Tawosi replication, rarely beat the median baseline.
- **Pure similarity retrieval alone.** See Maha et al. and Tawosi et al. under idea 3.
