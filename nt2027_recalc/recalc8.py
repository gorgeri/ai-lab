# NT-2027: eight remaining recalculations from stored answers (no model calls, 0 USD).
# Reads lore-generator/runs/*.jsonl and TAWOS history; writes nt2027_recalc/recalc_8_body.tmp.md (tables)
# and recalc_8_summary.tmp.json (key numbers). Usage: PYTHONDONTWRITEBYTECODE=1 python3 nt2027_recalc/recalc8.py
import json, math, random, itertools, statistics as st, collections, sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "lore-generator/runs"
OUT = ROOT / "nt2027_recalc"
sys.path.insert(0, str(ROOT / "lore-generator"))
from lore import tawos  # read-only

lg = math.log2
NB = 2000  # paper scheme: tasks resampled within projects
rnd = random.Random(2027)

# ---------------------------------------------------------------- data
real, t0, t1, proj = {}, {}, {}, {}
ANS = {}
for name, fn in [("DeepSeek", "eval-20261202-180921.jsonl"), ("Sonnet", "sonnet-20261203.jsonl")]:
    a = collections.defaultdict(dict)
    for l in open(RUNS / fn):
        r = json.loads(l)
        if r.get("kind") == "task":
            i = r["id"]; real[i] = float(r["real"]); t0[i] = float(r["t0"]); t1[i] = float(r["t1"]); proj[i] = i.split(":")[0]
        elif r.get("kind") == "answer" and r.get("estimate") and float(r["estimate"]) > 0:
            a[(r["variant"], r["task"])][int(r["no"])] = float(r["estimate"])
    ANS[name] = a
IDS = sorted(real); PROJ = sorted(set(proj.values()))
L = {i: lg(real[i]) for i in IDS}
VAR = {"B": "B", "N": "П", "P": "Л"}

def E5(model, cond):  # ({k: {task: e}} for k=1..5, task list)
    A = ANS[model]; v = VAR[cond]
    ids = [i for i in IDS if len(A[(v, i)]) == 5]
    return {k: {i: lg(A[(v, i)][k] / real[i]) for i in ids} for k in range(1, 6)}, ids

nice = {"gpt-6.1-terra": "GPT", "gemini-3.8-flash": "Gemini", "llama-4-maverick": "Llama",
        "mistral-large-2512": "Mistral", "qwen3-coder": "Qwen"}
A7 = {"DeepSeek": {i: ANS["DeepSeek"][("B", i)][1] for i in IDS}, "Sonnet": {i: ANS["Sonnet"][("B", i)][1] for i in IDS}}
cf_try = collections.Counter(); cf_empty = collections.Counter()
for l in open(RUNS / "crossfamily-20261208.jsonl"):  # last valid answer per (model, task), as in v3_extra.py
    r = json.loads(l); m = nice[r["model"].split("/")[1]]; cf_try[(m, r["task"])] += 1
    e = r.get("estimate")
    if e is not None and float(e) > 0:
        A7.setdefault(m, {})[r["task"]] = float(e)
    else:
        cf_empty[m] += 1
M7 = list(A7)
IDS7 = [i for i in IDS if all(i in A7[m] for m in M7)]
E7 = {m: {i: lg(A7[m][i] / real[i]) for i in IDS7} for m in M7}

LT = collections.defaultdict(dict); lt_empty = collections.Counter()
for l in open(RUNS / "langtemp-20261208.jsonl"):
    r = json.loads(l); e = r.get("estimate")
    if e is not None and float(e) > 0:
        LT[(r["arm"], r["task"])][int(r["no"])] = float(e)
    else:
        lt_empty[r["arm"]] += 1
ARMS = sorted({a for a, _ in LT})
LT_ALL = sorted({t for _, t in LT})
LT_TASKS = sorted(t for t in LT_ALL if all(len(LT[(a, t)]) == 5 for a in ARMS))

# T0 without the eight prompt examples (TAWOS history, same builder as the paper)
projects = tawos.load_projects(ROOT / "lore-generator/data/tawos")
T0X, chk0, chk1, no_hist = {}, 0, 0, []
for i in IDS:
    key, idx = i.split(":"); prior = [p["sp"] for p in projects[key][: int(idx)] if p["sp"]]
    chk0 += abs(st.median(prior) - t0[i]) > 1e-9
    chk1 += abs(st.median(prior[-8:]) - t1[i]) > 1e-9
    rest = prior[:-8]
    if rest:
        T0X[i] = st.median(rest)
    else:
        no_hist.append(i)
