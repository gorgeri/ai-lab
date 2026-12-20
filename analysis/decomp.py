# Error decomposition and correlation floor from existing logs (no model calls).
# Answers review findings F2, M3, M8, m1 (analysis/fable-review-nt2027.md). Usage: python3 analysis/decomp.py
import json, math, random, statistics as st, collections
from pathlib import Path
R = Path("lore-generator/runs"); lg = math.log2
FIG = Path("analysis/fig"); FIG.mkdir(exist_ok=True)

def load(path):
    real, t0, t1, proj, ans, cost = {}, {}, {}, {}, collections.defaultdict(dict), 0.0
    for l in open(path):
        r = json.loads(l)
        if r.get("kind") == "task":
            i = r["id"]; real[i] = float(r["real"]); t0[i] = float(r["t0"]); t1[i] = float(r["t1"]); proj[i] = i.split(":")[0]
        elif r.get("kind") == "answer":
            e = r.get("estimate"); cost += float(r.get("cost_equiv") or 0)
            if e is not None and float(e) > 0: ans[(r["variant"], r["task"])][int(r["no"])] = float(e)
    return real, t0, t1, proj, ans, cost

def pearson(x, y):
    mx, my = st.mean(x), st.mean(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))

def resid(x, z):  # residual of x after least-squares on z
    mx, mz = st.mean(x), st.mean(z); b = sum((a - mx) * (c - mz) for a, c in zip(x, z)) / sum((c - mz) ** 2 for c in z)
    return [a - mx - b * (c - mz) for a, c in zip(x, z)]

