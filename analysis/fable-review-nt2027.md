# Hostile review for NT-2027 (2026-12-08)

Scope: `paper/draft.md` (8,578 words) against `analysis/*-result.md`, `analysis/prereg-*.md`, run logs in
`lore-generator/runs/`, the venue call and AI policy (`analysis/nt2027-*.pdf`). Read-only; the only file written is
this one. Two numbers below (marked "recomputed") come from a throwaway script over the existing answer logs; no
model calls were made. The six arXiv IDs that looked newest ([8], [12], [17], [23], [25], [26]) were looked up on
export.arxiv.org: all exist with the cited titles and authors.

Verdict in one paragraph: the draft cannot go to NT-2027 as it stands, for two reasons that have nothing to do with
length. First, the project's own files and the paper's own text show that hypotheses, decision rules, interpretation
and prose were produced by AI, which the venue forbids. Second, the headline metric (correlation of signed errors,
n_eff) is partly a property of scoring against one noisy label and is over-read. Both are fixable, but the first one
is fixed by the author doing work, not by rewording.

Severity counts: 2 FATAL, 12 MAJOR, 5 MINOR. Total effort for an honest NT submission: roughly 45-60 hours of the
author's own time.

---

## FATAL

### F1. The project as executed breaches the venue AI policy, and the draft says so in print
**Where.** `paper/draft.md:204` ("decision rules were written by a separate model (Claude Fable)");
`analysis/fable-hypotheses-2026-12-05.md`, `fable-hypotheses-round2-2026-12-05.md` (H1-H5, R1-R5 proposed by a
model); `plateau-hypotheses-lit-2026-12-07.md`, `improve-ideas-lit.md`, `novelty-check-2026-12-07.md`,
`deep-research-ordering-2026-12-07.md` (idea generation); `prereg-rank-conformal-2026-12-07.md:4` ("Source of both
ideas: plateau-hypotheses-lit ... directions 4 and 6", so the paper's one positive result, ordering, came from an AI
list); every `*-result.md` section headed "Reading (written after the run)" (interpretation);
`noise-check.md:17` ("Suggested by the llm-council Contrarian"); `next-steps-2026-12-08.md:3` ("Drafts updated
(3.5.13, limitations, conclusion)"); `paper/draft.pre-academic.md` next to `draft.md` (AI restyling of the whole
text); preregs written seconds before runs (`leader-result.md:24`: prereg 21:28:54, run 21:29:43).

**Problem.** Policy section 3 forbids AI for "generating research ideas, hypotheses, or objectives", "producing or
interpreting research results", "generating methodologies, conclusions". Section 4 makes the author confirm that all
contributions, analyses, results and conclusions are "entirely their own". For the current draft that confirmation
would be false for Sections 3.5.6-3.5.13 at minimum, and for most of the prose. The Editorial Board "may request ...
a formal statement"; the paper itself contains the admission, and an AI-detector hit on a text this uniform is likely.
Using LLMs as the object of study is fine; using them as the researcher is what the policy excludes.

**Fix (the author must do these himself; no shortcut).**
1. Restrict the NT paper to what the author conceived: the question (independence of errors, not personas), the
   four-condition design A/B/P/N, the two-model run. Confirm from his own notes that these were his. Drop every
   experiment whose hypothesis came from an AI list (3.5.7-3.5.13, including ordering) from the NT paper.
2. Re-derive the analysis by hand: write his own short script (or a spreadsheet) that reads the answer logs and
   reproduces Table 1, Table 2 and rho. He must be able to explain bootstrap, Pearson and n_eff at the conference
   without notes.
3. Write the interpretation and conclusion from a blank page, in his own words, before any AI language pass. Keep
   the dated handwritten/typed draft. Then a grammar pass only.
4. Decide what he concludes. If he does not agree with a sentence, it goes.
5. Add a truthful AI-use statement: LLMs were the object of study; AI assistance was used for code and language
   editing. If he cannot truthfully limit it to that for a given section, that section does not belong in this
   venue. If the honest statement is broader than the policy allows, choose a venue whose policy permits disclosed
   AI assistance (arXiv, most ACM/IEEE venues) instead of signing the NT declaration.