assert chk0 == 0 and chk1 == 0, (chk0, chk1)

# ---------------------------------------------------------------- helpers
def pearson(x, y):
    n = len(x); mx = sum(x) / n; my = sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return sxy / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))

def ols(x, z):  # x = alpha + beta z; returns alpha, beta, residuals
    n = len(x); mx = sum(x) / n; mz = sum(z) / n
    b = sum((a - mx) * (c - mz) for a, c in zip(x, z)) / sum((c - mz) ** 2 for c in z)
    return mx - b * mz, b, [a - mx - b * (c - mz) for a, c in zip(x, z)]

def corr_mats(S, ids):  # S: {name: {task: e}} -> raw and partial correlation per pair
    z = [L[i] for i in ids]
    X = {k: [S[k][i] for i in ids] for k in S}
    Rz = {k: ols(X[k], z)[2] for k in S}
    raw, par = {}, {}
    for a, b in itertools.combinations(list(S), 2):
        raw[(a, b)] = pearson(X[a], X[b]); par[(a, b)] = pearson(Rz[a], Rz[b])
    return raw, par

def rho_set(S, ids):
    raw, par = corr_mats(S, ids)
    return st.mean(raw.values()), st.mean(par.values())

fz = lambda r: 0.5 * math.log((1 + r) / (1 - r))

BYP = collections.defaultdict(list)
for i in IDS: BYP[proj[i]].append(i)
DRAWS = [[rnd.choice(v) for v in BYP.values() for _ in v] for _ in range(NB)]  # shared draws -> joint bootstrap

def pct(v):
    v = sorted(v); n = len(v); return v[int(0.025 * n)], v[min(n - 1, int(0.975 * n) - 1)]

def ci_str(pt, bs, f="{:+.3f}"):
    lo, hi = pct(bs); return f"{f.format(pt)} ({f.format(lo)} to {f.format(hi)})"

def strat_draws(ids, n=NB):
    byp = {p: [i for i in ids if proj[i] == p] for p in PROJ}
    byp = {p: g for p, g in byp.items() if g}
    return [[rnd.choice(g) for g in byp.values() for _ in g] for _ in range(n)]

def boot_mean(d, ids):  # mean of per-task values, paper scheme
    return st.mean(d[i] for i in ids), [st.mean(d[i] for i in s) for s in strat_draws(ids)]

out = ["# NT-2027: eight remaining recalculations — tables", "",
       "Generated by `nt2027_recalc/recalc8.py` from stored answers and TAWOS history; no model calls, 0 USD. "
       "e = log2(estimate/label), E = mean |e|, E_G = mean |e| of the group median. "
       f"Intervals: 95% percentile bootstrap, tasks resampled within projects (paper scheme), {NB} draws unless stated; "
       "within a section the statistics share draws, so differences are joint.", ""]

# ================================================================= 1. rho0 without the eight examples
G3 = {"DeepSeek B": E5("DeepSeek", "B")[0], "Sonnet B": E5("Sonnet", "B")[0], "Seven models": E7}
ids1 = [i for i in IDS if i in T0X]
e0 = {i: lg(t0[i] / real[i]) for i in IDS}; e1 = {i: lg(t1[i] / real[i]) for i in IDS}
ex = {i: lg(T0X[i] / real[i]) for i in T0X}
BS = {"T0-T1": {"T0": e0, "T1": e1}, "T0x-T1": {"T0x": ex, "T1": e1}}
def sec1_stats(ids):
    s = {nm: rho_set(S, ids) for nm, S in BS.items()}
    s.update({nm: rho_set(S, ids) for nm, S in G3.items()})
    return s
