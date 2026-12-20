# NT-2027: eight remaining recalculations

Source: `nt2027_recalc/recalc8.py`, run 2026-12-20 on the stored answers (`lore-generator/runs/*.jsonl`, same data as
`answers_raw.csv`) and the TAWOS project history. No model calls, 0 USD. Intervals: 95% percentile bootstrap, tasks
resampled within projects (the paper's scheme), 2000 draws (1000 for items 5 and 6). Part A: numbers and the effect on
the text, per item. Part B: full tables. All eight items could be computed from the existing data; only m = 9 and 15
(item 3) need new runs and were not done.

# Part A. Summary per item

**1. ρ0 without the eight examples.** T0x = project median of earlier estimates excluding the eight prompt examples
(defined for all 450 tasks). ρ0x = 0.655 (0.600 to 0.708) against ρ0 = 0.661 (0.606 to 0.714). Joint bootstrap
ρp − ρ0x: DeepSeek B +0.111 (+0.052 to +0.172), Sonnet B +0.267 (+0.215 to +0.324), seven models +0.062
(+0.002 to +0.123); with the paper's ρ0: +0.105 (+0.044 to +0.166), +0.261 (+0.207 to +0.317), +0.055 (−0.003 to +0.116).
*Text:* ρ0 = 0.66 and the repeat differences 0.11 and 0.26 stand; the T0–T1 dependence does not come from the shared
examples, so the "shared history" caveat can say so; for seven models report +0.06 (0.00 to 0.12), which is borderline.

**2. Without bias.** Own b: T0 +0.08, T1 +0.06, agents +0.18 to +0.34 (DeepSeek B 0.21, Sonnet B 0.23, seven models 0.22).
Subtracting b *raises* E for every estimator: in-sample b, DeepSeek B 0.627 → 0.682, Sonnet B 0.633 → 0.682, median of
seven 0.622 → 0.671; with b from the other five projects (LOPO) 0.698, 0.694, 0.681, and SA against raw T0 falls to
5%, 5%, 7%. B vs A after LOPO correction: DeepSeek +3.0% (−0.8% to +6.6%), Sonnet +0.5% (−1.7% to +2.6%); median of
seven vs average model +5.2% (+2.8% to +7.7%). Table 2 is unchanged by a constant shift (identical to 4 decimals;
pooled ρ with per-project b changes by ≤ 0.005). Table 3 with b = 0: G∞ = 1 − ρ = 12.8%, 4.5%, 18.0% (G_m 10.2%,
3.6%, 15.4%). *Text:* H2 holds after bias removal; the sentence "b ≈ 0.2, which no group removes" should add that a
constant correction does not help either: errors are skewed (mean bias ≠ median bias), so subtracting b worsens |e|.

**3. Curve by m (1–5).** E_G(m), DeepSeek B: 0.658, 0.656, 0.640, 0.640, 0.627; E_G(1) − E_G(5) = +0.031
(+0.013 to +0.049), gain +4.7% (+1.9% to +7.6%). Sonnet B: 0.640 → 0.633, +1.2% (−0.5% to +2.8%). N and P: DeepSeek
+5.2% and +3.1%, Sonnet +0.6% and +1.8%, all upper bounds below 8%. Observed MSE of the mean equals Eq. 4 at every m
(max difference 0.001). The flat steps 1→2 and 3→4 are an artefact of the even-m rule: with the lower or upper middle
answer E_G(2) is 0.623 or 0.693 (DeepSeek B). *Text:* add CIs to the 0.658 → 0.627 sentence, state the even-m rule,
and say Eq. 4 holds for every m from 1 to 5, not only m = 5; m = 9 and 15 would need new runs.

**4. One answer at T1.5 vs median of five at T0.3 (DeepSeek, 150 tasks).** One answer at T1.5: 0.701 (answer no. 1;
0.586–0.815) or 0.726 averaged over the five single answers; median of five at T0.3: 0.653 (0.535–0.770). Difference
+0.047 (−0.019 to +0.111) for answer no. 1, +0.073 (+0.027 to +0.121) for the average single answer. One answer at T0.3
(0.658) is as good as five at T0.3 (+0.004, −0.019 to +0.027) and better than one at T1.5 (−0.069, −0.106 to −0.033).
*Text:* the costlier arm is not better because of the group: at T0.3 five answers buy nothing over one, and one
low-temperature answer beats one high-temperature answer at one fifth of the cost; this strengthens "higher temperature
lowers ρp only at a loss of accuracy".

**5. β_j per agent.** β between −0.41 (Gemini, GPT) and −0.58 (Qwen); DeepSeek repeats −0.53 to −0.55, Sonnet repeats
−0.47 to −0.49; T0 −0.50, T1 −0.51 (CIs ±0.05–0.06). All estimators compress the label range by about half
(slope 1 + β = 0.42–0.59). One common β instead of separate β_j changes ρp by 0.000 (repeats) and −0.012 (seven
models: 0.705 vs 0.717). *Text:* the label-removal step is robust; one sentence can add that agents and baselines
alike regress to the project mean with slope about 0.5.

**6. Fisher z.** Mean over the 21 pairs, raw: 0.822 (0.795 to 0.846) with Fisher z vs 0.820 (0.792 to 0.844)
arithmetic; partial: 0.720 (0.681 to 0.754) vs 0.717 (0.677 to 0.751). Matrix: raw 0.78–0.89 (Mistral–Qwen 0.89),
partial 0.67–0.81 (GPT–Gemini 0.81, Qwen–Gemini 0.67). *Text:* no change (0.82 and 0.72 stay); Fig. 1 can cite the
partial range 0.67–0.81, and averaging method can be stated in one clause.

**7. Ties and missing answers.** Median: `statistics.median` on log errors; m = 5 and 7 are odd, so ties need no rule;
even m uses the geometric mean of the two middle estimates. Distinct values among five answers: DeepSeek B 1 value on
33% of tasks, 2 on 59%, 3 on 8% (mean 1.75); Sonnet B 1 on 77%, 2 on 23% (mean 1.23); seven models mean 2.16
(1 value on 13%). The median value is shared by ≥ 2 answers on 99–100% of tasks. The 469 answers without a number:
467 empty responses in the seven-model run (Gemini 450 = the whole first pass, Mistral 16, Qwen 1), each re-asked
once, all re-asks returned a number, so no task is missing and nothing was imputed; 2 in the top-p arms of the
temperature run, not re-asked, the two tasks dropped (148 of 150). Main DeepSeek and Sonnet runs: none.
*Text:* add to Sect. 4 one sentence each on the median rule, on distinct answers (Sonnet repeats identical on 77% of
tasks) and on the 469 empty answers (re-asked, nothing imputed).

**8. Temperature 0.3 in Table 4.** E_G at T0.3 = 0.653 (0.535 to 0.770), ΔE_G = +0.010 (−0.036 to +0.058) against
0.643, on all 150 tasks, the basis the paper's E_G column actually uses; on the 148 tasks used for ρp: 0.647, Δ +0.001
(−0.044 to +0.049), default 0.645. *Text:* the cell value +0.010 is confirmed, but the caption says 148 tasks while the
E_G column is on 150; either state "ρp on 148, E_G on 150 tasks" or replace the E_G column with the 148-task values
(English +0.071, T0.3 +0.001, T1.5 +0.063, top-p 0.5 +0.022, top-p 0.9 −0.000); conclusions unchanged.

# Part B. Full tables

Generated by `nt2027_recalc/recalc8.py` from stored answers and TAWOS history; no model calls, 0 USD. e = log2(estimate/label), E = mean |e|, E_G = mean |e| of the group median. Intervals: 95% percentile bootstrap, tasks resampled within projects (paper scheme), 2000 draws unless stated; within a section the statistics share draws, so differences are joint.

## 1. ρ0 without the eight examples

Paper: ρ0 = partial correlation (label removed) between T0 = median of *all* earlier estimates of the project and T1 = median of the eight prompt examples; T0 contains the eight examples. T0x = median of earlier estimates *excluding* the eight examples (TAWOS history; the T0 and T1 rebuild matches the run logs on all 450 tasks). T0x is undefined for 0 tasks whose project had exactly eight earlier estimates; they are dropped, n = 450. E of T0x = 0.735 (T0 0.734, T1 0.711).

| quantity | n | raw ρ | partial ρ (95% CI) |
|---|---|---|---|
| ρ0, paper: T0–T1 | 450 | 0.777 | 0.661 (0.606 to 0.714) |
| **ρ0x: T0x–T1, no shared examples** | 450 | 0.774 | **0.655 (0.600 to 0.708)** |

Joint bootstrap of ρp − ρ0 (same task draws for both terms, n = 450):

| group | ρp | ρp − ρ0 (paper T0) | ρp − ρ0x (T0 without examples) |
|---|---|---|---|
| DeepSeek B | 0.766 | +0.105 (+0.044 to +0.166) | +0.111 (+0.052 to +0.172) |
| Sonnet B | 0.922 | +0.261 (+0.207 to +0.317) | +0.267 (+0.215 to +0.324) |
| Seven models | 0.717 | +0.055 (-0.003 to +0.116) | +0.062 (+0.002 to +0.123) |

## 2. Without bias: Tables 1 and 2 after subtracting b

Each estimator's own mean signed error b is subtracted from its log errors before |·| (for a group, from each member; this shifts the median by exactly b). *In-sample b*: from all 450 tasks (optimistic). *LOPO b*: from the other five projects, as a calibration set would give it. SA is against the raw T0 (E = 0.734).

| estimator | b | E raw | E, in-sample b | E, LOPO b | SA raw | SA, LOPO b |
|---|---|---|---|---|---|---|
| T0, project median | +0.077 | 0.734 | 0.760 | 0.791 | 0% | -8% |
| T1, median of eight examples | +0.058 | 0.711 | 0.728 | 0.731 | 3% | 0% |
| DeepSeek A, one agent | +0.183 | 0.654 | 0.704 | 0.720 | 11% | 2% |
| DeepSeek B, median of five | +0.209 | 0.627 | 0.682 | 0.698 | 15% | 5% |
| DeepSeek N, median of five | +0.217 | 0.630 | 0.687 | 0.700 | 14% | 5% |
| DeepSeek P, median of five | +0.288 | 0.673 | 0.726 | 0.744 | 8% | -1% |
| Sonnet A, one agent | +0.226 | 0.635 | 0.685 | 0.697 | 13% | 5% |
| Sonnet B, median of five | +0.227 | 0.633 | 0.682 | 0.694 | 14% | 5% |
| Sonnet N, median of five | +0.240 | 0.627 | 0.680 | 0.691 | 15% | 6% |
| Sonnet P, median of five | +0.338 | 0.646 | 0.683 | 0.696 | 12% | 5% |
| Seven models: median of 7 | +0.224 | 0.622 | 0.671 | 0.681 | 15% | 7% |
| Seven models: average single model | +0.224 | 0.659 | 0.709 | 0.718 | 10% | 2% |

Paired comparisons after bias removal (LOPO b); gain = 1 − E(x)/E(ref):

| comparison | gain raw | gain, LOPO b (95% CI) |
|---|---|---|
| DeepSeek B vs A | +4.1% | +3.0% (-0.8% to +6.6%) |
| Sonnet B vs A | +0.4% | +0.5% (-1.7% to +2.6%) |
| DeepSeek P vs B | -7.4% | -6.7% (-11.2% to -2.5%) |
| Sonnet P vs B | -2.1% | -0.3% (-3.8% to +3.0%) |
| Median of 7 vs average model | +5.6% | +5.2% (+2.8% to +7.7%) |
| DeepSeek A vs T0 | +10.9% | +9.0% (-0.3% to +17.4%) |
| Sonnet A vs T0 | +13.5% | +11.8% (+3.4% to +19.2%) |

Table 2: subtracting a constant changes no correlation (check, DeepSeek B, b = 0.2: ρ 0.8720 → 0.8720, ρp 0.7665 → 0.7665). A per-project (LOPO) b is constant within a project, so within-project ρ and Spearman are unchanged too; only the pooled values can move:

| group | pooled ρ raw | pooled ρ, LOPO b removed | pooled ρp raw | pooled ρp, LOPO b removed |
|---|---|---|---|---|
| DeepSeek B | 0.872 | 0.877 | 0.766 | 0.762 |
| Sonnet B | 0.955 | 0.957 | 0.922 | 0.921 |
| Seven models | 0.820 | 0.824 | 0.717 | 0.712 |

Table 3 with b = 0: G∞ = 1 − ρ (σ² cancels):

| group | G∞ with b (paper) | G∞ without b | G_m without b |
|---|---|---|---|
| DeepSeek B | 12.2% | 12.8% | 10.2% (m = 5) |
| Sonnet B | 4.2% | 4.5% | 3.6% (m = 5) |
| Seven models | 17.0% | 18.0% | 15.4% (m = 7) |

## 3. Curve by m (m = 1…5 from the stored five answers)

E_G(m) = mean over all C(5, m) subsets of |median of m| (even m: mean of the two middle log errors = geometric mean of the two middle estimates). MSE(m) = observed squared error of the mean of m (mean over subsets); Eq. 4 = b² + σ²(ρ + (1 − ρ)/m) with b, σ², ρ from the same answers. m = 9 and 15 need new runs and are not computed.

**DeepSeek, B** (n = 450): E_G(1) − E_G(5) = +0.031 (+0.013 to +0.049); gain +4.7% (+1.9% to +7.6%)

| m | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| E_G (95% CI) | 0.658 (0.605–0.713) | 0.656 (0.604–0.712) | 0.640 (0.586–0.699) | 0.640 (0.586–0.699) | 0.627 (0.568–0.687) |
| MSE of mean: observed / Eq. 4 | 0.908 / 0.908 | 0.852 / 0.852 | 0.834 / 0.834 | 0.825 / 0.825 | 0.819 / 0.819 |

**DeepSeek, N** (n = 450): E_G(1) − E_G(5) = +0.034 (+0.017 to +0.051); gain +5.2% (+2.5% to +7.9%)

| m | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| E_G (95% CI) | 0.664 (0.612–0.720) | 0.662 (0.609–0.719) | 0.638 (0.583–0.699) | 0.638 (0.583–0.699) | 0.630 (0.573–0.692) |
| MSE of mean: observed / Eq. 4 | 0.922 / 0.922 | 0.867 / 0.867 | 0.848 / 0.848 | 0.839 / 0.839 | 0.834 / 0.834 |

**DeepSeek, P** (n = 450): E_G(1) − E_G(5) = +0.021 (+0.003 to +0.039); gain +3.1% (+0.5% to +5.7%)

| m | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| E_G (95% CI) | 0.694 (0.641–0.749) | 0.692 (0.638–0.748) | 0.680 (0.625–0.739) | 0.680 (0.625–0.739) | 0.673 (0.613–0.733) |
| MSE of mean: observed / Eq. 4 | 0.967 / 0.967 | 0.906 / 0.906 | 0.886 / 0.886 | 0.875 / 0.876 | 0.869 / 0.870 |

**Sonnet, B** (n = 450): E_G(1) − E_G(5) = +0.007 (-0.003 to +0.017); gain +1.2% (-0.5% to +2.8%)

| m | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| E_G (95% CI) | 0.640 (0.587–0.695) | 0.640 (0.587–0.695) | 0.633 (0.581–0.688) | 0.633 (0.581–0.688) | 0.633 (0.579–0.688) |
| MSE of mean: observed / Eq. 4 | 0.788 / 0.788 | 0.771 / 0.771 | 0.766 / 0.766 | 0.763 / 0.763 | 0.761 / 0.761 |

**Sonnet, N** (n = 450): E_G(1) − E_G(5) = +0.004 (-0.007 to +0.014); gain +0.6% (-1.1% to +2.2%)

| m | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| E_G (95% CI) | 0.630 (0.577–0.685) | 0.630 (0.577–0.685) | 0.631 (0.577–0.687) | 0.631 (0.577–0.687) | 0.627 (0.572–0.684) |
| MSE of mean: observed / Eq. 4 | 0.790 / 0.790 | 0.772 / 0.772 | 0.767 / 0.767 | 0.764 / 0.764 | 0.762 / 0.762 |

**Sonnet, P** (n = 450): E_G(1) − E_G(5) = +0.012 (-0.002 to +0.025); gain +1.8% (-0.3% to +3.8%)

| m | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| E_G (95% CI) | 0.658 (0.604–0.711) | 0.657 (0.604–0.711) | 0.648 (0.592–0.703) | 0.648 (0.592–0.703) | 0.646 (0.588–0.704) |
| MSE of mean: observed / Eq. 4 | 0.834 / 0.834 | 0.803 / 0.803 | 0.793 / 0.793 | 0.788 / 0.788 | 0.785 / 0.785 |

Even-m rule, DeepSeek B, E_G(2) and E_G(4): mean of two middle 0.656, 0.640; lower middle 0.623, 0.617; upper middle 0.693, 0.663.

## 4. One answer at temperature 1.5 vs median of five at 0.3 (DeepSeek)

Run langtemp-20261208: 150 tasks (25 per project), five answers per arm; 150 tasks have all answers in the three temperature arms (the two missing answers are in the top-p arms). Five answers cost about five times one.

| estimator | E (95% CI) |
|---|---|
| T1.5, one answer (no. 1) | 0.701 (0.586–0.815) |
| T1.5, one answer (average of the 5 single answers) | 0.726 (0.622–0.831) |
| T0.3, one answer (average of the 5 single answers) | 0.658 (0.544–0.770) |
| T1.0, one answer (average of the 5 single answers) | 0.690 (0.581–0.803) |
| T0.3, median of five | 0.653 (0.535–0.770) |
| T1.0, median of five | 0.643 (0.529–0.761) |
| T1.5, median of five | 0.710 (0.595–0.825) |

| difference (positive = first is worse) | ΔE (95% CI) |
|---|---|
| T1.5, one answer (no. 1) − T0.3, median of five | +0.047 (-0.019 to +0.111) |
| T1.5, one answer (average of the 5 single answers) − T0.3, median of five | +0.073 (+0.027 to +0.121) |
| T1.5, one answer (average of the 5 single answers) − T0.3, one answer (average of the 5 single answers) | +0.069 (+0.033 to +0.106) |
| T0.3, one answer (average of the 5 single answers) − T0.3, median of five | +0.004 (-0.019 to +0.027) |
| T1.5, median of five − T0.3, median of five | +0.057 (+0.006 to +0.110) |

## 5. β_j for each agent

Regression e_ij = α_j + β_j log2 y_i (the label-removal step of ρp); 1000 draws. β = 0: error independent of the label; β = −1: estimate independent of the label. Slope of log estimate on log label = 1 + β.

| series | agent | α | β (95% CI) | 1 + β |
|---|---|---|---|---|
| T0, T1 | T0 | +0.737 | -0.500 (-0.552 to -0.448) | 0.50 |
| T0, T1 | T1 | +0.730 | -0.509 (-0.568 to -0.447) | 0.49 |
| DeepSeek B | 1 | +0.899 | -0.542 (-0.599 to -0.486) | 0.46 |
| DeepSeek B | 2 | +0.937 | -0.532 (-0.588 to -0.476) | 0.47 |
| DeepSeek B | 3 | +0.928 | -0.540 (-0.601 to -0.484) | 0.46 |
| DeepSeek B | 4 | +0.901 | -0.536 (-0.594 to -0.477) | 0.46 |
| DeepSeek B | 5 | +0.945 | -0.552 (-0.606 to -0.494) | 0.45 |
| Sonnet B | 1 | +0.869 | -0.487 (-0.534 to -0.437) | 0.51 |
| Sonnet B | 2 | +0.842 | -0.473 (-0.522 to -0.422) | 0.53 |
| Sonnet B | 3 | +0.871 | -0.486 (-0.534 to -0.435) | 0.51 |
| Sonnet B | 4 | +0.853 | -0.481 (-0.529 to -0.430) | 0.52 |
| Sonnet B | 5 | +0.888 | -0.488 (-0.539 to -0.435) | 0.51 |
| Seven models | DeepSeek | +0.899 | -0.542 (-0.599 to -0.486) | 0.46 |
| Seven models | Sonnet | +0.869 | -0.487 (-0.534 to -0.437) | 0.51 |
| Seven models | GPT | +0.781 | -0.412 (-0.467 to -0.352) | 0.59 |
| Seven models | Llama | +0.771 | -0.428 (-0.490 to -0.367) | 0.57 |
| Seven models | Mistral | +1.092 | -0.560 (-0.617 to -0.505) | 0.44 |
| Seven models | Qwen | +1.190 | -0.584 (-0.636 to -0.527) | 0.42 |
| Seven models | Gemini | +0.474 | -0.405 (-0.460 to -0.345) | 0.59 |

| group | β_j range | ρp, separate β_j (paper) | ρp, one common β |
|---|---|---|---|
| DeepSeek B | -0.552 to -0.532 | 0.766 | 0.766 |
| Sonnet B | -0.488 to -0.473 | 0.922 | 0.922 |
| Seven models | -0.584 to -0.405 | 0.717 | 0.705 |

## 6. Fisher z: mean over the 21 model pairs and the full 7×7 matrix

| mean over 21 pairs | arithmetic (paper) | Fisher z (z-mean, back-transformed) |
|---|---|---|
| raw ρ | 0.820 (0.792 to 0.844) | 0.822 (0.795 to 0.846) |
| partial ρp | 0.717 (0.677 to 0.751) | 0.720 (0.681 to 0.754) |

Matrix (n = 450, 1000-draw bootstrap not shown per cell): raw ρ below the diagonal, partial ρp above; models ordered by E (best first).

| | Gemini | GPT | Sonnet | Llama | DeepSeek | Mistral | Qwen |
|---|---|---|---|---|---|---|---|
| **Gemini** | — | 0.81 | 0.78 | 0.75 | 0.70 | 0.69 | 0.67 |
| **GPT** | 0.87 | — | 0.79 | 0.73 | 0.70 | 0.70 | 0.68 |
| **Sonnet** | 0.85 | 0.86 | — | 0.70 | 0.69 | 0.71 | 0.68 |
| **Llama** | 0.82 | 0.81 | 0.79 | — | 0.68 | 0.72 | 0.68 |
| **DeepSeek** | 0.80 | 0.80 | 0.83 | 0.78 | — | 0.75 | 0.67 |
| **Mistral** | 0.79 | 0.80 | 0.84 | 0.81 | 0.87 | — | 0.78 |
| **Qwen** | 0.78 | 0.79 | 0.83 | 0.78 | 0.83 | 0.89 | — |

Range: raw 0.78–0.89, partial 0.67–0.81. Highest partial: GPT–Gemini 0.81; lowest: Qwen–Gemini 0.67.

## 7. Ties, distinct answers and answers without a number

**Median rule.** Python `statistics.median` on log errors. m = 5 and m = 7 are odd: the median is the middle answer, ties need no rule (equal values give the same median whichever copy is taken). Even m (subsets of 2 or 4) uses the mean of the two middle log errors = geometric mean of the two middle estimates; Sect. 3 gives the lower/upper alternative. Estimates were not rounded to the scale.

**Distinct answers per task** (number of different values among the group's answers):

| group | n | 1 | 2 | 3 | 4 | 5+ | mean |
|---|---|---|---|---|---|---|---|
| DeepSeek B | 450 | 149 (33%) | 266 (59%) | 35 (8%) | 0 (0%) | 0 | 1.75 |
| DeepSeek N | 450 | 151 (34%) | 259 (58%) | 38 (8%) | 2 (0%) | 0 | 1.76 |
| DeepSeek P | 450 | 133 (30%) | 273 (61%) | 41 (9%) | 3 (1%) | 0 | 1.81 |
| Sonnet B | 450 | 346 (77%) | 103 (23%) | 1 (0%) | 0 (0%) | 0 | 1.23 |
| Sonnet N | 450 | 334 (74%) | 116 (26%) | 0 (0%) | 0 (0%) | 0 | 1.26 |
| Sonnet P | 450 | 240 (53%) | 208 (46%) | 2 (0%) | 0 (0%) | 0 | 1.47 |
| DeepSeek RU-T0.3 (langtemp) | 150 | 93 (62%) | 57 (38%) | 0 (0%) | 0 (0%) | 0 | 1.38 |
| DeepSeek RU-T1.0 (langtemp) | 150 | 48 (32%) | 88 (59%) | 14 (9%) | 0 (0%) | 0 | 1.77 |
| DeepSeek RU-T1.5 (langtemp) | 150 | 39 (26%) | 83 (55%) | 28 (19%) | 0 (0%) | 0 | 1.93 |
| Seven models (7 answers) | 450 | 59 (13%) | 270 (60%) | 110 (24%) | 11 (2%) | 0 | 2.16 |

Share of tasks where the median value of the five B answers occurs two or more times: DeepSeek 99%, Sonnet 100%.

**The 469 answers without a number** (empty `estimate` in `answers_raw.csv`):

- 467 in crossfamily-20261208 (Gemini 450, Mistral 16, Qwen 1). All have empty text: no answer came back (for Gemini the whole first pass). Each such (model, task) was asked once more (467 pairs with two calls, none with more), and the second call returned a number every time, so all seven models have all 450 tasks. The analysis takes the last valid answer; nothing was imputed, no task was dropped.
- 2 in langtemp-20261208 (RU-T1.0-P0.5 1, RU-T1.0-P0.9 1). Not re-asked; the two affected tasks are dropped from Table 4, which uses 148 of 150 tasks.
- DeepSeek and Sonnet main runs (Tables 1–3), diverse and leader runs: 0 answers without a number.

## 8. Temperature 0.3: E_G for the empty cell of Table 4

On all 150 tasks (median of the answers present; one task in each top-p arm has four answers), as the paper's E_G column was computed: default 0.643 (0.529–0.761); English 0.722, Δ +0.079 (+0.010 to +0.146); **T0.3 0.653 (0.535–0.770), Δ +0.010 (−0.036 to +0.058)**; T1.5 0.710, Δ +0.067 (+0.007 to +0.128); top-p 0.5 0.665, Δ +0.022 (−0.021 to +0.065); top-p 0.9 0.643, Δ −0.000 (−0.046 to +0.048). Below: the same on the 148 tasks used for ρp.

DeepSeek, langtemp-20261208, the same 148 tasks as Table 4 (five answers in every arm).

| setting | E_G (95% CI) | ΔE_G vs default (95% CI) |
|---|---|---|
| EN-T1.0 | 0.716 (0.602–0.834) | +0.071 (+0.001 to +0.142) |
| RU-T0.3 | 0.647 (0.535–0.763) | +0.001 (-0.044 to +0.049) |
| RU-T1.0 (default) | 0.645 (0.527–0.764) | — |
| RU-T1.0-P0.5 | 0.667 (0.552–0.784) | +0.022 (-0.023 to +0.066) |
| RU-T1.0-P0.9 | 0.645 (0.531–0.760) | -0.000 (-0.051 to +0.049) |
| RU-T1.5 | 0.708 (0.594–0.829) | +0.063 (+0.000 to +0.125) |

