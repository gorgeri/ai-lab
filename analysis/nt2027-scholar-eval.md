# Scholar evaluation: paper/nt2027.md (2026-12-08)

Scope: `paper/nt2027.md` (3,195 words, abstract 226 words, 2 tables, 1 figure, 20 references) against
`analysis/decomp-result.md`, `lore-generator/runs/eval-20261202-180921.md`, `analysis/sonnet-result.md`,
`analysis/crossfamily-result.md`, `analysis/diverse-result.md`, `analysis/leader-result.md`, and the earlier review
`analysis/fable-review-nt2027.md`. Section 4.4 ([LANGTEMP]) ignored as instructed. Read-only; this file is the only
output. Two checks went beyond the six sources: mean signed error was recomputed from the two answer logs, and
references [19] and [10] were looked up on Crossref.

## Overall

**Score: 3.3 / 5. Sound short paper with honest nulls; not submittable until four placeholders and about ten
sentences are fixed.**

**Confidence:** high on the numbers (every figure in the paper was traced to a source; no value mismatches),
medium on citations (18 of 20 checked from memory, [19] and [10] against Crossref, [17] not independently checked),
medium on venue fit (LNNS page count not rendered).

The rewrite has done what the earlier review asked on substance: one thesis, decomposition instead of n_eff,
correlation reported against a model-free reference and a partial correlation, disclosed prompt language and model
access, internal decision rules described as such. What remains is mostly (a) a handful of sentences that say more
than the files do, (b) one wrong reference, (c) no uncertainty on the correlations and diversity shares that carry
the argument, and (d) the unfilled AI-use statement, repository link and author block.

## Dimension table

| Dimension | Score | Evidence | Priority |
|---|---|---|---|
| Problem / question | 4 | Clear, falsifiable question (Section 1, last sentence of paragraph 3); four numbered contributions that map onto Sections 4.1-4.3 and 4.5. Title claims a limit; the paper shows it for one task type, six projects. | Low |
| Literature | 3 | Core ensemble theory [8, 9, 12, 14] and LLM-group work [3, 4, 5, 10, 15] present. Missing: any prior negative result on persona or role prompts, and trained story-point baselines beyond [16, 17]. Galton [2] is credited with stating conditions for crowd accuracy, which he did not. | Medium |
| Methodology | 3 | Neutral-text control (N) is a real strength. Weak points: the two models differ in access path, sampling and system prompt (Section 3.3), so model differences are confounded with harness; A is a member of B (mitigated by the answers 2-5 check); accuracy is judged on the median and absolute error while the decomposition uses the mean and squared error; one sample of tasks. | High |
| Data / evidence | 3 | 450 tasks, 100% parsed, all numbers reproducible from result files. One noisy team label, six projects, two from one vendor, no repository link yet. | Medium |
| Analysis | 3 | Paired bootstrap, stratified check, smallest effect of interest stated, two reference correlations. No interval on any correlation, partial correlation or diversity share; "close to 0.66" and "share more error than" are asserted, not tested. Seven-model median is compared with Sonnet (third of seven), not with the best member. | High |
| Results / interpretation | 3 | Most nulls are reported with what the interval excludes (4.1). Exceptions: Sonnet vs DeepSeek without interval and contradicted by the paper's own Table 2 in squared error; Section 4.5 reports three of five members and omits the most accurate one; "weaker members cancel most of it" is untested; the leader model is not named. | High |
| Threats to validity | 3 | Construct, internal, external present and candid (label noise, rules not verifiable, contamination). Missing: harness confound between models, Gemini reasoning, number of rules tested overall, single task sample, dominance of two or three label values in EVG and DNN. | Medium |
| Writing / structure | 4 | Plain academic register, standard structure, abstract within 250 words. Three informal phrases ("weak lever", "buys diversity", "measure before scaling"); one sentence that is wrong as written ("older than the training data"); "similar / same / equal length" used for one thing. Four placeholders. | Medium |
| Citations | 3 | [19] has the wrong author list. [10] is cited as arXiv and may have a proceedings version. [6] is weak support for "persona so that it considers the task from a different perspective". Preprints [7, 10, 17] are labelled. Other metadata correct. | High |

## Critical issues

1. **Placeholders block submission.** Author block, AI-use statement ("[AUTHOR TO COMPLETE TRUTHFULLY ...]"),
   repository link, Section 4.4. The AI-use statement is the venue-policy question from F1 of the earlier review and
   cannot be resolved by editing; note also that the decomposition and partial-correlation analyses now at the centre
   of the paper were proposed in that review.