6. Clarify the second author's contribution (authorship criteria); a supervisor name on AI-run work doubles the exposure.

**Effort.** 25-35 h (own analysis script 6-8, own text 12-16, statement and provenance notes 2, discussion with co-author 2).

### F2. The headline metric is inflated by construction and n_eff is over-read
**Where.** `draft.md:82` (definition), Table 3 (`:126-133`), abstract, conclusion (`:268`).

**Problem.** Signed error is log2(estimate) − log2(label). The term −log2(label) is common to every estimator, so
any two estimators that regress to a typical size correlate strongly with no shared model at all. The files show it:
`noise-check.md` gives T0-T1 (two model-free medians) 0.777 and agent error vs −log2(label) 0.673. With a single
noisy label the floor is not zero even for independent human raters: if rater noise equals label noise, their errors
against that label correlate about 0.5. So "0.87" must be read against a floor of roughly 0.5-0.78, and the
pre-registered "independence" thresholds (0.75 in `prereg-diverse` and `prereg-crossfamily`, 0.7/0.5 in
`prereg-sonnet`) have no derivation. Label distributions make it worse: in the seed-1 sample EVG labels are 1 or 2
in 74 of 75 tasks, DNN 1-3 in 71 of 75, so any estimator answering "2" produces the same error pattern.
n_eff = 5/(1+4rho) assumes zero-mean, equal-variance errors; here bias is +0.21/+0.23 log2 and most of the error is
shared bias, which no aggregation removes. Recomputed from the logs: partial correlation of repeat errors after
removing the label is 0.77 (DeepSeek) and 0.92 (Sonnet); within-task diversity is 9.8% of individual squared error
for DeepSeek and 3.4% for Sonnet. So the finding survives, but smaller and in different words: for DeepSeek,
averaging five answers does cut squared error by about 10% (0.908 to 0.819), which contradicts "five answers contain
approximately as much independent information as one".

**Fix.** Replace n_eff as the headline with the Krogh-Vedelsby/Page decomposition on the main run (individual MSE,
diversity, group MSE), already used for Sprint Sim. Report rho next to its floor: T0-T1, agent-T1, the partial
correlation given the label, and a simulated value for independent raters with the measured label noise. State
that thresholds were arbitrary. Report per-project rho.
**Effort.** 4-5 h, no model calls.

---

## MAJOR

### M1. Prompt language and model access are undisclosed or misreported
**Where.** `draft.md:55`, `:73-74`; `lore-generator/lore/tawos.py` (PROMPT), `analysis/sonnet_run.py:10,29`.
**Problem.** The whole prompt, the personas and the answer format are Russian ("Ты оцениваешь задачу...",
"ОЦЕНКА/ДИАПАЗОН/ПОЧЕМУ"); the tasks are English. The paper never says so and quotes the system line in English
("You are an experienced developer estimating tasks") although the real one is "Ты опытный разработчик и оцениваешь
задачи." A reviewer who opens the logs will call this misreporting; persona effects in a mixed-language prompt may not
transfer. Sonnet was called through `claude -p --model sonnet` (an alias, no pinned snapshot, no temperature, CLI
harness); DeepSeek B had no system prompt, Sonnet B had one. "Truncated to a fixed length" hides the numbers (300
words for the task, 120 per example, 40 per title). The six projects are "the six largest of 23" (`tawos.build_tasks`)
and the data are the Tawosi 23-project CSVs from the LHC-SE repository, not the full TAWOS database cited as [20].
**Fix.** State all of this in Section 3. Run an English-prompt replication of B and P on 150 tasks with DeepSeek
(about 0.6 USD) and report rho and P vs B. Give exact model IDs and access dates. Cite the right dataset source.
**Effort.** 4 h.