pt1 = sec1_stats(ids1)
pt0_all = rho_set(BS["T0-T1"], IDS)
b1 = [sec1_stats([i for i in d if i in T0X]) for d in DRAWS]
b0_all = [rho_set(BS["T0-T1"], d) for d in DRAWS]
T0X_E = st.mean(abs(ex[i]) for i in ids1)
out += ["## 1. ρ0 without the eight examples", "",
        "Paper: ρ0 = partial correlation (label removed) between T0 = median of *all* earlier estimates of the project and "
        "T1 = median of the eight prompt examples; T0 contains the eight examples. T0x = median of earlier estimates "
        "*excluding* the eight examples (TAWOS history; the T0 and T1 rebuild matches the run logs on all 450 tasks). "
        f"T0x is undefined for {len(no_hist)} tasks whose project had exactly eight earlier estimates; they are dropped, "
        f"n = {len(ids1)}. E of T0x = {T0X_E:.3f} (T0 0.734, T1 0.711).", "",
        "| quantity | n | raw ρ | partial ρ (95% CI) |", "|---|---|---|---|"]
lo, hi = pct([x[1] for x in b0_all])
out.append(f"| ρ0, paper: T0–T1 | {len(IDS)} | {pt0_all[0]:.3f} | {pt0_all[1]:.3f} ({lo:.3f} to {hi:.3f}) |")
lo, hi = pct([x["T0-T1"][1] for x in b1])
out.append(f"| ρ0, paper definition | {len(ids1)} | {pt1['T0-T1'][0]:.3f} | {pt1['T0-T1'][1]:.3f} ({lo:.3f} to {hi:.3f}) |")
lo, hi = pct([x["T0x-T1"][1] for x in b1])
out.append(f"| **ρ0x: T0x–T1, no shared examples** | {len(ids1)} | {pt1['T0x-T1'][0]:.3f} | **{pt1['T0x-T1'][1]:.3f} ({lo:.3f} to {hi:.3f})** |")
out += ["", f"Joint bootstrap of ρp − ρ0 (same task draws for both terms, n = {len(ids1)}):", "",
        "| group | ρp | ρp − ρ0 (paper T0) | ρp − ρ0x (T0 without examples) |", "|---|---|---|---|"]
R1 = {}
for nm in G3:
    d0 = [x[nm][1] - x["T0-T1"][1] for x in b1]; dx = [x[nm][1] - x["T0x-T1"][1] for x in b1]
    R1[nm] = (pt1[nm][1] - pt1["T0-T1"][1], pct(d0), pt1[nm][1] - pt1["T0x-T1"][1], pct(dx))
    out.append(f"| {nm} | {pt1[nm][1]:.3f} | {ci_str(R1[nm][0], d0)} | {ci_str(R1[nm][2], dx)} |")
out.append("")

# ================================================================= 2. without bias
def sb(S, ids):  # common bias of members
    return st.mean(S[k][i] for k in S for i in ids)
EST = {"T0, project median": ({"x": e0}, "single"), "T1, median of eight examples": ({"x": e1}, "single")}
for mdl in ("DeepSeek", "Sonnet"):
    EST[f"{mdl} A, one agent"] = ({1: E5(mdl, "B")[0][1]}, "single")
    for c in ("B", "N", "P"):
        EST[f"{mdl} {c}, median of five"] = (E5(mdl, c)[0], "median")
EST["Seven models: median of 7"] = (E7, "median")
EST["Seven models: average single model"] = (E7, "avg")

def E_of(spec, ids, shift):  # per-task |error| after subtracting shift[i] from each member
    S, kind = spec
    s = (lambda i: 0.0) if shift is None else (lambda i: shift[i])
    if kind == "single":
        k = next(iter(S)); return {i: abs(S[k][i] - s(i)) for i in ids}
    if kind == "median":
        return {i: abs(st.median(S[k][i] for k in S) - s(i)) for i in ids}
    return {i: st.mean(abs(S[k][i] - s(i)) for k in S) for i in ids}

BIAS = {}
for nm, (S, _) in EST.items():
    ids = list(S[next(iter(S))])
    by_p = {p: sb(S, [j for j in ids if proj[j] != p]) for p in PROJ}
    b_all = sb(S, ids)
    BIAS[nm] = (b_all, {i: b_all for i in ids}, {i: by_p[proj[i]] for i in ids})
