# Проверка источников и заметки по статьям (2026-12-02)

## Таблица проверки

Каждая строка проверена по адресу из третьего столбца. Строка 1 в сырой проверке (`_verify-raw.md`) была MISMATCH только потому, что в заявке Letta стояла как автор. Название совпадает, авторы Kevin Lin и др., поэтому VERIFIED.

| # | Claimed | URL Fetched | Actual Title / Author / Year | Verdict |
|---|---------|------------|------------------------------|---------|
| 1 | "Sleep-time compute" (Letta, 2025) | https://export.arxiv.org/abs/2504.13171 | Sleep-time Compute: Beyond Inference Scaling at Test-time / Kevin Lin / 2025 | VERIFIED (title matches; authors Kevin Lin et al., letta-ai repo) |
| 2 | MetaGPT | https://export.arxiv.org/abs/2308.00352 | MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework / Sirui Hong / 2023 | VERIFIED |
| 3 | ChatDev (Communicative Agents for Software Development) | https://export.arxiv.org/abs/2307.07924 | ChatDev: Communicative Agents for Software Development / Chen Qian / 2023 | VERIFIED |
| 4 | Easley & Kleinberg, chapter 16 "Information Cascades" | https://www.cs.cornell.edu/home/kleinber/networks-book/ | Networks, Crowds, and Markets; Chapter 16: Information Cascades | VERIFIED |
| 5 | Hegselmann & Krause 2002, "Opinion dynamics and bounded confidence models, analysis, and simulation" | https://www.jasss.org/5/3/2.html | Opinion dynamics and bounded confidence: models, analysis and simulation / Rainer Hegselmann, Ulrich Krause / 2002 | VERIFIED |

## Заметки по статьям (шаблон из 5 строк)

## 1. 2606.00820

- Exact title: Not All Flips Are Conformity: Decomposing Stance Convergence in Multi-Agent LLM Debate
- First author: Xiqi Hao
- Year: 2026 (submitted May 30, 2026)
- URLs fetched: https://arxiv.org/abs/2606.00820 and https://arxiv.org/html/2606.00820
- Sample size: primary MMLU-Pro, 1,040 disagreement questions, 5,200 agent-question pairs (from 4,900 questions). Cross-check on GPQA-Diamond (105 questions), BBEH, AGIEval (Appendix B.3). Information-gradient experiment: 500 target anchors from 100 question clusters (Sec 5.2).
- Models: GPT-4o (temperature 0, five agents) as primary. Replication on DeepSeek-V4-Flash and Qwen3-Plus (Appendix B.2). GPT-5.4 used for material generation.

Template:
- Гипотеза одной фразой: Смена ответа агента после просмотра ответов коллег в multi-agent debate — это несколько разных механизмов (reconsideration instability, strict conformity, reasoning-only adoption), поэтому одной convergence нельзя судить о качестве дебатов.
- С чем сравнивают: self-reflection (no-peer, повторный запрос без информации от коллег); stance-only (только ответы коллег, без рассуждений); full reasoning (ответы с рассуждениями). Один и тот же Round 0 ответ идёт во все три условия.
- Метрика: strict-conformity rate; переходы C→W, W→C, W→W; majority-vote accuracy; support-standardized adoption rates. Для всех — question-clustered bootstrap CI (20,000 resamples, seed 20260921). Заголовочные числа: 37% пар меняются и без peer-информации; около 29% стабильных пар принимают ответ коллег; full reasoning не даёт прироста majority-vote над self-reflection при +57% токенов.
- Чего из 7 пунктов нет: есть п.1 (гипотеза), п.2 (self-reflection как дешёвый baseline), п.3 (self-reflection по сути плацебо той же формы, но это no-peer контроль, а не контроль по длине/форме текста), п.4 (paired по Round 0), п.5 (bootstrap CI). Нет п.6: явного GO/NO-GO критерия и preregistration не найдено. П.7 неясен: exploratory-анализы частично помечены в appendix, но не все основные анализы заданы заранее; RQ2 использует susceptibility-selected выборку, и авторы прямо пишут, что это не оценка по популяции.
- Что беру себе: (a) контроль no-peer self-reflection как плацебо — для 5 агентов прогонять оценку story points повторно без чужих оценок, чтобы отделить шум перезапроса (у них 37%) от влияния коллег; (b) разложение смены оценки на направления (ближе к истине / дальше / между неверными) вместо одной "сошлись"; (c) paired design на одном и том же первом ответе; (d) question-clustered bootstrap по задачам, фиксированные число ресэмплов и seed; (e) помечать отобранные подвыборки как не популяционные оценки; (f) сравнивать majority/median-оценку с токенами — полные рассуждения могут не окупаться.

## 2. 2411.00640

- Exact title: Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations
- First author: Evan Miller
- Year: 2024 (submitted November 1, 2024)
- URLs fetched: https://arxiv.org/abs/2411.00640 and https://arxiv.org/html/2411.00640
- Sample size: эмпирической выборки нет. Рекомендация — не менее 1,000 вопросов (Sec 5), формулы для расчёта нужного N (Equation 9). Реальные данные только в Table 4 (Anthropic-модели на DROP, RACE-H, MGSM).
- Models: в примерах вымышленные модели ("Galleon", "Dreadnought"); в Table 4 внутренние модели Anthropic (конкретные названия в прочитанном не получены).

Template:
- Гипотеза одной фразой: Evals — это эксперименты, вопросы — случайная выборка из "super-population", поэтому к результатам надо применять обычную статистику (стандартные ошибки, CI, power analysis), а не сравнивать одиночные числа.
- С чем сравнивают: это методическая статья, эмпирических baselines нет; сравнение моделей показано на вымышленном примере (Galleon vs Dreadnought на MATH, HumanEval, MGSM) и в Table 4 на реальных данных.
- Метрика: standard error of the mean (CLT), clustered standard errors для зависимых вопросов, 95% CI, z-scores, Minimum Detectable Effect (MDE) для power analysis.
- Чего из 7 пунктов нет: п.1 гипотеза — не одна проверяемая, а установка "evals are experiments". П.2 и п.3 — неприменимо (нет эксперимента с интервенцией; placebo автор не обсуждает). П.4 paired comparison есть (Sec 4.2). П.5 CI есть повсюду. П.6 GO/NO-GO и preregistration не обсуждаются (MDE/power даёт основу, но порог решения не фиксируется). П.7 post-hoc — явной маркировки exploratory нет, затронуто лишь косвенно.
- Что беру себе: (a) clustered SE, если задачи или оценки одного агента зависимы (у вас — агенты на одних и тех же задачах); (b) paired differences между условиями на одних задачах для уменьшения дисперсии; (c) power analysis и MDE до запуска: сколько задач нужно, чтобы увидеть эффект плацебо vs. вмешательство, и заранее зафиксировать его как порог GO/NO-GO; (d) считать CI по задачам, а не по агентам или прогонам, и всегда писать CI, а не одно число.

Оговорка: тексты прочитаны через WebFetch, у 2606.00820 не прочитан хвост приложения. «Нет» значит «не найдено в прочитанном».