### M2. "Pre-registered" is not verifiable, and one registration is a reconstruction
**Where.** `draft.md:33`, `:84`, `:187`; `analysis/prereg-confirm-2026-12-05.md:1`; project has no git history.
**Problem.** Registrations are local files with no external timestamp, written by the same assistant that ran the
experiment, in one case 49 seconds before launch. `prereg-confirm-2026-12-05.md` opens with "RECONSTRUCTED, NOT THE
ORIGINAL ... overwritten by mistake ... rewritten afterwards from confirm_stats.py and confirm-result.md"; the paper
says the rules "were fixed before the first model call" and does not mention this. The reconstructed text states
H2 as "C_S beats R", while `confirm-result.md` and the paper test c1 − S1. Citing Nosek et al. [22] for this
practice invites the objection.
**Fix.** Call it "decision rules written before each run (internal, not externally timestamped)". Disclose the
reconstruction in one sentence. From now on: git repo, commit the rule file before the run, cite the hash; OSF for
anything in the extended paper. Publish the archive.
**Effort.** 2 h.

### M3. Null results are read as "no effect"; the data do not contradict the gain theory predicts
**Where.** `draft.md:116` ("did not produce a detectable gain"), `:147`, `:153`, conclusion; `lore/stats.py`.
**Problem.** With rho = 0.87 the decomposition predicts about 10% lower squared error for the mean of five. The
observed B vs A for DeepSeek is +4% in absolute error with interval −1% to +9%: compatible with the predicted gain.
"Sonnet is not more accurate than DeepSeek" rests on −1% (−9% to +6%). `sonnet-result.md` itself says 265-388 tasks
are needed to see a 10% gain, i.e. the study is barely powered for 10% and blind below it. Also A is the first of
the five B answers, so B vs A compares a set with its own member. No smallest effect of interest is stated in the
paper, although the code has one (THRESHOLD = 0.10).
**Fix.** State the smallest effect of interest (10%) in the method, and report what each interval excludes ("a gain
above 9% is excluded"), not "no gain". Add an MSE column with mean aggregation. Use a sixth independent answer, or
answers 2-5 vs answer 1, for the B vs A comparison.
**Effort.** 3 h.

### M4. Multiplicity and reuse of the same samples
**Where.** 20 `prereg-*.md` files, more than 40 decision rules; Bonferroni applied once (`draft.md:187`).
**Problem.** The only "harm" claim (personas −7%, upper bound −2%, DeepSeek only, not replicated on Sonnet) does not
survive any correction, yet the abstract and conclusion state it. Seed 2 answers were analysed at least eight times
before the ordering rule was written (`confirm`, R2, R3, R4, R5, spread-triage, bias correction, calibration); the
"registration" of ordering on seed 2 is therefore not blind. The 16-example "GO" that failed on seed 3 is the
paper's own demonstration of the problem. All three samples come from the same six projects, so "replication" means
new tasks, not new teams.
**Fix.** Say how many rules were tested in total. Present the persona harm as "worse on one model, not replicated".
For ordering, treat seed 3 as the only confirmatory sample (the effect, +20.6 points with interval 13.2-28.0, is
large enough to survive). One table in the arXiv version listing every test and outcome.
**Effort.** 2 h.

### M5. Ordering result: weak baselines chosen, a stronger one in the author's own files is omitted
**Where.** `draft.md:232-238`, abstract ("approximately 60% for model-free rules"); `quantum-kernel-result.md:11`.
**Problem.** T1 is the median of the eight most recent labels, which barely differs between two tasks of one
project, so it sits near 50% by construction; T_sim is one neighbour's label. `quantum-kernel-result.md` reports a
classical RBF kernel on eight text features at 0.682/0.658 on the same pairs. The honest gap is about 80 vs 67, not
80 vs 60, and no baseline trained on the project's full history (TF-IDF + ridge, Deep-SE, GPT2SP, LHC-SE) is
included; SE reviewers will ask for exactly that. Pairs are selected on the label (two or more steps apart); for
all pairs the figure is 72-74%, for one step 64-66%. "DeepSeek: 75-78% of clearly different pairs" is two step
bins of one sample (`order-by-step.log`: 0.746 at two steps, 0.781 at three or more, seed 1), described as if it
were a range over samples; that analysis is post hoc and unflagged.
**Fix.** Add a per-project TF-IDF + ridge (or kNN) regressor trained on all earlier tasks; report its absolute error
and ordering on seeds 2 and 3. Lead with the all-pairs figure and give the two-step figure second.
**Effort.** 3-4 h, no model calls. (Belongs to the extended paper, see C below.)

### M6. The label-noise bound points the wrong way
**Where.** `draft.md:222-224`, abstract, conclusion (`:272`); `round2-r135-result.md` "Correction".
**Problem.** Near-duplicate tasks are called an "upper bound on the noise". They are not independent ratings: the
team sees the earlier twin and often copies its points, and near-duplicates are routine, templated work. Both push
disagreement down, so 0.30 is more plausibly a lower bound for ordinary tasks, and "at least two thirds of the
error of the model is reducible" does not follow. The ratio also mixes populations (noise from 203 pair tasks, model
MSE from the 450 seed-2 tasks). The original reading in the result file was "up to about half"; the 28% figure is a
post-run correction. `esttext-result.md` adds that points change after first estimation on 17-22% of tasks.
`pairs-result.md` has the more telling number (twin label error 0.32-0.37 vs model 0.53-0.55), which the paper
mentions only in passing.
**Fix.** Present 0.30 as "disagreement on near-identical tasks", drop "upper bound" and "two thirds reducible",
compute the ratio on the pair tasks themselves. Better: collect a real second estimate (see C4).
**Effort.** 2 h.