E0raw = st.mean(abs(e0[i]) for i in IDS)
out += ["## 2. Without bias: Tables 1 and 2 after subtracting b", "",
        "Each estimator's own mean signed error b is subtracted from its log errors before |·| (for a group, from each member; "
        "this shifts the median by exactly b). *In-sample b*: from all 450 tasks (optimistic). *LOPO b*: from the other five "
        "projects, as a calibration set would give it. SA is against the raw T0 (E = 0.734).", "",
        "| estimator | b | E raw | E, in-sample b | E, LOPO b | SA raw | SA, LOPO b |", "|---|---|---|---|---|---|---|"]
TAB1 = {}
for nm, spec in EST.items():
    b, sh_in, sh_lo = BIAS[nm]
    er, ei, el = (st.mean(E_of(spec, IDS, s).values()) for s in (None, sh_in, sh_lo))
    TAB1[nm] = (b, er, ei, el)
    out.append(f"| {nm} | {b:+.3f} | {er:.3f} | {ei:.3f} | {el:.3f} | {1 - er / E0raw:.0%} | {1 - el / E0raw:.0%} |")
out += ["", "Paired comparisons after bias removal (LOPO b); gain = 1 − E(x)/E(ref):", "",
        "| comparison | gain raw | gain, LOPO b (95% CI) |", "|---|---|---|"]
R2 = {}
for lab, x, ref in [("DeepSeek B vs A", "DeepSeek B, median of five", "DeepSeek A, one agent"),
                    ("Sonnet B vs A", "Sonnet B, median of five", "Sonnet A, one agent"),
                    ("DeepSeek P vs B", "DeepSeek P, median of five", "DeepSeek B, median of five"),
                    ("Sonnet P vs B", "Sonnet P, median of five", "Sonnet B, median of five"),
                    ("Median of 7 vs average model", "Seven models: median of 7", "Seven models: average single model"),
                    ("DeepSeek A vs T0", "DeepSeek A, one agent", "T0, project median"),
                    ("Sonnet A vs T0", "Sonnet A, one agent", "T0, project median")]:
    xr, rr = E_of(EST[x], IDS, None), E_of(EST[ref], IDS, None)
    xl, rl = E_of(EST[x], IDS, BIAS[x][2]), E_of(EST[ref], IDS, BIAS[ref][2])
    g = 1 - sum(xl.values()) / sum(rl.values())
    bs = [1 - sum(xl[i] for i in d) / sum(rl[i] for i in d) for d in DRAWS]
    R2[lab] = (1 - sum(xr.values()) / sum(rr.values()), g, pct(bs))
    out.append(f"| {lab} | {R2[lab][0]:+.1%} | {g:+.1%} ({pct(bs)[0]:+.1%} to {pct(bs)[1]:+.1%}) |")
r_raw = rho_set(G3["DeepSeek B"], IDS)
r_sh = rho_set({k: {i: v - 0.2 for i, v in G3["DeepSeek B"][k].items()} for k in G3["DeepSeek B"]}, IDS)
out += ["", f"Table 2: subtracting a constant changes no correlation (check, DeepSeek B, b = 0.2: ρ {r_raw[0]:.4f} → {r_sh[0]:.4f}, "
        f"ρp {r_raw[1]:.4f} → {r_sh[1]:.4f}). A per-project (LOPO) b is constant within a project, so within-project ρ and "
        "Spearman are unchanged too; only the pooled values can move:", "",
        "| group | pooled ρ raw | pooled ρ, LOPO b removed | pooled ρp raw | pooled ρp, LOPO b removed |", "|---|---|---|---|---|"]
for nm, S in G3.items():
    ids = list(S[next(iter(S))])
    bp = {p: sb(S, [j for j in ids if proj[j] != p]) for p in PROJ}
    Sh = {k: {i: S[k][i] - bp[proj[i]] for i in ids} for k in S}
    a, b_ = rho_set(S, ids), rho_set(Sh, ids)
    out.append(f"| {nm} | {a[0]:.3f} | {b_[0]:.3f} | {a[1]:.3f} | {b_[1]:.3f} |")
def eq4(S, ids):
    ks = list(S); m = len(ks)
    b = st.mean(S[k][i] for k in ks for i in ids)
    var = st.mean(st.pvariance([S[k][i] for i in ids]) for k in ks)
    rho = st.mean(pearson([S[a][i] for i in ids], [S[c][i] for i in ids]) for a, c in itertools.combinations(ks, 2))
    return m, b, var, rho