def boot(d, strata=None, n=10000, seed=1):
    rnd = random.Random(seed)
    if strata is None:
        bs = sorted(st.mean(rnd.choice(d) for _ in d) for _ in range(n))
    else:  # project-stratified: resample tasks within each project
        groups = collections.defaultdict(list)
        for v, s in zip(d, strata): groups[s].append(v)
        bs = sorted(sum(sum(rnd.choice(g) for _ in g) for g in groups.values()) / len(d) for _ in range(n))
    return st.mean(d), bs[n // 40], bs[n - n // 40 - 1]

def decomp(name, path):
    real, t0, t1, proj, ans, cost = load(path)
    ids = sorted(real); out = [f"## {name} ({path.name}), {len(ids)} tasks"]
    L = {i: lg(real[i]) for i in ids}
    out.append("| condition | indiv. MSE | diversity | mean-of-5 MSE | diversity share | median-of-5 abs err | mean rho | partial rho (label removed) |")
    out.append("|---|---|---|---|---|---|---|---|")
    for v, label in [("B", "B repeats"), ("П", "N neutral text"), ("Л", "P personas")]:
        tk = [i for i in ids if len(ans[(v, i)]) == 5]
        E = {i: [lg(ans[(v, i)][k] / real[i]) for k in range(1, 6)] for i in tk}
        ind = st.mean(e * e for i in tk for e in E[i])
        grp = st.mean(st.mean(E[i]) ** 2 for i in tk)
        div = st.mean(st.pvariance(E[i]) for i in tk)
        med = st.mean(abs(lg(st.median(ans[(v, i)].values()) / real[i])) for i in tk)
        rs, ps = [], []
        z = [L[i] for i in tk]
        for a in range(5):
            for b in range(a + 1, 5):
                x = [E[i][a] for i in tk]; y = [E[i][b] for i in tk]
                rs.append(pearson(x, y)); ps.append(pearson(resid(x, z), resid(y, z)))
        out.append(f"| {label} | {ind:.3f} | {div:.3f} | {grp:.3f} | {div / ind:.1%} | {med:.3f} | {st.mean(rs):.3f} | {st.mean(ps):.3f} |")
    # floor: model-free estimators and agent vs T1
    e0 = [lg(t0[i] / real[i]) for i in ids]; e1 = [lg(t1[i] / real[i]) for i in ids]
    a1 = [lg(ans[("B", i)][1] / real[i]) for i in ids]; a2 = [lg(ans[("B", i)][2] / real[i]) for i in ids]
    z = [L[i] for i in ids]
    out.append("")
    out.append(f"Floor: rho(T0, T1) = {pearson(e0, e1):.3f}; rho(answer1, T1) = {pearson(a1, e1):.3f}; "
               f"rho(answer1, answer2) = {pearson(a1, a2):.3f}; partial given label: T0-T1 {pearson(resid(e0, z), resid(e1, z)):.3f}, "
               f"answer1-answer2 {pearson(resid(a1, z), resid(a2, z)):.3f}")
    # independent raters with label noise: rho = sL^2 / var(e)
    sL = 0.30 * math.sqrt(math.pi) / 2  # sd of one label from mean |log2 diff| 0.30 between near-identical tasks
    out.append(f"Independent raters scored against one noisy label (label sd {sL:.3f} from 0.30 twin disagreement): "
               f"expected rho = sL^2/var(e) = {sL ** 2 / st.pvariance(a1):.3f} at the observed error variance {st.pvariance(a1):.3f}; "
               f"0.5 if rater noise equals label noise")
    # B vs A with fresh comparison: median of answers 2-5 vs answer 1 (A is answer 1), plus project-stratified CI
    d1 = [abs(lg(ans[("B", i)][1] / real[i])) - abs(lg(st.median(ans[("B", i)].values()) / real[i])) for i in ids]
    d2 = [abs(lg(ans[("B", i)][1] / real[i])) - abs(lg(st.median([ans[("B", i)][k] for k in range(2, 6)]) / real[i])) for i in ids]
    s = [proj[i] for i in ids]; base = st.mean(abs(lg(ans[("B", i)][1] / real[i])) for i in ids)
    for nm, d in [("median of 5 vs answer 1", d1), ("median of answers 2-5 vs answer 1", d2)]:
        m, lo, hi = boot(d); m2, lo2, hi2 = boot(d, s)
        out.append(f"{nm}: gain {m:+.3f} ({m / base:+.1%}); task bootstrap [{lo:+.3f}, {hi:+.3f}]; project-stratified [{lo2:+.3f}, {hi2:+.3f}]")
    # per project
    out.append(""); out.append("| project | tasks | median-of-5 B abs err | T1 abs err | rho B repeats | partial rho |"); out.append("|---|---|---|---|---|---|")
    for p in sorted(set(s)):
        pi = [i for i in ids if proj[i] == p]; zp = [L[i] for i in pi]
        rs, ps = [], []
        for a in range(1, 6):
            for b in range(a + 1, 6):
                x = [lg(ans[("B", i)][a] / real[i]) for i in pi]; y = [lg(ans[("B", i)][b] / real[i]) for i in pi]
                try: rs.append(pearson(x, y))
                except ZeroDivisionError: pass
                try: ps.append(pearson(resid(x, zp), resid(y, zp)))
                except ZeroDivisionError: pass
        out.append(f"| {p} | {len(pi)} | {st.mean(abs(lg(st.median(ans[('B', i)].values()) / real[i])) for i in pi):.3f} | "
                   f"{st.mean(abs(lg(t1[i] / real[i])) for i in pi):.3f} | {st.mean(rs) if rs else float('nan'):.3f} | {st.mean(ps) if ps else float('nan'):.3f} |")
    if cost: out.append(f"\nAPI-equivalent cost of all answers in this log: {cost:.2f} USD")
    return out

def crossfamily():
    real, *_ , ans, _c = load(R / "eval-20261202-180921.jsonl")
    _, _, _, _, ans_s, _ = load(R / "sonnet-20261203.jsonl")
    A = {"DeepSeek v4.1 Flash": {i: ans[("B", i)][1] for i in real if 1 in ans[("B", i)]},
         "Claude Sonnet 5.5": {i: ans_s[("B", i)][1] for i in real if 1 in ans_s[("B", i)]}}
    nice = {"gpt-6.1-terra": "GPT-6.1 Terra", "gemini-3.8-flash": "Gemini 3.8 Flash", "llama-4-maverick": "Llama 4 Maverick",
            "mistral-large-2512": "Mistral Large", "qwen3-coder": "Qwen3 Coder"}
    for l in open(R / "crossfamily-20261208.jsonl"):
        r = json.loads(l); e = r.get("estimate")
        if e is not None and float(e) > 0: A.setdefault(nice[r["model"].split("/")[1]], {})[r["task"]] = float(e)
    ids = [i for i in real if all(i in A[m] for m in A)]; names = list(A); z = [lg(real[i]) for i in ids]
    E = {m: [lg(A[m][i] / real[i]) for i in ids] for m in names}
    out = [f"## Seven model families, one answer each, {len(ids)} tasks answered by all"]
    M = [[pearson(E[a], E[b]) for b in names] for a in names]
    P = [[pearson(resid(E[a], z), resid(E[b], z)) for b in names] for a in names]
    off = lambda X: [X[a][b] for a in range(len(names)) for b in range(a + 1, len(names))]
    ind = st.mean(e * e for m in names for e in E[m]); grp = st.mean(st.mean(E[m][k] for m in names) ** 2 for k in range(len(ids)))
    div = st.mean(st.pvariance([E[m][k] for m in names]) for k in range(len(ids)))
    out.append(f"mean rho {st.mean(off(M)):.3f} (range {min(off(M)):.3f}-{max(off(M)):.3f}); mean partial rho given label {st.mean(off(P)):.3f} "
               f"(range {min(off(P)):.3f}-{max(off(P)):.3f})")
    out.append(f"decomposition: individual MSE {ind:.3f}, diversity {div:.3f} ({div / ind:.1%}), mean-of-7 MSE {grp:.3f}")
    out.append("| | " + " | ".join(names) + " |"); out.append("|---" * (len(names) + 1) + "|")
    for a, row in zip(names, M): out.append(f"| {a} | " + " | ".join(f"{v:.2f}" for v in row) + " |")
    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(6.2, 5.2)); im = ax.imshow(M, vmin=0.5, vmax=1, cmap="Greys")
        ax.set_xticks(range(len(names)), names, rotation=45, ha="right", fontsize=8); ax.set_yticks(range(len(names)), names, fontsize=8)
        for a in range(len(names)):
            for b in range(len(names)): ax.text(b, a, f"{M[a][b]:.2f}", ha="center", va="center", fontsize=7, color="white" if M[a][b] > .8 else "black")
        fig.colorbar(im, ax=ax, fraction=.046); fig.tight_layout(); fig.savefig(FIG / "crossfamily-heatmap.png", dpi=300)
        out.append("figure: analysis/fig/crossfamily-heatmap.png")
    except ImportError: out.append("matplotlib missing: no figure")
    return out

if __name__ == "__main__":
    lines = ["# Error decomposition and correlation floor (2026-12-08, exploratory re-analysis of existing logs, 0 USD)", "",
             "MSE in log2 units. Mean-of-5 MSE = individual MSE - diversity (Krogh-Vedelsby identity for the mean). "
             "Partial rho removes the shared term -log2(label) by regressing each error on log2(label).", ""]
    lines += decomp("DeepSeek v4.1 Flash", R / "eval-20261202-180921.jsonl") + [""]
    lines += decomp("Claude Sonnet 5.5", R / "sonnet-20261203.jsonl") + [""]
    lines += crossfamily()
    Path("analysis/decomp-result.md").write_text("\n".join(lines) + "\n"); print("\n".join(lines))