2. **Model comparison is confounded with harness and partly contradicted by Table 2.** DeepSeek ran through an API
   at temperature 1.0 with no system prompt; Sonnet ran through a command-line agent with its own defaults and a
   system instruction. The differences 9.8% vs 3.4% diversity and 0.77 vs 0.92 partial correlation therefore cannot
   be assigned to the model. Section 4.1 says the higher-capability model "was not more accurate", but
   `sonnet-result.md` gives B: -0.9% [-8.6%, +6.2%] and A: +2.9% [-4.7%, +10.2%], which exclude nothing of interest,
   and in squared error Sonnet is lower in every row of Table 2 (member MSE 0.788 vs 0.908, group 0.761 vs 0.819).

3. **Selective reporting in Section 4.5.** `diverse-result.md` has five members: recent 0.635, scale-covering 0.726,
   most similar (TF-IDF) 0.604, random 0.713, random 0.662. The paper reports 0.726, 0.713 and 0.635 and concludes
   that "diversity was bought with individual accuracy". The omitted TF-IDF member is the most accurate of the five
   (d1 - d3 = +0.031 [-0.013, +0.075]) and the second random set is not reliably worse (-0.027 [-0.073, +0.018]).
   This bears directly on the closing sentence of the paper about "different but relevant information".

4. **Leader agent model not stated.** The leader sentence sits in a paragraph that opens "In a further run with
   Sonnet", directly after "B (0.648 against 0.633)". The leader run is DeepSeek (`prereg-leader-2026-12-02.md`,
   `leader.py`), and its 0.627 is the DeepSeek B value. As written a reader sees two different values for B in two
   consecutive sentences.

5. **No uncertainty on the quantities that carry the argument.** Correlations, partial correlations and diversity
   shares are point values. Two comparative claims depend on them: "Repeated answers of one model therefore share
   more error than two calculations that use no model at all" (0.77 vs 0.66 for DeepSeek; by project EVG is 0.61,
   below the reference) and "close to the model-free reference of 0.66" (0.72, range 0.67-0.81, every pair above the
   reference). A task bootstrap of the difference costs nothing and decides both.

6. **Accuracy and decomposition use different aggregates and metrics.** Section 3.2 defines the group answer as the
   median and the error as absolute; Table 2 uses the mean and squared error. For DeepSeek the mean of five lowers
   squared error by 9.8% (0.908 to 0.819), which is at the paper's own 10% smallest effect of interest, while the
   conclusion says five answers "carried little more information than one". The two readings should be reconciled in
   one sentence (most of the group MSE is shared bias, about 0.21 log2 units).

7. **Cross-developer interpretation is untested.** "The weaker members cancel most of it" is offered as the reason
   the seven-model median does not beat Sonnet; no analysis (for example the median of the four most accurate
   models) supports it. The best single model (Gemini, 0.589, run with reasoning) is more accurate than the
   seven-model median (0.622); the paper does not say so.

8. **Reference [19] is wrong.** Crossref (DOI 10.1109/SANER53432.2022.00101): authors are Tawosi, V.,
   Al-Subaihin, A., Sarro, F. The paper lists Tawosi, Sarro, Petrozziello, Harman, which is the author list of a
   different paper. Title, venue and pages are correct.

## Number mismatches

No numeric value in the paper differs from its source. All entries of Tables 1 and 2, all correlations, partial
correlations, per-project ranges, the seven-model figures, costs and intervals match after rounding. The items below
are statements where the value is right but the wording attaches it to the wrong object, or where a figure is not in
the six sources.