### M7. The memorisation check has no sensitivity
**Where.** `draft.md:238`; `analysis/memo_check.py`.
**Problem.** The probe asks for an exact title from an issue key and offers "UNKNOWN" as an exit; the model took
it 50 times out of 50. With no positive control (a famous issue it should know) the test cannot detect anything. It
covers Sonnet only, 50 tasks. All TAWOS issues are public Jira tickets older than every model's cutoff, and the
datasets with labels are on GitHub. Contamination would inflate exactly the two positive claims (model beats T1;
ordering), not the negative ones.
**Fix.** Add a positive control; add a completion probe (first half of a description, ask for the continuation) and
a no-example probe (title and description only, compare to T0). Strongest: 100-150 issues created after the model
cutoff from a still-public tracker of one study project, same pipeline.
**Effort.** 2 h for probes; 5-6 h for post-cutoff data.

### M8. Construct and sampling validity
**Where.** title, `draft.md:53`, `:80`, `:256`.
**Problem.** The reference is the team's story points, not effort; the title says "software effort estimation".
Six projects, two of them from one vendor (TIMOB, TISTUD), all open source, three label values dominating in two
projects. The bootstrap resamples tasks and ignores project clustering, although per-project error ranges from
0.41 (DNN) to 0.87 (DM) (`confirm-result.md`). The percentile bootstrap of a ratio with one fixed seed is fine but
should be said.
**Fix.** Title: "story point estimation". Add a per-project table (error and rho) and a project-stratified
bootstrap; say that with six clusters generalisation to other teams is untested.
**Effort.** 2 h.

