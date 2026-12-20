# Extra statistics for paper v3 from existing logs (no model calls, 0 USD).
# Answers reviews of 2026-12-16: Eq. 4 check, standardized accuracy, model subsets,
# within-project correlations, CI for partial-rho differences. Usage: python3 analysis/v3_extra.py
import json, math, random, itertools, statistics as st, collections, sys
from pathlib import Path
sys.path.insert(0, "analysis")
from decomp import load, pearson, resid, R

lg = math.log2
rnd = random.Random(7)

def spearman(x, y):
    rk = lambda v: {i: r for r, i in enumerate(sorted(range(len(v)), key=v.__getitem__))}
    a, b = rk(x), rk(y)
    return pearson([a[i] for i in range(len(x))], [b[i] for i in range(len(y))])

def pairs(E):
    return list(itertools.combinations(list(E), 2))

def partial_mean(E, ids, z):
    return st.mean(pearson(resid([E[a][i] for i in ids], z), resid([E[b][i] for i in ids], z)) for a, b in pairs(E))

def within_project(E, ids, proj, L):
    rows = []
    for p in sorted({proj[i] for i in ids}):
        pi = [i for i in ids if proj[i] == p]; z = [L[i] for i in pi]
        try:
            raw = st.mean(pearson([E[a][i] for i in pi], [E[b][i] for i in pi]) for a, b in pairs(E))
            par = partial_mean(E, pi, z)
            sp = st.mean(spearman([E[a][i] for i in pi], [E[b][i] for i in pi]) for a, b in pairs(E))
            rows.append((p, raw, par, sp))
        except ZeroDivisionError:
            pass
    return rows

def eq4(E, ids):
    m = len(E); e = [[E[k][i] for k in E] for i in ids]
    b = st.mean(x for r in e for x in r)
    var = st.mean(st.pvariance([E[k][i] for i in ids]) for k in E)
    rho = st.mean(pearson([E[a][i] for i in ids], [E[c][i] for i in ids]) for a, c in pairs(E))
    return dict(m=m, b=b, var=var, rho=rho,
                obs_mse=st.mean(st.mean(r) ** 2 for r in e), pred_mse=b * b + var * (rho + (1 - rho) / m),
                obs_div=st.mean(st.pvariance(r) for r in e), pred_div=var * (1 - rho) * (1 - 1 / m),
                limit=b * b + rho * var)