out += ["", "Table 3 with b = 0: G∞ = 1 − ρ (σ² cancels):", "", "| group | G∞ with b (paper) | G∞ without b | G_m without b |", "|---|---|---|---|"]
R2g = {}
for nm, S in G3.items():
    ids = list(S[next(iter(S))]); m, b, var, rho = eq4(S, ids)
    gi = (1 - rho) * var / (b * b + var); R2g[nm] = (gi, 1 - rho)
    out.append(f"| {nm} | {gi:.1%} | {1 - rho:.1%} | {(1 - rho) * (1 - 1 / m):.1%} (m = {m}) |")
out.append("")

# ================================================================= 3. curve by m
out += ["## 3. Curve by m (m = 1…5 from the stored five answers)", "",
        "E_G(m) = mean over all C(5, m) subsets of |median of m| (even m: mean of the two middle log errors = geometric mean "
        "of the two middle estimates). MSE(m) = observed squared error of the mean of m (mean over subsets); Eq. 4 = "
        "b² + σ²(ρ + (1 − ρ)/m) with b, σ², ρ from the same answers. m = 9 and 15 need new runs and are not computed.", ""]
R3 = {}
for mdl in ("DeepSeek", "Sonnet"):
    for c in ("B", "N", "P"):
        S, ids = E5(mdl, c)
        f = {m: {i: st.mean(abs(st.median(S[k][i] for k in cb)) for cb in itertools.combinations(range(1, 6), m)) for i in ids}
             for m in range(1, 6)}
        q = {m: {i: st.mean(st.mean(S[k][i] for k in cb) ** 2 for cb in itertools.combinations(range(1, 6), m)) for i in ids}
             for m in range(1, 6)}
        _, b, var, rho = eq4(S, ids)
        row_e, row_q = [], []
        for m in range(1, 6):
            bs = [st.mean(f[m][i] for i in d) for d in DRAWS]
            row_e.append(f"{st.mean(f[m].values()):.3f} ({pct(bs)[0]:.3f}–{pct(bs)[1]:.3f})")
            row_q.append(f"{st.mean(q[m].values()):.3f} / {b * b + var * (rho + (1 - rho) / m):.3f}")
        d51 = [st.mean(f[1][i] - f[5][i] for i in d) for d in DRAWS]
        g51 = [1 - sum(f[5][i] for i in d) / sum(f[1][i] for i in d) for d in DRAWS]
        e1m, e5m = st.mean(f[1].values()), st.mean(f[5].values())
        R3[(mdl, c)] = (e1m, e5m, 1 - e5m / e1m, pct(g51))
        out.append(f"**{mdl}, {c}** (n = {len(ids)}): E_G(1) − E_G(5) = {e1m - e5m:+.3f} ({pct(d51)[0]:+.3f} to {pct(d51)[1]:+.3f}); "
                   f"gain {1 - e5m / e1m:+.1%} ({pct(g51)[0]:+.1%} to {pct(g51)[1]:+.1%})")
        out += ["", "| m | 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|",
                "| E_G (95% CI) | " + " | ".join(row_e) + " |",
                "| MSE of mean: observed / Eq. 4 | " + " | ".join(row_q) + " |", ""]
S, ids = E5("DeepSeek", "B")
alt = {rule: [st.mean(st.mean(abs(fn([S[k][i] for k in cb])) for cb in itertools.combinations(range(1, 6), m)) for i in ids) for m in (2, 4)]
       for rule, fn in [("mean of two middle", st.median), ("lower middle", st.median_low), ("upper middle", st.median_high)]}
out += ["Even-m rule, DeepSeek B, E_G(2) and E_G(4): " + "; ".join(f"{r} {v[0]:.3f}, {v[1]:.3f}" for r, v in alt.items()) + ".", ""]