### M9. Numbers and statements that do not match the files
| # | Paper | File | Note |
|---|---|---|---|
| a | `:74` system instruction "You are an experienced developer estimating tasks" | `sonnet_run.py:10` "Ты опытный разработчик и оцениваешь задачи." | prompt language, see M1 |
| b | `:187` "decision rules and the regression weights ... were fixed before the first model call" | `prereg-confirm-2026-12-05.md:1` "RECONSTRUCTED, NOT THE ORIGINAL" | undisclosed; H2 wording differs |
| c | `:185` "combination of the model's answer with the calculation T1 ... (0.588, approximately 7%)" | `diverse-result.md`: "stacked 0.588 vs D median 0.648 ... stacked vs B median: +0.044 [-0.001, +0.090]" | 0.588 is the five-agent D median stacked, not one answer; 7% is against B and its interval touched zero; the confirmation tested a different object (single answer, weights fitted on all 450) |
| d | `:244` "the model estimated 700 tasks ... (0.615 against 0.671; difference −0.056, −0.108 to −0.004)" | `esttext-result.md`: study n 400 as quoted; replication n 300 "0.710 / 0.670, −0.040 [−0.097, +0.017]" | only the significant half is reported |
| e | abstract: discussion "halved the dispersion of their answers" | `:159` "decreased from 1.16 to 0.70 points" (−40%); the diversity term went 2.07 to 1.00 | it is the variance term that halved |
| f | `:165` "A final pre-registered pilot" | `sleep-pilot.md`: "This is the full planned data, not a pilot"; M0/M1 "reused from an earlier run (time confound)" | confound not in the paper |
| g | `:159` "p = 0.364, no difference detected" | `fable-review.md` row 4: preregistered verdict "INCONCLUSIVE (p = 0.364, MDE 0.308)"; source `lore-lab/runs/SPRINT-REPORT.md` is outside this project | cannot be traced from `analysis/` |
| h | `:238` "DeepSeek: 75–78% of clearly different pairs" | `order-by-step.log`: 0.746 (2 steps), 0.781 (3+ steps), seed 1 only | see M5 |
| i | `:171` D median 0.648 | `fable-h1h4-result.md` "D median (primary): M0 0.647", used at `:208` | rounding, pick one |
| j | `:252` five models "with the prompt of condition B" | `prereg-crossfamily` amendment: Gemini rerun "with reasoning effort low", others reasoning disabled; best model (0.589) is the reasoning one | disclose |
| k | Table 3 "DeepSeek median vs Sonnet median 0.84"; `:143` mixed median 0.624 | no result file contains either; `crossfamily-stats.log` has single answers 0.827 | add the script or drop |
| l | `:101` "Both models outperformed both model-free calculations" | tested only B vs T1 (`eval-...md` +12% (3-20), `sonnet-result.md` +11% (2-19)); DeepSeek personas 0.673 vs T1 0.711 untested | narrow the sentence |
| m | `:53` "TAWOS dataset [20]" | `tawos.py:1-4` Tawosi 23-project CSV from SOLAR-group/LHC-SE | see M1 |

All other numbers checked (Tables 1, 2, 4, 5; Sections 3.5.3, 3.5.4, 3.5.6, 3.5.8-3.5.13) match their result files.
**Effort.** 2 h.

### M10. Scope: thirteen result sections cannot fit, and several hurt
**Where.** whole draft: 8,578 words, 26 references, 4 figures, 5 tables; abstract about 400 words against a 250 limit.
**Problem.** The paper reads as a lab notebook. A reviewer who sees a quantum kernel, conformal intervals and a
sprint simulation in a paper titled "error correlation" concludes there is no thesis.
**Fix: one story.** "In story-point estimation, adding LLM agents does not add information, because their errors are
shared; measure the dependence before adding agents."
Keep three results:
1. Personas vs repeats vs neutral text, two models (Tables 1-2 merged into one table; one forest plot).
2. Error dependence within a model with its floor (F2 fix), and across seven model families (0.82, seven-model
   median not better), as one 7×7 heat map.
3. One mechanism test: agent-specific example sets (rho 0.96 to 0.85, no gain, diversity bought with accuracy).
   The leader agent gets one sentence.
Budget: abstract 200, introduction 350, related work 300 (10 references), method 600, results 1,100, threats 300,
conclusion 150, 15 references about 500. Total about 3,500 words, two figures, two tables.
Move to the arXiv/extended version: ordering (3.5.12), noise floor (3.5.10), replications of exploratory gains
(3.5.7, 3.5.9), prompt-information analyses (3.5.8), disagreement as risk signal (3.5.11), capability ladder,
text revisions, conformal ranges, placement. Delete everywhere: quantum kernel, sleep consolidation. Sprint Sim:
out of the short paper (different models, data, metric).
**Effort.** 8-10 h, and it is the same work as F1 step 3.