| # | Paper | Source | Note |
|---|---|---|---|
| 1 | 4.5: leader "0.637 against 0.627", in a Sonnet paragraph | `leader-result.md`: 0.627 / 0.637 are DeepSeek; Sonnet B is 0.633 | Values match, model unstated; interval -2% (-5% to +1%) not given |
| 2 | 4.5: "members with scale-covering and random examples ... (0.726 and 0.713)" | `diverse-result.md`: random sets 0.713 and 0.662; TF-IDF 0.604 | One of two random sets reported; best member omitted |
| 3 | 4.5: "-2%, -8% to +3%" | `diverse-result.md`: B - D = -0.016 [-0.050, +0.019], i.e. -2.5% [-7.9%, +3.0%] of 0.633 | Derived in the paper, not in the source; -2% vs -2.5% is rounding. Reporting the absolute difference avoids it |
| 4 | 4.1: "Both models were more accurate than ... T1, by 12% ... and 11%" | `eval-...md`, `sonnet-result.md`: the test is B (median of five) vs T1 | Not a single-answer comparison; A vs T1 was not tested |
| 5 | 4.1: Sonnet persona difference "-2% (-7% to +3%)" after "than B ... and than N" | `sonnet-result.md`: P vs B -2% (-7% to +3%); P vs N -3% (-7% to +1%) | Reported value is P vs B only |
| 6 | 4.1: "0.633 against 0.627 for B", no interval | `sonnet-result.md`: -0.9% [-8.6%, +6.2%]; A: 0.635 vs 0.654, +2.9% [-4.7%, +10.2%] | Null stated without the interval; see critical issue 2 |
| 7 | 4.3: "overestimate on average by about 0.2 log2 units" | Not in the six sources. Recomputed from the logs: DeepSeek B +0.209, Sonnet B +0.227 | Correct. Personas raise it to +0.288 and +0.338, which is worth one clause in 4.2 |
| 8 | 3.2 "similar length"; 4.1 "the same length"; abstract "equal length" | `gen.py`: neutral text generated to the word count of the biography | Use one term |
| 9 | 3.3: "Mistral Large" | `crossfamily-result.md`: mistral-large-2512 | Give the version; the cross-developer run cost (about 2.2 USD) is not stated although the other two costs are |
| 10 | 5: "about 0.30 log2 units" | `decomp-result.md` cites 0.30 only as an input; the measuring file is outside the six sources | Not verifiable here |
| 11 | 5: "gains of about 10% are at the limit of detection" | 388 tasks (DeepSeek) and 265 (Sonnet) needed for 10% | Consistent; 450 is modestly above both |

Checked and matching: abstract 3-10% (3.4-10.1), 17% (16.6), 0.77 / 0.92 (0.766 / 0.922); 4.1 +4% (-1 to +9), 0%
(-3 to +3), answers 2-5 gain 2% (-4 to +7) from +0.012 [-0.023, +0.049]; "above 9% excluded" (upper bound
0.059 / 0.654 = 9.0%); P vs B and P vs N -7% (-13 to -2); 4.3 0.87 / 0.96, 0.78, 0.56 / 0.60, 0.66, per-project
0.61-0.83 and 0.84-0.94, seven models 0.78-0.89, mean 0.82, partial 0.72 (0.67-0.81), 0.589, 0.747, 0.622, 0.635,
0.013 (-0.021 to +0.045); 4.5 0.96 to 0.85, 0.648, 0.95; costs 1.74 and 69 USD; 10,000 resamples and the 10%
threshold (`stats.py`).

## Remaining findings from the earlier review

| Finding | Status | What remains |
|---|---|---|
| F1 AI policy | Open | Statement is a placeholder. Not fixable by wording. |
| F2 inflated metric, n_eff | Fixed | n_eff removed; decomposition, T0-T1 reference, partial correlation, per-project range added. The independent-rater expectation in `decomp-result.md` (0.08, or 0.5 with equal noise) is not used; optional. |
| M1 prompt language, access | Mostly fixed | Language, alias, system line, truncation lengths, data source disclosed. English-prompt check depends on 4.4. No exact model identifiers. |
| M2 "pre-registered" | Fixed | Section 3.4 and Section 5 describe the rules as internal and disclose the reconstruction. Repository link still a placeholder. |
| M3 nulls as "no effect" | Partly fixed | Smallest effect of interest stated, "above 9% excluded", answers 2-5 check added. Sonnet vs DeepSeek still a bare null. |
| M4 multiplicity | Partly fixed | Persona harm now "one model, not replicated". Total number of rules tested across the project is not stated. |
| M5 ordering baselines | Not applicable | Ordering removed. |
| M6 label-noise bound | Fixed | Presented as disagreement on near-identical tasks; "two thirds reducible" removed. |
| M7 memorisation check | Not applicable / partly | Check removed; contamination acknowledged in Section 5 without a probe. |
| M8 construct, sampling | Mostly fixed | Title says story points; vendor overlap stated; stratified bootstrap for B vs A only; per-project values as a range, no table. |
| M9 mismatches a-m | Fixed except (l) | (a), (b), (i), (j), (m) corrected; (c)-(h), (k) removed with their sections. (l) survives as "Both models were more accurate than ... T1" (mismatch 4). |
| M10 scope | Fixed | One thesis, about 3,200 words. |
| M11 overlap between outlets | Not assessable | `paper/draft.md` and `paper/draft.uk.md` still exist; a submission-order decision, not a text issue. |
| M12 narrow persona design | Mostly fixed | Claim limited to trait-based biographies. Persona-condition correlations (0.862 / 0.914, partial 0.745 / 0.850 in `decomp-result.md`) still not reported. |
| m1 cost | Fixed | |
| m2 missing-answer rule | Fixed | |
| m3 Sprint Sim | Not applicable | Removed. |
| m4 format | Mostly fixed | Structure and reference style corrected, published versions used for [3, 5, 6]. Placeholders remain; [10] to check; [19] wrong (new). |
| m5 temperature | Pending | Depends on 4.4. |

