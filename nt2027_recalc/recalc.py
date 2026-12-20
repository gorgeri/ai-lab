# NT-2027 recalculation from stored answers (no model calls). Reads only; writes into nt2027_recalc/.
# 1) answers_raw.csv: every stored model answer used by the paper.
# 2) recalc_results.md: project-cluster bootstrap, median vs mean aggregation, alternative T0 baselines,
#    confidence intervals for the main claim (H2 / gain ceiling).
# Usage: PYTHONDONTWRITEBYTECODE=1 python3 nt2027_recalc/recalc.py
import csv, json, math, random, re, statistics as st, collections, itertools, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "lore-generator/runs"
OUT = ROOT / "nt2027_recalc"
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "lore-generator"))
from lore import tawos  # read-only use of the original task builder

lg = math.log2
NB = 10000          # cluster bootstrap draws
NB_TASK = 4000      # within-project task bootstrap draws (paper's scheme, for comparison)
rnd = random.Random(2027)

def parse(text):  # same rule as lore/evalrun.parse_estimate
    m = re.search(r"ОЦЕНКА\s*:\s*\**\s*(-?\d+(?:[.,]\d+)?)", text or "", re.I)
    if not m:
        s = (text or "").strip()
        m = re.match(r"\s*(\d+(?:[.,]\d+)?)\s*$", s.splitlines()[0] if s else "")
    if not m:
        return None
    v = float(m.group(1).replace(",", "."))
    return v if v > 0 else None

# ---------------------------------------------------------------- tasks
real, t0, t1, proj = {}, {}, {}, {}
for l in open(RUNS / "eval-20261202-180921.jsonl"):
    r = json.loads(l)
    if r.get("kind") == "task":
        i = r["id"]; real[i] = float(r["real"]); t0[i] = float(r["t0"]); t1[i] = float(r["t1"]); proj[i] = i.split(":")[0]
IDS = sorted(real); PROJ = sorted(set(proj.values()))

# ---------------------------------------------------------------- 1. raw answers CSV
SOURCES = [  # file, model, key holding the condition, where the paper uses it
    ("eval-20261202-180921.jsonl", "deepseek/deepseek-v4.1-flash", "variant", "Tab.1-3 (DeepSeek A/B/N/P)"),
    ("sonnet-20261203.jsonl", "claude-sonnet-5.5 (claude CLI)", "variant", "Tab.1-3 (Sonnet A/B/N/P)"),
    ("crossfamily-20261208.jsonl", None, None, "Tab.2-3, Fig.1 (seven models)"),
    ("langtemp-20261208.jsonl", "deepseek/deepseek-v4.1-flash", "arm", "Tab.4 (prompt changes)"),
    ("diverse-20261203.jsonl", "claude-sonnet-5.5 (claude CLI)", "variant", "5.4 (five example sets, D)"),
    ("leader-20261202-212943.jsonl", "deepseek/deepseek-v4.1-flash", "variant", "5.4 (leader agent)"),
]
COND = {"B": "B", "П": "N", "Л": "P", "D": "D", "LB": "leader_over_B", "LL": "leader_over_P"}
rows = []
for fn, model, ckey, used in SOURCES:
    for n, l in enumerate(open(RUNS / fn), 1):
        r = json.loads(l)
        if r.get("kind") == "task":
            continue
        tid = r["task"]
        est = r["estimate"] if "estimate" in r else parse(r.get("text"))
        rows.append({
            "source_file": fn, "line": n, "used_in": used,
            "model": model or r["model"],
            "condition": COND.get(r.get(ckey), r.get(ckey)) if ckey else "B_single",
            "task_id": tid, "project": tid.split(":")[0], "answer_no": r.get("no", 1),
            "estimate": "" if est is None else est,
            "real_sp": real.get(tid, ""), "t0": t0.get(tid, ""), "t1": t1.get(tid, ""),
            "text": r.get("text", ""),
        })