def boot_diff(d, strata, n=2000):
    g = collections.defaultdict(list)
    for v, s in zip(d, strata): g[s].append(v)
    bs = sorted(sum(sum(rnd.choice(x) for _ in x) for x in g.values()) / len(d) for _ in range(n))
    return st.mean(d), bs[n // 40], bs[n - n // 40 - 1]

out = ["# v3 extra statistics (2026-12-17, existing logs, 0 USD)", "",
       "Errors e = log2(estimate/label). MAE = mean |e|. SA = 1 - MAE/MAE(T0), T0 = project median of earlier estimates.", ""]

real, t0, t1, proj, ans, _ = load(R / "eval-20261202-180921.jsonl")
_, _, _, _, ans_s, _ = load(R / "sonnet-20261203.jsonl")
L = {i: lg(real[i]) for i in real}
mae_t0 = st.mean(abs(lg(t0[i] / real[i])) for i in real)
mae_t1 = st.mean(abs(lg(t1[i] / real[i])) for i in real)
out.append(f"Baselines on {len(real)} tasks: MAE T0 {mae_t0:.3f}, T1 {mae_t1:.3f} (SA of T1 {1 - mae_t1 / mae_t0:.1%})")

sets = {}
for nm, A in [("DeepSeek B repeats", ans), ("Sonnet B repeats", ans_s)]:
    ids = [i for i in real if len(A[("B", i)]) == 5]
    sets[nm] = ({k: {i: lg(A[("B", i)][k] / real[i]) for i in ids} for k in range(1, 6)}, ids)
    med = st.mean(abs(lg(st.median(A[("B", i)].values()) / real[i])) for i in ids)
    one = st.mean(abs(lg(A[("B", i)][1] / real[i])) for i in ids)
    out.append(f"{nm}: answer-1 MAE {one:.3f} (SA {1 - one / mae_t0:.1%}), median-of-5 MAE {med:.3f} (SA {1 - med / mae_t0:.1%})")

A7 = {"DeepSeek": {i: ans[("B", i)][1] for i in real if 1 in ans[("B", i)]},
      "Sonnet": {i: ans_s[("B", i)][1] for i in real if 1 in ans_s[("B", i)]}}
nice = {"gpt-6.1-terra": "GPT", "gemini-3.8-flash": "Gemini", "llama-4-maverick": "Llama",
        "mistral-large-2512": "Mistral", "qwen3-coder": "Qwen"}
for l in open(R / "crossfamily-20261208.jsonl"):
    r = json.loads(l); e = r.get("estimate")
    if e is not None and float(e) > 0: A7.setdefault(nice[r["model"].split("/")[1]], {})[r["task"]] = float(e)
ids7 = [i for i in real if all(i in A7[m] for m in A7)]
E7 = {m: {i: lg(A7[m][i] / real[i]) for i in ids7} for m in A7}
sets["Seven models, one answer"] = (E7, ids7)

out += ["", "## Eq. 4 check: mean of m, observed vs predicted from b, sigma^2, rho", "",
        "| set | m | b | sigma^2 | rho | obs MSE mean | pred MSE | obs D | pred D | limit b^2+rho*sigma^2 |", "|---|---|---|---|---|---|---|---|---|---|"]
for nm, (E, ids) in sets.items():
    q = eq4(E, ids)
    out.append(f"| {nm} | {q['m']} | {q['b']:.3f} | {q['var']:.3f} | {q['rho']:.3f} | {q['obs_mse']:.3f} | {q['pred_mse']:.3f} | "
               f"{q['obs_div']:.3f} | {q['pred_div']:.3f} | {q['limit']:.3f} |")

out += ["", "## Within-project correlations (equal project weight)", "",
        "| set | pooled partial rho | within raw rho | within partial rho | within Spearman | project range partial |", "|---|---|---|---|---|---|"]
for nm, (E, ids) in sets.items():
    rows = within_project(E, ids, proj, L)
    out.append(f"| {nm} | {partial_mean(E, ids, [L[i] for i in ids]):.3f} | {st.mean(r[1] for r in rows):.3f} | {st.mean(r[2] for r in rows):.3f} | "
               f"{st.mean(r[3] for r in rows):.3f} | {min(r[2] for r in rows):.2f}-{max(r[2] for r in rows):.2f} |")

out += ["", f"## Seven models on {len(ids7)} tasks: accuracy, SA, subsets", "", "| estimator | MAE | SA vs T0 |", "|---|---|---|"]
mae = {m: st.mean(abs(E7[m][i]) for i in ids7) for m in E7}
t0s = st.mean(abs(lg(t0[i] / real[i])) for i in ids7)
for m in sorted(mae, key=mae.get): out.append(f"| {m} | {mae[m]:.3f} | {1 - mae[m] / t0s:.1%} |")
med7 = {i: abs(st.median([E7[m][i] for m in E7])) for i in ids7}
avg1 = st.mean(mae.values()); m7 = st.mean(med7.values()); t1s = st.mean(abs(lg(t1[i] / real[i])) for i in ids7)
out.append(f"| median of 7 | {m7:.3f} | {1 - m7 / t0s:.1%} |")
out.append(f"| T1 | {t1s:.3f} | {1 - t1s / t0s:.1%} |")
out.append(f"| T0 | {t0s:.3f} | 0.0% |")
g, lo, hi = boot_diff([st.mean(abs(E7[m][i]) for m in E7) - med7[i] for i in ids7], [proj[i] for i in ids7])
out.append(f"\nMedian of 7 vs average single model ({avg1:.3f}): gain {g:+.3f} ({g / avg1:+.1%}), project-stratified 95% [{lo:+.3f}, {hi:+.3f}]")
best = min(mae, key=mae.get)
g, lo, hi = boot_diff([abs(E7[best][i]) - med7[i] for i in ids7], [proj[i] for i in ids7])
out.append(f"Median of 7 vs best model ({best}): gain {g:+.3f}, [{lo:+.3f}, {hi:+.3f}]")
out += ["", "| k models | subsets | mean MAE of median | min | max |", "|---|---|---|---|---|"]
for k in range(1, 8):
    v = [st.mean(abs(st.median([E7[m][i] for m in c])) for i in ids7) for c in itertools.combinations(E7, k)]
    out.append(f"| {k} | {len(v)} | {st.mean(v):.3f} | {min(v):.3f} | {max(v):.3f} |")

out += ["", "## Repeats of one model: MAE of the median of m answers (mean over subsets)", "", "| model | m=1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|"]
for nm in ["DeepSeek B repeats", "Sonnet B repeats"]:
    E, ids = sets[nm]
    row = [st.mean(st.mean(abs(st.median([E[k][i] for k in c])) for i in ids) for c in itertools.combinations(range(1, 6), m)) for m in range(1, 6)]
    out.append(f"| {nm} | " + " | ".join(f"{x:.3f}" for x in row) + " |")

LT = collections.defaultdict(dict)
for l in open(R / "langtemp-20261208.jsonl"):
    r = json.loads(l); e = r.get("estimate")
    if e is not None and float(e) > 0: LT[(r["arm"], r["task"])][int(r["no"])] = float(e)
arms = sorted({a for a, _ in LT})
tasks = sorted({t for _, t in LT if all(len(LT[(a, t)]) == 5 for a in arms)})

def prho(arm, tk):
    z = [L[i] for i in tk]
    E = {k: [lg(LT[(arm, i)][k] / real[i]) for i in tk] for k in range(1, 6)}
    return st.mean(pearson(resid(E[a], z), resid(E[b], z)) for a, b in itertools.combinations(E, 2))

out += ["", f"## Prompt changes (DeepSeek, {len(tasks)} tasks with 5 answers in every arm): partial rho vs RU-T1.0",
        "", "| arm | partial rho | diff vs RU-T1.0 | 95% CI (project-stratified task bootstrap, 500) |", "|---|---|---|---|"]
byp = collections.defaultdict(list)
for t in tasks: byp[proj[t]].append(t)
base = prho("RU-T1.0", tasks)
draws = []
for _ in range(500):
    tk = [rnd.choice(g) for g in byp.values() for _ in g]
    draws.append({a: prho(a, tk) for a in arms})
for a in arms:
    if a == "RU-T1.0": out.append(f"| {a} | {base:.3f} | — | — |"); continue
    dd = sorted(x[a] - x["RU-T1.0"] for x in draws)
    out.append(f"| {a} | {prho(a, tasks):.3f} | {prho(a, tasks) - base:+.3f} | [{dd[12]:+.3f}, {dd[487]:+.3f}] |")

Path("analysis/v3-extra-result.md").write_text("\n".join(out) + "\n"); print("\n".join(out))

# --- out-of-sample check of Eq. 4: fit b, sigma^2, rho on 5 projects, predict mean-of-m MSE on the 6th ---
oos = ["", "## Eq. 4 out of sample (leave one project out)", "",
       "| set | project | predicted MSE of mean | observed | predicted gain ceiling G_inf | rel. error |", "|---|---|---|---|---|---|"]
for nm, (E, ids) in sets.items():
    errs = []
    for p in sorted({proj[i] for i in ids}):
        tr = [i for i in ids if proj[i] != p]; te = [i for i in ids if proj[i] == p]
        q = eq4(E, tr); qt = eq4(E, te)
        # predict test MSE of mean using training rho and the test members' own b, sigma^2 (members observable without a group)
        pred = qt["b"] ** 2 + qt["var"] * (q["rho"] + (1 - q["rho"]) / q["m"])
        ginf = (1 - q["rho"]) * qt["var"] / (qt["b"] ** 2 + qt["var"])
        errs.append(abs(pred - qt["obs_mse"]) / qt["obs_mse"])
        oos.append(f"| {nm} | {p} | {pred:.3f} | {qt['obs_mse']:.3f} | {ginf:.1%} | {errs[-1]:.1%} |")
    oos.append(f"| {nm} | mean | | | | {st.mean(errs):.1%} |")
q_all = {nm: eq4(E, ids) for nm, (E, ids) in sets.items()}
oos += ["", "Gain ceiling G_inf = (1-rho)sigma^2/(b^2+sigma^2), gain at m = G_inf(1-1/m):"]
for nm, q in q_all.items():
    gi = (1 - q["rho"]) * q["var"] / (q["b"] ** 2 + q["var"])
    oos.append(f"{nm}: G_inf {gi:.1%}, at m={q['m']} {gi * (1 - 1 / q['m']):.1%}, observed MSE gain of the mean "
               f"{1 - q['obs_mse'] / (q['b'] ** 2 + q['var'] + 0):.1%} (single-member MSE {q['b'] ** 2 + q['var']:.3f})")
Path("analysis/v3-extra-result.md").write_text(Path("analysis/v3-extra-result.md").read_text() + "\n".join(oos) + "\n"); print("\n".join(oos))
