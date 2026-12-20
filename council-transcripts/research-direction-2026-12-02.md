# LLM Council: research direction until 20 Dec (2026-12-02)

Lenses: default 5, sonnet, local-only tool policy. Language: Russian.

## Framed question

David is a backend developer (Laravel/PHP, Python), no ML degree, about 6-8 h per week, cheap API budget (tens of dollars). He wants to get into AI research: Anthropic Fellows, MATS, research engineer. Long-term interest: "universes of agents". He meets an academic researcher who offered to help him publish; something is due 20 December 2026 (18 days from now, format still unknown). A startup working closely with Anthropic is interested in him, but he lacks publications or a PhD.

Results so far, all on LLM agents estimating story points (TAWOS dataset, |log2| error), with placebo controls, paired comparisons, bootstrap CIs and pre-registration:
1. 450 tasks, deepseek flash: 5 agents with persona "lore" are 7% worse than 5 repeats of the same model (95% CI 2-13%); a length-matched placebo gives the same result. The model beats a no-model calculator by 12%.
2. Agent errors correlate at 0.86-0.87, i.e. about 1.1 independent voices out of 5. Lore barely changes that (0.862 vs 0.872).
3. Exploratory: "pessimist" and "skeptic" traits push estimates up.
4. Pre-registered: a leader agent that reads the 5 answers is no better than the median (-2%, CI -5% to +1%); its errors correlate 0.95 with the median. NO-GO.
5. Sprint Sim (iterated planning poker, mixed DeepSeek/Qwen team, 400 tickets): discussion makes each agent more accurate but cuts diversity equally (Page decomposition), so the team does not improve (p=0.36). Pre-registered "sleep" memory consolidation (compress lessons into 60-word rules) does not beat raw last-3 lessons (+0.115 MAE, CI -0.065 to +0.285), NO-GO. Exploratory: memory lowers error correlation from 0.77 to 0.65-0.72.
6. Closest prior work: arXiv 2606.00820 "Not All Flips Are Conformity" (multi-agent debate, decomposes stance changes; replicated on DeepSeek-V4-Flash) already covers about two thirds of his original idea.
7. He also prepared (not yet submitted) a small open-source fix for UK AISI's inspect_ai eval framework.

Candidate directions for the next 18 days and to pitch to the researcher:
(a) "What actually makes LLM agent errors independent?" — test different models / different context / different information vs persona lore.
(b) Memory as a source of independence — test the exploratory finding from point 5 with its own pre-registration.
(c) Replicate his design (placebo, paired, CIs) on the task from 2606.00820.
(d) Write up the existing negative results as a short workshop paper "Persona diversity does not buy independent errors" now, and run nothing new.
(e) Focus on open-source contributions to eval tooling instead of a paper.

Decision: which ONE direction should David pitch to the researcher and pursue until 20 December, and why? What is the single first step?

## Advisor responses (condensed by the chairman for blind review; the full texts are in the session transcript)

**Response A:**
Выбор: (d) как основа + одна маленькая новая проверка из (a), не (b). Данных на три отрицательных результата (лор, лидер, сон) с пререгом, плацебо и CI хватает; не хватает только текста. Новый эксперимент плюс текст в ~18 часов не влезает. (b) — новая пререга и прогон, exploratory-находка на одном прогоне хрупкая. (c) — чужая территория. (e) не публикация, но PR в inspect_ai отправь отдельно (1-2 ч). Чистая (d) — чистый негатив; добавить одну дешёвую проверку (a): сменить модель при том же промпте (DeepSeek vs Qwen, 450 задач, 5 агентов), 1-2 дня и пара долларов; если корреляция упадёт с 0.86 — позитивный результат в заголовке. План: дни 1-2 написать исследователю и спросить формат; 3-5 model-swap с пререгом; 6-14 текст 4-6 страниц с Page decomposition; 15-18 правка. Вырезать: сон (строка в future work), traits (exploratory), «вселенные агентов». Первый шаг: Telegram исследователю — три факта и вопрос о формате и объёме.

**Response B:**
Главный изъян: выбираешь направление, не зная формата дедлайна. Первый шаг — спросить исследователя. 18 дней × 6-8 ч ≈ 15-20 ч: (a) и (b) нереалистичны, (c) требует освоить чужой сетап. Конфаунд: корреляция 0.86 может быть не «зависимостью агентов», а шумом разметки TAWOS: если истинная оценка плохо определена, у всех агентов общая ошибка относительно метки — это даёт высокую корреляцию даже у независимых оценщиков. Нет noise ceiling (например, согласие людей между собой) — без него «1.1 голоса» не защитить, а (a) и (b) на этом строятся. (b) стоит на exploratory без плацебо, рядом свежий NO-GO по сну. (c) — нулевая новизна. (e) — не публикация. (d) реалистичнее всего, но опасна: одна задача, одна модель, один датасет; заголовок шире данных. Вердикт: (d), но только с проверкой noise ceiling и сужением заголовка; ничего нового, кроме этой проверки.