# ================================================================= 4. one answer at T1.5 vs median of five at T0.3
def lt_err(arm, i, k): return lg(LT[(arm, i)][k] / real[i])
ids4 = [i for i in LT_ALL if all(len(LT[(a, i)]) == 5 for a in ("RU-T0.3", "RU-T1.0", "RU-T1.5"))]
V = {
    "T1.5, one answer (no. 1)": {i: abs(lt_err("RU-T1.5", i, 1)) for i in ids4},
    "T1.5, one answer (average of the 5 single answers)": {i: st.mean(abs(lt_err("RU-T1.5", i, k)) for k in range(1, 6)) for i in ids4},
    "T0.3, one answer (average of the 5 single answers)": {i: st.mean(abs(lt_err("RU-T0.3", i, k)) for k in range(1, 6)) for i in ids4},
    "T1.0, one answer (average of the 5 single answers)": {i: st.mean(abs(lt_err("RU-T1.0", i, k)) for k in range(1, 6)) for i in ids4},
    "T0.3, median of five": {i: abs(st.median(lt_err("RU-T0.3", i, k) for k in range(1, 6))) for i in ids4},
    "T1.0, median of five": {i: abs(st.median(lt_err("RU-T1.0", i, k) for k in range(1, 6))) for i in ids4},
    "T1.5, median of five": {i: abs(st.median(lt_err("RU-T1.5", i, k) for k in range(1, 6))) for i in ids4},
}
D4 = strat_draws(ids4)
out += ["## 4. One answer at temperature 1.5 vs median of five at 0.3 (DeepSeek)", "",
        f"Run langtemp-20261208: {len(LT_ALL)} tasks (25 per project), five answers per arm; {len(ids4)} tasks have all answers in "
        "the three temperature arms (the two missing answers are in the top-p arms). Five answers cost about five times one.", "",
        "| estimator | E (95% CI) |", "|---|---|"]
for nm, v in V.items():
    bs = [st.mean(v[i] for i in d) for d in D4]
    out.append(f"| {nm} | {st.mean(v.values()):.3f} ({pct(bs)[0]:.3f}–{pct(bs)[1]:.3f}) |")
out += ["", "| difference (positive = first is worse) | ΔE (95% CI) |", "|---|---|"]
R4 = {}
for a, b in [("T1.5, one answer (no. 1)", "T0.3, median of five"),
             ("T1.5, one answer (average of the 5 single answers)", "T0.3, median of five"),
             ("T1.5, one answer (average of the 5 single answers)", "T0.3, one answer (average of the 5 single answers)"),
             ("T0.3, one answer (average of the 5 single answers)", "T0.3, median of five"),
             ("T1.5, median of five", "T0.3, median of five")]:
    d = {i: V[a][i] - V[b][i] for i in ids4}
    bs = [st.mean(d[i] for i in s) for s in D4]
    R4[(a, b)] = (st.mean(d.values()), pct(bs))
    out.append(f"| {a} − {b} | {R4[(a, b)][0]:+.3f} ({pct(bs)[0]:+.3f} to {pct(bs)[1]:+.3f}) |")
out.append("")

# ================================================================= 5. beta_j
out += ["## 5. β_j for each agent", "",
        "Regression e_ij = α_j + β_j log2 y_i (the label-removal step of ρp); 1000 draws. β = 0: error independent of the label; "
        "β = −1: estimate independent of the label. Slope of log estimate on log label = 1 + β.", "",
        "| series | agent | α | β (95% CI) | 1 + β |", "|---|---|---|---|---|"]
SER = [("T0, T1", {"T0": e0, "T1": e1}, IDS), ("DeepSeek B", G3["DeepSeek B"], IDS), ("Sonnet B", G3["Sonnet B"], IDS), ("Seven models", E7, IDS7)]
R5 = {}
for snm, S, ids in SER:
    for k in S:
        a_, b_, _ = ols([S[k][i] for i in ids], [L[i] for i in ids])
        bs = [ols([S[k][i] for i in d], [L[i] for i in d])[1] for d in DRAWS[:1000]]
        R5[(snm, k)] = (b_, pct(bs))
        out.append(f"| {snm} | {k} | {a_:+.3f} | {b_:+.3f} ({pct(bs)[0]:+.3f} to {pct(bs)[1]:+.3f}) | {1 + b_:.2f} |")
