# H1-H4 on existing logs. Rules: prereg-fable-h1h4-2026-12-05.md. Usage: python3 analysis/fable_h1h4.py
import json, math, random, re, statistics as st, sys
sys.path.insert(0, "lore-generator"); sys.path.insert(0, "analysis")
from lore import tawos
from confirm_run import tfidf_top
lg = math.log2
N = tawos.N_EXAMPLES

# --- data
T, B, D, DS = {}, {}, {}, {}
for l in open("lore-generator/runs/sonnet-20261203.jsonl"):
    r = json.loads(l)
    if r["kind"] == "task": T[r["id"]] = r
    elif r.get("text") and r["variant"] == "B": B.setdefault(r["task"], {})[r["no"]] = r
for l in open("lore-generator/runs/diverse-20261203.jsonl"):
    r = json.loads(l)
    if r.get("text"): D.setdefault(r["task"], {})[r["no"]] = r.get("estimate")
for l in open("lore-generator/runs/eval-20261202-180921.jsonl"):
    r = json.loads(l)
    if r.get("kind") == "answer" and r.get("text") and r.get("variant") == "B": DS.setdefault(r["task"], {})[r["no"]] = r
ids = list(T)
for t in ids: D[t][1] = B[t][1].get("estimate")

# example sets, same code as diverse_run.py
projects = tawos.load_projects("lore-generator/data/tawos")
def priors(n_projects=6, per_project=75, seed=1):
    rng = random.Random(seed); out = {}
    for key in sorted(projects, key=lambda k: (-len(tawos.eligible(projects[k])), k))[:n_projects]:
        idx = tawos.eligible(projects[key])
        for i in sorted(rng.sample(idx, per_project)):
            out[f"{key}:{i}"] = (projects[key][i], [p for p in projects[key][:i] if p["sp"]])
    return out
def range_cover(prior, k):
    vals = sorted({p["sp"] for p in prior})
    picks = [vals[round(j * (len(vals) - 1) / (k - 1))] for j in range(k)] if len(vals) > 1 else vals * k
    chosen, used = [], set()
    for v in picks:
        for i in range(len(prior) - 1, -1, -1):
            if prior[i]["sp"] == v and i not in used: used.add(i); chosen.append(i); break
    for i in range(len(prior) - 1, -1, -1):
        if len(chosen) >= k: break
        if i not in used: used.add(i); chosen.append(i)
    return [prior[i] for i in sorted(chosen)]
def random_older(tid, prior, k, salt):
    pool = prior[:-k] if len(prior) >= 2 * k else prior
    rnd = random.Random(f"{tid}:{salt}")
    return [pool[i] for i in sorted(rnd.sample(range(len(pool)), min(k, len(pool))))]
P = priors()
assert list(P) == ids
SETS = {}
for t in ids:
    issue, pr = P[t]
    SETS[t] = {1: pr[-N:], 2: range_cover(pr, N), 3: tfidf_top(issue, pr, N), 4: random_older(t, pr, N, 4), 5: random_older(t, pr, N, 5)}
med = lambda ex: st.median(p["sp"] for p in ex)

err = lambda est, t: abs(lg(est / T[t]["real"])) if est and est > 0 else 2.0
def boot_stat(f, rounds=10000, seed=1):  # f(list of task ids) -> number; resample tasks
    rnd = random.Random(seed); n = len(ids)
    v = sorted(f([rnd.choice(ids) for _ in range(n)]) for _ in range(rounds))
    return f(ids), v[int(.025 * rounds)], v[int(.975 * rounds) - 1]
def boot_diff(a, b):
    return boot_stat(lambda s: sum(a[t] - b[t] for t in s) / len(s))

# --- H1
pairs = {}
for t in ids:
    pts = [(lg(med(SETS[t][n])), lg(D[t][n])) for n in range(1, 6) if D[t].get(n)]
    if len(pts) >= 2:
        mx = st.mean(x for x, _ in pts); my = st.mean(y for _, y in pts)
        pairs[t] = [(x - mx, y - my) for x, y in pts]