**Response C:**
Питчить (a), но как измерительный инструмент. Самое недооценённое — «~1.1 независимых голоса из 5» (N_eff): переносится на любую мультиагентную систему. Предложить простую метрику «сколько реально независимых агентов» и показать, что персоны её не двигают — самостоятельный вклад, не перекрытый 2606.00820 (там смена позиций, а не независимость ошибок). Апсайд: N_eff как scorer для inspect_ai сливает (a), (d), (e) в один артефакт: воркшоп-статья (результаты 1-5 — готовый раздел «persona: null»), PR в UK AISI, строка в резюме. Нужно, чтобы вывод «корреляция из-за общей модели, а не промпта» подтвердился на разных семействах и разной информации: 3-4 условия на тех же 450 задачах, десятки долларов. Первый шаг: в течение суток одна страница исследователю: N_eff, дизайн 2×2 (модель × информация), результаты 1-5, и вопрос о формате 20 декабря; пререг после ответа.

**Response D:**
Не знаю область, реагирую на текст. Непонятно: persona lore, placebo, Page decomposition, NO-GO, pre-registered, TAWOS, |log2|, MATS, inspect_ai — внутренний жаргон; рецензент вне ниши споткнётся. Главная дыра — дедлайн неизвестного формата. Почти все семь результатов отрицательные — для постороннего это «ничего не получилось»; нигде не объяснено, почему негатив ценен. Единственное понятное и интересное — пункт 2: пять агентов ≈ 1.1 независимого голоса; это и есть заголовок; «persona lore» убрать из названия. «Вселенные агентов», стартап и (e) не связаны с остальным. Выбор: (d), переформулированная: «агенты ошибаются почти одинаково, и персонажи это не лечат», (a) как «что дальше». Первый шаг: одно письмо исследователю — что за дедлайн, формат, объём.

**Response E:**
Вы спрашиваете не то: выбор между (a)-(e) предполагает знание того, что сдаётся 20 декабря, а это неизвестно (в BRIEF и TASKS прямо помечено). Правильный вопрос: что уже законченный защищаемый результат и какой минимальный артефакт закрывает любой формат. На самом деле решается сигнал для трёх аудиторий: «этот человек строго отличает сигнал от шума и не обманывает себя» — это уже есть. (a) — новые прогоны на 15-20 ч и может снова быть нулём. (b) — строится на exploratory, самом слабом месте. (c) — вторичность. (e) — не отвечает исследователю. (d) — единственная не зависит от неизвестного, но «ничего не запускать» слишком жёстко, заголовок шире доказанного. Решение: (d) — короткий write-up, ядро 1, 2, 4, 5; память — явно exploratory. Первый шаг сегодня, 15 минут: исследователю три факта, строка про сон и три вопроса (что сдаётся, к какой дате черновик, соавтор из Беларуси).

## Letter → advisor map
A = Executor, B = Contrarian, C = Expansionist, D = Outsider, E = First Principles

## Rankings (all 5 compliant: each reviewer excluded its own response)
| Reviewer | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Contrarian | A | D | E | C |
| Expansionist | B | A | D | E |
| First Principles | B | C | A | D |
| Outsider | B | E | A | C |
| Executor | B | D | E | C |

| Advisor | Average rank | Rankings counted |
|---|---|---|
| Contrarian (B) | 1.00 | 4 |
| Executor (A) | 2.25 | 4 |
| Outsider (D) | 2.75 | 4 |
| First Principles (E) | 3.00 | 4 |
| Expansionist (C) | 3.50 | 4 |

## Verdict

**Where the council agrees.**
- 4 of 5 choose (d): write up the existing results and do not start a big new experiment.
- All 5 put the same first step first: ask the researcher what exactly is due on 20 Dec and in what format.

**Where it clashes.**
- The Expansionist wants (a), framed as an N_eff metric that could become an inspect_ai scorer.
- The others say it does not fit into 15-20 hours, and that it rests on an unverified number.

**Blind spots found in peer review.** Each point below was raised by 2 or more reviewers.
1. The 0.87 correlation may be shared label and task structure, not agent dependence. This is the Contrarian's point, and 4 of 4 rankers put it first. The chairman ran the free check: the agents' errors correlate 0.58 with a no-model calculator and 0.67 with task size. The concern is real, partially (`analysis/noise-check.md`).
2. Several NO-GO verdicts are really "underpowered": sleep has a CI from −0.065 to +0.285. The text should say "not detected", not "does not work".
3. The goal may not be a paper. Fellows, MATS and the startup read a public reproducible repo and a merged PR. The 20 Dec item may be an application.
4. It is not known what the researcher wants from co-authorship.

**Recommendation.** Write (d): a short, honest write-up of the existing results. The headline is about measured dependence of agent errors, narrowed to what is proven (one dataset, cheap models). The label-structure check goes in as a limitation. NO-GO results are worded as "not detected at this power". Next to it, publish a clean public repo, and send the inspect_ai PR after 7 Dec. No new experiments until the researcher answers about the format.

**The one thing to do first.** Send the researcher the brief and ask what is due on 20 Dec, in what format, and what he expects from co-authorship.