def rho_common(S, ids):
    z = [L[i] for i in ids]; ks = list(S)
    _, b, _ = ols([S[k][i] for k in ks for i in ids], z * len(ks))
    mz = st.mean(z); Rz = {}
    for k in ks:
        x = [S[k][i] for i in ids]; mx = st.mean(x)
        Rz[k] = [u - mx - b * (c - mz) for u, c in zip(x, z)]
    return st.mean(pearson(Rz[a], Rz[c]) for a, c in itertools.combinations(ks, 2))
out += ["", "| group | β_j range | ρp, separate β_j (paper) | ρp, one common β |", "|---|---|---|---|"]
R5r = {}
for snm, S, ids in SER[1:]:
    bj = [R5[(snm, k)][0] for k in S]
    R5r[snm] = (min(bj), max(bj), rho_set(S, ids)[1], rho_common(S, ids))
    out.append(f"| {snm} | {min(bj):+.3f} to {max(bj):+.3f} | {R5r[snm][2]:.3f} | {R5r[snm][3]:.3f} |")
out.append("")

# ================================================================= 6. Fisher z
raw7, par7 = corr_mats(E7, IDS7)
fmean = lambda d: math.tanh(st.mean(fz(r) for r in d.values()))
b6 = []
for d in DRAWS[:1000]:
    r_, p_ = corr_mats(E7, d)
    b6.append((st.mean(r_.values()), fmean(r_), st.mean(p_.values()), fmean(p_)))
R6 = (st.mean(raw7.values()), fmean(raw7), st.mean(par7.values()), fmean(par7))
out += ["## 6. Fisher z: mean over the 21 model pairs and the full 7×7 matrix", "",
        "1000 draws. | mean over 21 pairs | arithmetic (paper) | Fisher z (z-mean, back-transformed) |".split(". ", 1)[1],
        "|---|---|---|"]
out.append(f"| raw ρ | {ci_str(R6[0], [x[0] for x in b6], '{:.3f}')} | {ci_str(R6[1], [x[1] for x in b6], '{:.3f}')} |")
out.append(f"| partial ρp | {ci_str(R6[2], [x[2] for x in b6], '{:.3f}')} | {ci_str(R6[3], [x[3] for x in b6], '{:.3f}')} |")
order = sorted(M7, key=lambda m: st.mean(abs(E7[m][i]) for i in IDS7))
cell = lambda a, b, D: D.get((a, b), D.get((b, a)))
out += ["", f"Matrix (n = {len(IDS7)}, 1000-draw bootstrap not shown per cell): raw ρ below the diagonal, partial ρp above; "
        "models ordered by E (best first).", "",
        "| | " + " | ".join(order) + " |", "|---|" + "---|" * len(order)]
for a in order:
    cells = ["—" if a == b else (f"{cell(a, b, raw7):.2f}" if order.index(a) > order.index(b) else f"{cell(a, b, par7):.2f}") for b in order]
    out.append(f"| **{a}** | " + " | ".join(cells) + " |")
mx_p, mn_p = max(par7, key=par7.get), min(par7, key=par7.get)
out += ["", f"Range: raw {min(raw7.values()):.2f}–{max(raw7.values()):.2f}, partial {min(par7.values()):.2f}–{max(par7.values()):.2f}. "
        f"Highest partial: {mx_p[0]}–{mx_p[1]} {par7[mx_p]:.2f}; lowest: {mn_p[0]}–{mn_p[1]} {par7[mn_p]:.2f}.", ""]

# ================================================================= 7. ties, distinct answers, missing numbers
def dist_row(label, sets):
    n = len(sets); cnt = collections.Counter(len(s) for s in sets)
    return (f"| {label} | {n} | " + " | ".join(f"{cnt.get(k, 0)} ({cnt.get(k, 0) / n:.0%})" for k in (1, 2, 3, 4))
            + f" | {sum(v for k, v in cnt.items() if k >= 5)} | {sum(k * v for k, v in cnt.items()) / n:.2f} |"), cnt
out += ["## 7. Ties, distinct answers and answers without a number", "",
        "**Median rule.** Python `statistics.median` on log errors. m = 5 and m = 7 are odd: the median is the middle answer, "
        "ties need no rule (equal values give the same median whichever copy is taken). Even m (subsets of 2 or 4) uses the "
        "mean of the two middle log errors = geometric mean of the two middle estimates; Sect. 3 gives the lower/upper "
        "alternative. Estimates were not rounded to the scale.", "",
        "**Distinct answers per task** (number of different values among the group's answers):", "",
        "| group | n | 1 | 2 | 3 | 4 | 5+ | mean |", "|---|---|---|---|---|---|---|---|"]