## Concrete next edits

1. **Reference [19].** Change "Tawosi, V., Sarro, F., Petrozziello, A., Harman, M.: Investigating the effectiveness
   of clustering for story point estimation." to "Tawosi, V., Al-Subaihin, A., Sarro, F.: Investigating the
   effectiveness of clustering for story point estimation." Also check whether [10] has a proceedings version and
   cite that if so.

2. **Section 4.5, leader.** Change "A leader agent that read the five answers of B and gave its own estimate did not
   help either (0.637 against 0.627); its errors correlated with those of the median at 0.95." to "With DeepSeek, a
   leader agent that read the five answers of B and gave its own estimate was not more accurate than their median
   (0.637 against 0.627; -2%, -5% to +1%); its errors correlated with those of the median at 0.95."

3. **Section 4.5, members.** Change "The members with scale-covering and random examples were less accurate (0.726
   and 0.713) than the member with recent examples (0.635), so, as with personas, diversity was bought with
   individual accuracy." to "The members with scale-covering examples (0.726) and with one of the two random sets
   (0.713) were less accurate than the member with recent examples (0.635); the second random set (0.662) and the
   most similar tasks (0.604) did not differ reliably from it. On average the members were less accurate than a
   repeat, so the added diversity was offset by individual error."

4. **Section 4.1, model comparison.** Change "The higher-capability model was not more accurate than the low-cost
   model (0.633 against 0.627 for B)." to "The difference between the two models in absolute error was not resolved
   (B: 0.633 against 0.627, -1%, -9% to +6%), although the squared error of Sonnet was lower (Table 2)."

5. **Section 4.1, baseline.** Change "Both models were more accurate than the better model-free baseline T1, by 12%
   (3% to 20%) for DeepSeek and 11% (2% to 19%) for Sonnet." to "For both models the median of five repeats was more
   accurate than the better model-free baseline T1, by 12% (3% to 20%) for DeepSeek and 11% (2% to 19%) for Sonnet."

6. **Section 4.3, reference comparison.** Change "Repeated answers of one model therefore share more error than two
   calculations that use no model at all." to "Repeated answers of one model therefore share at least as much error
   as two calculations that use no model at all; for DeepSeek the difference is not uniform across projects (0.61
   for EVG)." Add a bootstrap interval for 0.77 - 0.66 and 0.92 - 0.66. In the next paragraph change "close to the
   model-free reference of 0.66" to "above the model-free reference of 0.66 for every pair".

7. **Section 4.3, last sentence.** Change "Combining developers buys diversity, but in this sample the weaker
   members cancel most of it." to "Combining developers increases diversity, but the median of seven was not
   reliably more accurate than one Sonnet answer and was less accurate than the best single model (0.589); whether
   the less accurate members are the cause was not tested."

8. **Section 5, internal.** Change "Sonnet was accessed through a command-line tool with default sampling." to "The
   two models were accessed differently (API at temperature 1.0 without a system prompt; command-line tool with
   default sampling and a system instruction), so differences between them in diversity and correlation cannot be
   attributed to the model alone; Gemini was run with reasoning and the other models without."

9. **Section 2, first sentence.** Change "The conditions under which a crowd is accurate, independence among them,
   were described by Galton [2] and later by Surowiecki [11]." to "Galton observed that the median of many
   independent guesses can be close to the true value [2]; Surowiecki later named independence among the conditions
   for an accurate crowd [11]."

10. **Section 5, external.** Change "All issues are older than the training data of the models; contamination could
    inflate the advantage of the models over the baselines, although it would not explain the negative results." to
    "All issues were public before the training cut-off of the models; contamination could inflate the advantage of
    the models over the baselines, although it would not explain the negative results."

Smaller items not counted above: use one of "similar / same / equal length"; replace "weak lever" and "measure
before scaling" with plain statements; in the conclusion change "indicate in advance whether additional agents can
help" to "indicate how much additional agents can help at most", since no predictive use was tested; add the persona
correlations to Section 4.2; state the mean signed error per condition (personas raise it from 0.21 to 0.29 for
DeepSeek and from 0.23 to 0.34 for Sonnet).