def beta(s):
    num = sum(x * y for t in s if t in pairs for x, y in pairs[t]); den = sum(x * x for t in s if t in pairs for x, _ in pairs[t])
    return num / den if den else 0
b, lo, hi = boot_stat(beta)
h1 = "PASS" if b >= .40 and lo > .25 else "FAIL" if b < .20 or lo <= 0 else "BETWEEN (partial anchoring)"
print(f"## H1 anchoring elasticity\nbeta {b:.3f} [{lo:.3f}, {hi:.3f}] -> {h1}")
sgn = lambda n, t: lg(D[t][n] / T[t]["real"]) if D[t].get(n) else None
d21 = [sgn(2, t) - sgn(1, t) for t in ids if sgn(2, t) is not None and sgn(1, t) is not None]
print(f"secondary: mean signed error d2 - d1 = {st.mean(d21):+.3f}")
print("beta per project: " + ", ".join(f"{p} {beta([t for t in ids if t.startswith(p + ':')]):.2f}" for p in sorted({t.split(':')[0] for t in ids})))

# --- H2
RNG = re.compile(r"ДИАПАЗОН\s*:\s*\**\s*(\d+(?:[.,]\d+)?)\s*[-–—]\s*(\d+(?:[.,]\d+)?)", re.I)
def h2(ans, name):
    W, E, EST, IN = {}, {}, {}, {}
    for t in ids:
        r = ans.get(t, {}).get(1); E[t] = err(r.get("estimate") if r else None, t)
        m = RNG.search((r or {}).get("text") or "")
        if m:
            a, z = (float(g.replace(",", ".")) for g in m.groups())
            if a > 0 and z >= a:
                W[t] = lg(z / a); EST[t] = r.get("estimate"); IN[t] = a <= T[t]["real"] <= z
    projm = {p: st.median(W[t] for t in W if t.startswith(p + ":")) for p in {t.split(":")[0] for t in W}}
    wide = {t: W[t] > projm[t.split(":")[0]] for t in W}
    def diff(s):
        w = [E[t] for t in s if t in wide and wide[t]]; n = [E[t] for t in s if t in wide and not wide[t]]
        return (sum(w) / len(w) - sum(n) / len(n)) if w and n else 0
    d, lo, hi = boot_stat(diff)
    strata, tot = [], 0
    for v in sorted({EST[t] for t in W}):
        s = [t for t in W if EST[t] == v]
        w = [E[t] for t in s if wide[t]]; n = [E[t] for t in s if not wide[t]]
        if len(s) >= 20 and w and n: strata.append((len(s), st.mean(w) - st.mean(n))); tot += len(s)
    within = sum(c * x for c, x in strata) / tot if tot else float("nan")
    ok = d >= .08 and lo > 0 and within >= .04
    none = d < .03 and hi < .08
    print(f"{name}: parsed ranges {len(W)}/{len(ids)}; error wide {st.mean(E[t] for t in W if wide[t]):.3f}, narrow {st.mean(E[t] for t in W if not wide[t]):.3f}; "
          f"diff {d:+.3f} [{lo:+.3f}, {hi:+.3f}]; within-value {within:+.3f} ({len(strata)} values) -> {'PASS' if ok else 'NO INFO' if none else 'FAIL'}")
    narrow70 = sorted(W, key=lambda t: W[t])[:int(.7 * len(W))]
    print(f"   team estimate inside range {100 * sum(IN.values()) / len(IN):.0f}%; error on 70% narrowest {st.mean(E[t] for t in narrow70):.3f} vs all {st.mean(E.values()):.3f}")
    return ok
print("\n## H2 stated range width predicts error")
ok_s = h2(B, "Sonnet"); ok_d = h2(DS, "DeepSeek")
print(f"H2 claim (both models): {'PASS' if ok_s and ok_d else 'FAIL'}")