### M11. Overlap between the NT paper, the extended paper, the arXiv preprint and the Ukrainian draft
**Where.** `paper/draft.uk.md`, `next-steps-2026-12-07.md:6` ("EN + UA drafts"), reference style (DSTU, "//").
**Problem.** Four outlets for one dataset. If the full 8,600-word version goes to arXiv before NT, the similarity
check will flag the NT paper as a subset of a public text. If the Ukrainian version is published, it is a redundant
publication unless both editors are told. If the extended paper repeats Tables 1-3 as contributions, that is
salami slicing.
**Fix.** NT: the correlation story only. Extended paper: cite the NT paper, state the difference in a footnote,
reuse no text, and bring at least half new material: the ordering result with trained baselines, a human second
estimate, post-cutoff or new-project data, and the corrected noise analysis; the NT tables appear only as "reported
in [X]". Post the arXiv version after the NT decision, or post only the extended one and declare it to NT. Do not
submit the Ukrainian translation anywhere without written disclosure.
**Effort.** 1 h of planning; the new material is the extended paper itself.

### M12. The persona condition is a narrow operationalisation
**Where.** `draft.md:63`, conclusion.
**Problem.** Personas are psychological traits (optimism, anxiety, reading habits), five of thirty drawn at
random. Role-based teams with different information (developer, tester, product owner), as in Bui et al. [8], are
not tested, and there is no behavioural manipulation check beyond "distinct estimates 1.2 to 1.5". "Personas do not
help" generalises only to this design.
**Fix.** Narrow the claim to "trait-based generated biographies". Report the persona-condition error correlation
(0.862 vs 0.872 for DeepSeek per `fable-review.md`), which is the direct evidence.
**Effort.** 1 h.

---

## MINOR

### m1. Cost claims are not backed by numbers
`draft.md:73` gives 1.74 USD for DeepSeek (6,823 calls including retries) and nothing for Sonnet. The Sonnet log
has API-equivalent cost per answer; recomputed sum for the main run is about 69 USD. "About 40 times the cost, same
accuracy" is a stronger and checkable sentence than "substantially different cost". Say that it is an equivalent,
not a bill. **Effort.** 0.5 h.

### m2. Missing-answer rule
The 2.0 penalty never fired (all runs parsed 100%), so say so and remove the worry. But the rule is not uniform:
pairs analysis drops missing answers, ordering falls back to T1. One sentence. **Effort.** 0.25 h.

### m3. Sprint Sim is not an independent dataset
Two of its four Deep-SE projects (titanium, appceleratorstudio) are TIMOB and TISTUD under other names; models are
DeepSeek v4 Flash and Qwen, temperature 0.7, metric in raw points. If kept in the extended paper, say so.
**Effort.** 0.25 h.

### m4. Format for Springer LNNS
Results sit inside "3. Research methodology"; references are in DSTU style; 12 of 26 are arXiv-only (check for
published versions: self-consistency is ICLR 2023, debate is ICML 2024, generative agents is UIST 2023); author block
has placeholders. **Effort.** 2 h.

### m5. Temperature objection is answered by argument, not data
`draft.md:258`. Sonnet repeats are identical on 77% of tasks at default settings. A DeepSeek sweep (0.3, 1.0, 1.5)
on 150 tasks costs about 0.5 USD and closes it. **Effort.** 1.5 h.

---

## C. Cheap additions, ranked by value per hour

| # | Addition | Cost | Closes |
|---|---|---|---|
| C1 | Decomposition table and rho floor (F2 fix) | 4 h, 0 USD | F2, M3 |
| C2 | 7×7 error-correlation heat map across families | 1 h | M10 figure |
| C3 | Per-project table and stratified bootstrap | 2 h | M8 |
| C4 | Author's own blind estimates on 100 tasks (`data-raw/sp-sheet.md` is already prepared): a real second human rating, and work that is unambiguously his | 4-5 h of his time | M6, F1 |
| C5 | English-prompt replication, 150 tasks | 2 h, about 0.6 USD | M1 |
| C6 | Temperature sweep, 150 tasks | 1.5 h, about 0.5 USD | m5 |
| C7 | TF-IDF + ridge baseline trained on project history | 3-4 h | M5 (extended paper) |
| C8 | Memorisation probes with a positive control; post-cutoff issues | 2-6 h | M7 (extended paper) |
| C9 | Public repository with code, logs, rule files, and a table of every test run | 3 h | M2, M4; the main asset for job applications |

For the NT paper C1-C6 are enough. C7-C9 make the extended paper.