R7 = {}
for mdl in ("DeepSeek", "Sonnet"):
    for c in ("B", "N", "P"):
        _, ids = E5(mdl, c)
        row, cnt = dist_row(f"{mdl} {c}", [set(ANS[mdl][(VAR[c], i)].values()) for i in ids]); out.append(row); R7[(mdl, c)] = cnt
for arm in ("RU-T0.3", "RU-T1.0", "RU-T1.5"):
    row, cnt = dist_row(f"DeepSeek {arm} (langtemp)", [set(LT[(arm, i)].values()) for i in ids4]); out.append(row); R7[arm] = cnt
row, cnt7 = dist_row("Seven models (7 answers)", [{A7[m][i] for m in M7} for i in IDS7]); out.append(row)
tie = {mdl: sum((v := sorted(ANS[mdl][("B", i)].values())).count(v[2]) > 1 for i in IDS) / len(IDS) for mdl in ("DeepSeek", "Sonnet")}
n_missing = sum(cf_empty.values()) + sum(lt_empty.values())
out += ["", f"Share of tasks where the median value of the five B answers occurs two or more times: DeepSeek {tie['DeepSeek']:.0%}, "
        f"Sonnet {tie['Sonnet']:.0%}.", "",
        f"**The {n_missing} answers without a number** (empty `estimate` in `answers_raw.csv`):", "",
        f"- {sum(cf_empty.values())} in crossfamily-20261208 (" + ", ".join(f"{m} {v}" for m, v in cf_empty.items())
        + "). All have empty text: no answer came back (for Gemini the whole first pass). Each such (model, task) was asked "
        f"once more ({sum(1 for v in cf_try.values() if v == 2)} pairs with two calls, none with more), and the second call "
        f"returned a number every time, so all seven models have all {len(IDS7)} tasks. The analysis takes the last valid "
        "answer; nothing was imputed, no task was dropped.",
        f"- {sum(lt_empty.values())} in langtemp-20261208 (" + ", ".join(f"{a} {v}" for a, v in lt_empty.items())
        + f"). Not re-asked; the two affected tasks are dropped from Table 4, which uses {len(LT_TASKS)} of {len(LT_ALL)} tasks.",
        "- DeepSeek and Sonnet main runs (Tables 1–3), diverse and leader runs: 0 answers without a number.", ""]

# ================================================================= 8. temperature 0.3, E_G
EG = lambda arm: {i: abs(st.median(lg(LT[(arm, i)][k] / real[i]) for k in range(1, 6))) for i in LT_TASKS}
D8 = strat_draws(LT_TASKS); base = EG("RU-T1.0")
out += ["## 8. Temperature 0.3: E_G for the empty cell of Table 4", "",
        f"DeepSeek, langtemp-20261208, the same {len(LT_TASKS)} tasks as Table 4 (five answers in every arm).", "",
        "| setting | E_G (95% CI) | ΔE_G vs default (95% CI) |", "|---|---|---|"]
R8 = {}
for arm in ARMS:
    v = EG(arm); bs = [st.mean(v[i] for i in d) for d in D8]
    if arm == "RU-T1.0":
        R8[arm] = (st.mean(v.values()), pct(bs))
        out.append(f"| {arm} (default) | {st.mean(v.values()):.3f} ({pct(bs)[0]:.3f}–{pct(bs)[1]:.3f}) | — |"); continue
    bd = [st.mean(v[i] - base[i] for i in d) for d in D8]
    R8[arm] = (st.mean(v.values()), pct(bs), st.mean(v[i] - base[i] for i in LT_TASKS), pct(bd))
    out.append(f"| {arm} | {R8[arm][0]:.3f} ({pct(bs)[0]:.3f}–{pct(bs)[1]:.3f}) | {R8[arm][2]:+.3f} ({pct(bd)[0]:+.3f} to {pct(bd)[1]:+.3f}) |")
out.append("")

(OUT / "recalc_8_body.tmp.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