with open(OUT / "answers_raw.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

# ---------------------------------------------------------------- answers as signed log errors
def load_main(fn):
    a = collections.defaultdict(dict)
    for l in open(RUNS / fn):
        r = json.loads(l)
        if r.get("kind") == "answer" and r.get("estimate") and float(r["estimate"]) > 0:
            a[(r["variant"], r["task"])][int(r["no"])] = float(r["estimate"])
    return a
ANS = {"DeepSeek": load_main("eval-20261202-180921.jsonl"), "Sonnet": load_main("sonnet-20261203.jsonl")}
err = lambda est, i: lg(est / real[i])

def five(model, var):  # {task: [e1..e5]} for tasks with all five answers
    A = ANS[model]
    return {i: [err(A[(var, i)][k], i) for k in range(1, 6)] for i in IDS if len(A[(var, i)]) == 5}

A7 = {"DeepSeek": {i: ANS["DeepSeek"][("B", i)][1] for i in IDS if 1 in ANS["DeepSeek"][("B", i)]},
      "Sonnet": {i: ANS["Sonnet"][("B", i)][1] for i in IDS if 1 in ANS["Sonnet"][("B", i)]}}
nice = {"gpt-6.1-terra": "GPT", "gemini-3.8-flash": "Gemini", "llama-4-maverick": "Llama",
        "mistral-large-2512": "Mistral", "qwen3-coder": "Qwen"}
for l in open(RUNS / "crossfamily-20261208.jsonl"):  # last valid answer per (model, task), as in v3_extra.py
    r = json.loads(l); e = r.get("estimate")
    if e is not None and float(e) > 0:
        A7.setdefault(nice[r["model"].split("/")[1]], {})[r["task"]] = float(e)
IDS7 = [i for i in IDS if all(i in A7[m] for m in A7)]
M7 = list(A7)
E7 = {i: [err(A7[m][i], i) for m in M7] for i in IDS7}

# ---------------------------------------------------------------- alternative T0 baselines
projects = tawos.load_projects(ROOT / "lore-generator/data/tawos")
P0, chk = {}, 0
for i in IDS:
    key, idx = i.split(":"); prior = [p["sp"] for p in projects[key][: int(idx)] if p["sp"]]
    chk += abs(st.median(prior) - t0[i]) > 1e-9
    P0[i] = st.mean(abs(lg(p / real[i])) for p in prior)  # Shepperd-MacDonell random guessing on project history
assert chk == 0, f"T0 rebuild mismatch on {chk} tasks"
ORACLE = {p: st.median(real[i] for i in IDS if proj[i] == p) for p in PROJ}  # median of the 75 sampled labels

# ---------------------------------------------------------------- per-task absolute errors of all estimators
AE = collections.defaultdict(dict)
for i in IDS:
    AE["T0 (paper: median of all earlier)"][i] = abs(lg(t0[i] / real[i]))
    AE["T1 (median of 8 examples)"][i] = abs(lg(t1[i] / real[i]))
    AE["T0-P0 (random guess from history, Shepperd-MacDonell)"][i] = P0[i]
    AE["T0-oracle (per-project median of sampled labels)"][i] = abs(lg(ORACLE[proj[i]] / real[i]))
for mdl in ANS:
    for var, nm in [("B", "B"), ("П", "N"), ("Л", "P")]:
        for i, e in five(mdl, var).items():
            if var == "B":
                AE[f"{mdl} A (one agent)"][i] = abs(e[0])
            AE[f"{mdl} {nm} median"][i] = abs(st.median(e))
            AE[f"{mdl} {nm} mean"][i] = abs(st.mean(e))
for i in IDS7:
    for m, e in zip(M7, E7[i]):
        AE[f"7m: {m}"][i] = abs(e)
    AE["7m: average single model"][i] = st.mean(abs(e) for e in E7[i])
    AE["7m: median of 7"][i] = abs(st.median(E7[i]))
    AE["7m: mean of 7"][i] = abs(st.mean(E7[i]))

# ---------------------------------------------------------------- bootstrap machinery
DRAWS = [[rnd.choice(PROJ) for _ in PROJ] for _ in range(NB)]  # same project draws for every statistic

def psum(vals):  # per-project sum of a {task: value} dict
    s = collections.defaultdict(float)
    for i, v in vals.items():
        s[proj[i]] += v
    return s

def pct(bs):
    bs = sorted(bs); n = len(bs)
    return bs[int(0.025 * n)], bs[min(n - 1, int(0.975 * n))]

def cmp_stats(x, ref):
    """Relative gain 1 - E_x/E_ref on common tasks: point, cluster CI, LOPO range, within-project task CI."""
    ids = [i for i in x if i in ref]
    X, Y = psum({i: x[i] for i in ids}), psum({i: ref[i] for i in ids})
    point = 1 - sum(x[i] for i in ids) / sum(ref[i] for i in ids)
    clus = [1 - sum(X[p] for p in d) / sum(Y[p] for p in d) for d in DRAWS]
    lopo = [1 - sum(X[p] for p in PROJ if p != q) / sum(Y[p] for p in PROJ if p != q) for q in PROJ]
    byp = collections.defaultdict(list)
    for i in ids: byp[proj[i]].append(i)
    r2 = random.Random(1); task = []
    for _ in range(NB_TASK):
        s = [r2.choice(g) for g in byp.values() for _ in g]
        task.append(1 - sum(x[i] for i in s) / sum(ref[i] for i in s))
    return dict(n=len(ids), point=point, clus=pct(clus), lopo=(min(lopo), max(lopo)), task=pct(task),
                p_ge10=sum(c >= 0.10 for c in clus) / NB)

def mean_ae(name):
    return st.mean(AE[name].values())

# Eq. 4-5 terms from per-project sufficient statistics (exact under cluster resampling)
def eq_suff(E):  # E: {task: [e_1..e_m]}
    m = len(next(iter(E.values())))
    S = collections.defaultdict(lambda: {"n": 0, "s1": [0.0] * m, "s2": [0.0] * m,
                                         "sxy": collections.defaultdict(float), "mm": 0.0})
    for i, e in E.items():
        z = S[proj[i]]; z["n"] += 1; z["mm"] += st.mean(e) ** 2
        for k in range(m):
            z["s1"][k] += e[k]; z["s2"][k] += e[k] ** 2
        for a, b in itertools.combinations(range(m), 2):
            z["sxy"][(a, b)] += e[a] * e[b]
    return S, m

def eq_terms(S, m, plist):
    n = sum(S[p]["n"] for p in plist)
    s1 = [sum(S[p]["s1"][k] for p in plist) for k in range(m)]
    s2 = [sum(S[p]["s2"][k] for p in plist) for k in range(m)]
    mu = [x / n for x in s1]; var = [s2[k] / n - mu[k] ** 2 for k in range(m)]
    rho = st.mean((sum(S[p]["sxy"][(a, b)] for p in plist) / n - mu[a] * mu[b]) / math.sqrt(var[a] * var[b])
                  for a, b in itertools.combinations(range(m), 2))
    b = sum(s1) / (m * n); v = st.mean(var); single = b * b + v
    obs = sum(S[p]["mm"] for p in plist) / n
    ginf = (1 - rho) * v / single
    return dict(b=b, var=v, rho=rho, ginf=ginf, gm=ginf * (1 - 1 / m), gobs=1 - obs / single)

def eq_ci(E):
    S, m = eq_suff(E)
    pt = eq_terms(S, m, PROJ)
    bs = [eq_terms(S, m, d) for d in DRAWS]
    lopo = [eq_terms(S, m, [p for p in PROJ if p != q]) for q in PROJ]
    return (m, pt, {k: pct([x[k] for x in bs]) for k in pt},
            {k: (min(x[k] for x in lopo), max(x[k] for x in lopo)) for k in pt},
            {k: sum(x[k] >= 0.10 for x in bs) / NB for k in ("ginf", "gm", "gobs")})

# ---------------------------------------------------------------- report
P = lambda v: f"{v * 100:+.1f}%"
CI = lambda t: f"{t[0] * 100:+.1f}% to {t[1] * 100:+.1f}%"
out = ["# NT-2027: recalculation from stored answers", "",
       "Generated by `nt2027_recalc/recalc.py` (no model calls). Errors e = log2(estimate/label); E = mean |e|.",
       f"Tasks: {len(IDS)} in {len(PROJ)} projects ({', '.join(PROJ)}); seven-model set: {len(IDS7)} tasks.",
       f"Raw answers: `answers_raw.csv`, {len(rows)} rows from {len(SOURCES)} run files.", "",
       "**Bootstrap schemes.** *Cluster*: the six projects are resampled with replacement (all tasks of a drawn project "
       f"enter together), {NB} draws, percentile 95% interval. *Task (paper)*: tasks resampled within each project, {NB_TASK} draws. "
       "*LOPO*: range of the statistic when one project is left out. With six clusters the cluster interval is coarse "
       "(6^6 distinct resamples) and tends to be too narrow, so the LOPO range is shown as a robustness check.", ""]

out += ["## 0. Reproduction of paper values", "", "| quantity | paper | recalculated |", "|---|---|---|"]
for nm, paper in [("T0 (paper: median of all earlier)", 0.734), ("T1 (median of 8 examples)", 0.711),
                  ("DeepSeek A (one agent)", 0.654), ("DeepSeek B median", 0.627), ("DeepSeek N median", 0.630),
                  ("DeepSeek P median", 0.673), ("Sonnet A (one agent)", 0.635), ("Sonnet B median", 0.633),
                  ("Sonnet N median", 0.627), ("Sonnet P median", 0.646), ("7m: median of 7", 0.622),
                  ("7m: average single model", 0.659)]:
    out.append(f"| E, {nm} | {paper:.3f} | {mean_ae(nm):.3f} |")
out.append("")

out += ["## 1. Project-cluster bootstrap of the paper's comparisons", "",
        "Gain = 1 − E(x)/E(reference); positive = x more accurate. Paper intervals used the task scheme.", "",
        "| comparison | n | gain | cluster 95% CI | task 95% CI (paper scheme) | LOPO range | P(gain ≥ 10%), cluster |",
        "|---|---|---|---|---|---|---|"]
COMPS = [("DeepSeek B median vs A", "DeepSeek B median", "DeepSeek A (one agent)"),
         ("Sonnet B median vs A", "Sonnet B median", "Sonnet A (one agent)"),
         ("DeepSeek P vs B (median)", "DeepSeek P median", "DeepSeek B median"),
         ("Sonnet P vs B (median)", "Sonnet P median", "Sonnet B median"),
         ("DeepSeek N vs B (median)", "DeepSeek N median", "DeepSeek B median"),
         ("Sonnet N vs B (median)", "Sonnet N median", "Sonnet B median"),
         ("Median of 7 vs average model", "7m: median of 7", "7m: average single model"),
         ("Median of 7 vs best model (Gemini)", "7m: median of 7", "7m: Gemini")]
R1 = {}
for lab, x, ref in COMPS:
    c = cmp_stats(AE[x], AE[ref]); R1[lab] = c
    out.append(f"| {lab} | {c['n']} | {P(c['point'])} | {CI(c['clus'])} | {CI(c['task'])} | {CI(c['lopo'])} | {c['p_ge10']:.3f} |")
out.append("")

out += ["## 2. Group median vs group mean (mean of log errors = geometric mean of estimates)", "",
        "| group | E median | E mean | gain of median vs reference (cluster CI) | gain of mean vs reference (cluster CI) | mean over median (cluster CI) |",
        "|---|---|---|---|---|---|"]
R2 = {}
for lab, med, mn, ref in [("DeepSeek B vs A", "DeepSeek B median", "DeepSeek B mean", "DeepSeek A (one agent)"),
                          ("Sonnet B vs A", "Sonnet B median", "Sonnet B mean", "Sonnet A (one agent)"),
                          ("DeepSeek N vs A", "DeepSeek N median", "DeepSeek N mean", "DeepSeek A (one agent)"),
                          ("Sonnet N vs A", "Sonnet N median", "Sonnet N mean", "Sonnet A (one agent)"),
                          ("DeepSeek P vs A", "DeepSeek P median", "DeepSeek P mean", "DeepSeek A (one agent)"),
                          ("Sonnet P vs A", "Sonnet P median", "Sonnet P mean", "Sonnet A (one agent)"),
                          ("Seven models vs average model", "7m: median of 7", "7m: mean of 7", "7m: average single model"),
                          ("Seven models vs best model", "7m: median of 7", "7m: mean of 7", "7m: Gemini")]:
    cm, cn, dd = cmp_stats(AE[med], AE[ref]), cmp_stats(AE[mn], AE[ref]), cmp_stats(AE[mn], AE[med])
    R2[lab] = (cm, cn, dd)
    out.append(f"| {lab} | {mean_ae(med):.3f} | {mean_ae(mn):.3f} | {P(cm['point'])} ({CI(cm['clus'])}) | "
               f"{P(cn['point'])} ({CI(cn['clus'])}) | {P(dd['point'])} ({CI(dd['clus'])}) |")
out += ["", "Last column: gain of the mean over the median of the same answers (positive = mean better).", ""]

BASES = ["T0 (paper: median of all earlier)", "T0-P0 (random guess from history, Shepperd-MacDonell)",
         "T0-oracle (per-project median of sampled labels)", "T1 (median of 8 examples)"]
out += ["## 3. Standardized accuracy against alternative T0 baselines", "",
        "SA = 1 − E/E_T0. *T0-P0* is the original SA reference of Shepperd and MacDonell [24]: expected error of a label drawn "
        "at random from the project's earlier tasks (exact mean over all earlier labels). *T0-oracle* is the median of the 75 "
        "sampled labels of the project (uses the test labels; the best any constant per-project guess can do). "
        "Cells: SA (cluster 95% CI).", "",
        "| estimator | E | " + " | ".join(f"SA vs {b.split(' (')[0]} (E={mean_ae(b):.3f})" for b in BASES) + " |",
        "|---|---|" + "---|" * len(BASES)]
for nm in ["DeepSeek A (one agent)", "DeepSeek B median", "DeepSeek B mean", "DeepSeek N median", "DeepSeek P median",
           "Sonnet A (one agent)", "Sonnet B median", "Sonnet B mean", "Sonnet N median", "Sonnet P median",
           "7m: Gemini", "7m: average single model", "7m: median of 7", "7m: mean of 7", "T1 (median of 8 examples)"]:
    cells = []
    for b in BASES:
        if b == nm:
            cells.append("—"); continue
        c = cmp_stats(AE[nm], AE[b])
        cells.append(f"{c['point'] * 100:.1f}% ({c['clus'][0] * 100:.1f} to {c['clus'][1] * 100:.1f})")
    out.append(f"| {nm} | {mean_ae(nm):.3f} | " + " | ".join(cells) + " |")
out.append("")

out += ["## 4. Confidence intervals for the main claim (gain ceiling, H2)", "",
        "Eq. 4–5 terms for the group mean: point [cluster 95% CI] (LOPO range). G_m = G_inf(1 − 1/m); G_obs = observed MSE gain "
        "of the group mean over b²+σ². P(≥10%) = share of cluster draws at or above the 10% smallest effect of interest.", "",
        "| group | m | b | σ² | ρ | G_inf | G_m | G_obs | P(G_inf ≥ 10%) | P(G_m ≥ 10%) |", "|---|---|---|---|---|---|---|---|---|---|"]
R4 = {}
for lab, E in [("DeepSeek B", five("DeepSeek", "B")), ("Sonnet B", five("Sonnet", "B")), ("Seven models", E7)]:
    m, pt, ci, lo, pg = eq_ci(E); R4[lab] = (m, pt, ci, lo, pg)
    f = lambda k, pc=False: (f"{pt[k] * 100:.1f}% [{ci[k][0] * 100:.1f}, {ci[k][1] * 100:.1f}] (LOPO {lo[k][0] * 100:.1f}–{lo[k][1] * 100:.1f})"
                             if pc else f"{pt[k]:.3f} [{ci[k][0]:.3f}, {ci[k][1]:.3f}]")
    out.append(f"| {lab} | {m} | {f('b')} | {f('var')} | {f('rho')} | {f('ginf', 1)} | {f('gm', 1)} | {f('gobs', 1)} | {pg['ginf']:.3f} | {pg['gm']:.3f} |")
out.append("")

out += ["## 5. Verdict per claim (computed)", ""]
yn = lambda hi: "yes" if hi < 0.10 else "NO"
for lab in ["DeepSeek B median vs A", "Sonnet B median vs A", "Median of 7 vs average model", "Median of 7 vs best model (Gemini)"]:
    c = R1[lab]
    out.append(f"- {lab}: gain {P(c['point'])}, cluster CI {CI(c['clus'])}, task CI {CI(c['task'])}; "
               f"10% excluded by cluster CI: {yn(c['clus'][1])}; by task CI: {yn(c['task'][1])}; by LOPO: {yn(c['lopo'][1])}.")
for lab in ["DeepSeek B vs A", "Sonnet B vs A", "Seven models vs average model"]:
    cn = R2[lab][1]
    out.append(f"- {lab}, mean aggregation: gain {P(cn['point'])}, cluster CI {CI(cn['clus'])}; 10% excluded: {yn(cn['clus'][1])}.")
for lab, (m, pt, ci, lo, pg) in R4.items():
    out.append(f"- {lab}: G_inf {pt['ginf'] * 100:.1f}% [{ci['ginf'][0] * 100:.1f}, {ci['ginf'][1] * 100:.1f}], "
               f"G_{m} {pt['gm'] * 100:.1f}% [{ci['gm'][0] * 100:.1f}, {ci['gm'][1] * 100:.1f}].")
out.append("")

(OUT / "recalc_results.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