# --- H3
def fit(rows):  # least squares, rows = (features..., y)
    k = len(rows[0]) - 1; X = [list(r[:k]) for r in rows]; y = [r[k] for r in rows]
    A = [[sum(x[i] * x[j] for x in X) for j in range(k)] for i in range(k)]; v = [sum(x[i] * yy for x, yy in zip(X, y)) for i in range(k)]
    for i in range(k):
        for j in range(i + 1, k):
            f = A[j][i] / A[i][i]; A[j] = [a - f * c for a, c in zip(A[j], A[i])]; v[j] -= f * v[i]
    w = [0] * k
    for i in reversed(range(k)): w[i] = (v[i] - sum(A[i][j] * w[j] for j in range(i + 1, k))) / A[i][i]
    return w
snap = lambda v, s: min((lg(x) for x in s), key=lambda x: abs(x - v))
def gmed(ans, t):
    e = [v for v in ans[t].values() if v and v > 0]; return lg(st.median(e)) if e else lg(T[t]["t1"])
def h3(get, name):
    y = {t: lg(T[t]["real"]) for t in ids}; t1 = {t: lg(T[t]["t1"]) for t in ids}; x = {t: get(t) for t in ids}
    E = {"M0": {t: abs(snap(x[t], T[t]["scale"]) - y[t]) for t in ids}, "M1": {}, "M2": {}, "M3": {}}
    slopes = {"M2": [], "M3": []}
    for p in sorted({t.split(":")[0] for t in ids}):
        tr = [t for t in ids if not t.startswith(p + ":")]; te = [t for t in ids if t.startswith(p + ":")]
        a1 = st.mean(y[t] - x[t] for t in tr)
        w2 = fit([(1, x[t], y[t]) for t in tr]); w3 = fit([(1, x[t], t1[t], y[t]) for t in tr])
        slopes["M2"].append(w2[1]); slopes["M3"].append(w3[1])
        for t in te:
            E["M1"][t] = abs(snap(a1 + x[t], T[t]["scale"]) - y[t])
            E["M2"][t] = abs(snap(w2[0] + w2[1] * x[t], T[t]["scale"]) - y[t])
            E["M3"][t] = abs(snap(w3[0] + w3[1] * x[t] + w3[2] * t1[t], T[t]["scale"]) - y[t])
    d, lo, hi = boot_diff(E["M1"], E["M3"])
    v = "PASS (debiasing)" if d <= .015 and hi < .03 else "FAIL (T1 carries information)" if d >= .03 and lo > 0 else "INCONCLUSIVE"
    print(f"{name}: " + ", ".join(f"{k} {st.mean(e.values()):.3f}" for k, e in E.items()) +
          f"; M1 - M3 = {d:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {v}; slope M2 {st.mean(slopes['M2']):.2f}, M3 {st.mean(slopes['M3']):.2f}")
    return E
print("\n## H3 stacking = bias correction?")
EH3 = h3(lambda t: gmed(D, t), "D median (primary)")
h3(lambda t: lg(st.median([r["estimate"] for r in B[t].values() if r.get("estimate")])) if any(r.get("estimate") for r in B[t].values()) else lg(T[t]["t1"]), "B median (secondary)")

# --- H4
Et1 = {t: err(T[t]["t1"], t) for t in ids}; Esim = {t: err(med(SETS[t][3]), t) for t in ids}; Ed3 = {t: err(D[t].get(3), t) for t in ids}
a, alo, ahi = boot_diff(Et1, Esim); b_, blo, bhi = boot_diff(Esim, Ed3)
pa = a >= .02 and alo > 0; pb = b_ >= .03 and blo > 0
print(f"\n## H4 similar-examples gain\nT1 {st.mean(Et1.values()):.3f}, T_sim {st.mean(Esim.values()):.3f}, d3 {st.mean(Ed3.values()):.3f}")
print(f"(a) T1 - T_sim = {a:+.3f} [{alo:+.3f}, {ahi:+.3f}] -> {'PASS' if pa else 'FAIL'}")
print(f"(b) T_sim - d3 = {b_:+.3f} [{blo:+.3f}, {bhi:+.3f}] -> {'PASS' if pb else 'FAIL'}")
print("reading: " + {(True, False): "labels: no-LLM analogy estimator is enough", (False, True): "reading: the model uses the analogies",
                     (True, True): "both labels and reading", (False, False): "d3 gain likely noise"}[(pa, pb)])
