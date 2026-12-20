# Round 2 zero-call analyses R1, R3, R5. Rules: prereg-round2-2026-12-05.md. Usage: python3 analysis/r135.py
import json, math, random, re, statistics as st, sys
from collections import Counter
sys.path.insert(0, "lore-generator"); sys.path.insert(0, "analysis")
from lore import tawos
from confirm_run import fresh_tasks
lg = math.log2
STUDY = {"DM", "DNN", "EVG", "MULE", "TIMOB", "TISTUD"}
projects = tawos.load_projects("lore-generator/data/tawos")
words = lambda t: re.findall(r"[a-z]{3,}", (t or "").lower())

def boot(f, items, rounds=10000, seed=1):
    rnd = random.Random(seed); n = len(items)
    v = sorted(f([rnd.choice(items) for _ in range(n)]) for _ in range(rounds))
    return f(items), v[int(.025 * rounds)], v[int(.975 * rounds) - 1]

# ---------------- R1
def unit_vecs(docs):
    df = Counter(w for d in docs for w in set(d)); n = len(docs); out = []
    for d in docs:
        v = {w: c * math.log((n + 1) / (df[w] + 1)) for w, c in Counter(d).items()}
        z = math.sqrt(sum(x * x for x in v.values())) or 1
        out.append({w: x / z for w, x in v.items()})
    return out
def dot(a, b):
    if len(a) > len(b): a, b = b, a  # iterate the smaller vector, look up in the larger
    return sum(x * b.get(w, 0) for w, x in a.items())

def pairs_for(key, window=500):
    its = [p for p in projects[key] if p["sp"] and p["description"]]
    vs = unit_vecs([words(p["title"] + " " + p["description"]) for p in its])
    cand = []
    for i in range(1, len(its)):
        best, bj = -1, None
        for j in range(max(0, i - window), i):
            c = dot(vs[i], vs[j])
            if c > best: best, bj = c, j
        cand.append((best, i, bj))
    used, out = set(), []
    for c, i, j in sorted(cand, reverse=True):  # greedy: each task in at most one pair, nearest first
        if i not in used and j not in used:
            used.update((i, j)); out.append((c, abs(lg(its[i]["sp"] / its[j]["sp"]))))
    rnd = random.Random(key); rand = [abs(lg(a["sp"] / b["sp"])) for a, b in (rnd.sample(its, 2) for _ in range(300))]
    return out, rand

def r1(keys, name):
    P, R = [], []
    for k in keys:
        p, r = pairs_for(k); P += p; R += r
    res = {}
    for thr, lab in ((.999, "identical"), (.90, ">=0.90"), (.80, ">=0.80")):
        d = [x for c, x in P if c >= thr]
        res[lab] = (len(d), boot(lambda s: sum(s) / len(s), d) if d else (float("nan"),) * 3)
    n90, (m, lo, hi) = res[">=0.90"]
    used = ">=0.90"
    if n90 < 150: used = ">=0.80"; n90, (m, lo, hi) = res[used]
    verdict = "PASS" if m >= .30 and lo > .20 else "FAIL" if hi < .20 else "INCONCLUSIVE"
    print(f"{name}: " + "; ".join(f"{lab}: n {n}, d {v[0]:.3f} [{v[1]:.3f}, {v[2]:.3f}]" for lab, (n, v) in res.items())
          + f"; random pairs d {st.mean(R):.3f} -> rule on {used}: {verdict}")
    return verdict
print("## R1 label-noise floor from near-duplicates")
v1 = r1(sorted(STUDY), "study projects (register)")
v2 = r1(sorted(set(projects) - STUDY), "other 17 projects (holdout)")
print(f"R1 claim: {'PASS' if v1 == v2 == 'PASS' else 'not claimed'}")

# ---------------- shared: old and fresh errors
T, B, D = {}, {}, {}
for l in open("lore-generator/runs/sonnet-20261203.jsonl"):
    r = json.loads(l)
    if r["kind"] == "task": T[r["id"]] = r
    elif r.get("text") and r["variant"] == "B": B.setdefault(r["task"], {})[r["no"]] = r.get("estimate")
for l in open("lore-generator/runs/diverse-20261203.jsonl"):
    r = json.loads(l)
    if r.get("text"): D.setdefault(r["task"], {})[r["no"]] = r.get("estimate")
F = {t["id"]: t for t in fresh_tasks(projects)}; C = {}
for l in open("lore-generator/runs/confirm-20261205.jsonl"):
    r = json.loads(l)
    if r.get("kind") == "answer" and r.get("text"): C.setdefault(r["task"], {})[r["no"]] = r.get("estimate")
def err(e, real): return abs(lg(e / real)) if e and e > 0 else 2.0

def sim_score(issue, prior, k=8):  # mean cosine of the k retrieved neighbours, same weighting as tfidf_top
    docs = [words(p["title"] + " " + (p["description"] or "")) for p in prior]
    df = Counter(w for d in docs for w in set(d)); n = len(docs)
    vec = lambda ws: {w: c * math.log((n + 1) / (df.get(w, 0) + 1)) for w, c in Counter(ws).items()}
    def cos(a, b):
        num = sum(v * b.get(w, 0) for w, v in a.items())
        den = math.sqrt(sum(v * v for v in a.values()) * sum(v * v for v in b.values())) or 1
        return num / den
    q = vec(words(issue["title"] + " " + (issue["description"] or "")))
    return st.mean(sorted((cos(q, vec(d)) for d in docs), reverse=True)[:k])
def issue_prior(tid):
    key, i = tid.split(":"); return projects[key][int(i)], [p for p in projects[key][:int(i)] if p["sp"]]
def thirds(ids, val):  # within-project tercile label 0/1/2
    lab = {}
    for p in {t.split(":")[0] for t in ids}:
        s = sorted((t for t in ids if t.startswith(p + ":")), key=lambda t: val[t]); n = len(s)
        for r, t in enumerate(s): lab[t] = min(2, 3 * r // n)
    return lab

# ---------------- R3
print("\n## R3 gated retrieval")
old = list(T); fresh = list(F)
s_old = {t: sim_score(*issue_prior(t)) for t in old}
s_new = {t: sim_score(*issue_prior(t)) for t in fresh}
e1o = {t: err(B[t].get(1), T[t]["real"]) for t in old}; e3o = {t: err(D[t].get(3), T[t]["real"]) for t in old}
tau = max(sorted(set(s_old.values())), key=lambda c: (st.mean(e1o[t] - (e3o[t] if s_old[t] >= c else e1o[t]) for t in old), -c))
print(f"tau (fit on old 450, frozen) = {tau:.4f}; share of fresh tasks using similar examples: {sum(s_new[t] >= tau for t in fresh) / len(fresh):.0%}")
e1 = {t: err(C[t].get(1), F[t]["real"]) for t in fresh}; e3 = {t: err(C[t].get(3), F[t]["real"]) for t in fresh}
g = {t: e1[t] - e3[t] for t in fresh}; th = thirds(fresh, s_new)
def topbot(s):
    top = [g[t] for t in s if th[t] == 2]; bot = [g[t] for t in s if th[t] == 0]
    return (sum(top) / len(top) - sum(bot) / len(bot)) if top and bot else 0
m, lo, hi = boot(topbot, fresh)
print(f"moderator (fresh): gain top third {st.mean(g[t] for t in fresh if th[t] == 2):+.3f}, bottom {st.mean(g[t] for t in fresh if th[t] == 0):+.3f}; "
      f"diff {m:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {'PASS' if m >= .06 and lo > 0 else 'FAIL'}")
eg = {t: e3[t] if s_new[t] >= tau else e1[t] for t in fresh}
m, lo, hi = boot(lambda s: sum(e1[t] - eg[t] for t in s) / len(s), fresh)
print(f"method (fresh): gated {st.mean(eg.values()):.3f} vs c1 {st.mean(e1.values()):.3f}; c1 - gated = {m:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {'GO' if m >= .02 and lo > 0 else 'NO-GO'}")
print("per project (fresh): " + "; ".join(f"{p} s {st.mean(s_new[t] for t in fresh if t.startswith(p + ':')):.3f} gain {st.mean(g[t] for t in fresh if t.startswith(p + ':')):+.3f}"
                                      for p in sorted(STUDY)))

# ---------------- R5
print("\n## R5 model edge vs description length")
def r5(ids, real, t1, est, desc, name):
    L = {t: min(len(desc[t].split()), 300) for t in ids}; th5 = thirds(ids, L)
    edge = {t: err(t1[t], real[t]) - err(est[t], real[t]) for t in ids}
    def f(s):
        lo_ = [edge[t] for t in s if th5[t] == 0]; hi_ = [edge[t] for t in s if th5[t] == 2]
        return (sum(hi_) / len(hi_) - sum(lo_) / len(lo_)) if lo_ and hi_ else 0
    m, lo, hi = boot(f, ids)
    v = "PASS" if m >= .08 and lo > 0 else "LENGTH DOES NOT MATTER" if hi < .08 and m < .03 else "INCONCLUSIVE"
    print(f"{name}: edge short {st.mean(edge[t] for t in ids if th5[t] == 0):+.3f}, mid {st.mean(edge[t] for t in ids if th5[t] == 1):+.3f}, "
          f"long {st.mean(edge[t] for t in ids if th5[t] == 2):+.3f}; long - short {m:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {v}")
    return v
a = r5(old, {t: T[t]["real"] for t in old}, {t: T[t]["t1"] for t in old}, {t: B[t].get(1) for t in old}, {t: T[t]["description"] for t in old}, "old 450 (register)")
b = r5(fresh, {t: F[t]["real"] for t in fresh}, {t: F[t]["t1"] for t in fresh}, {t: C[t].get(1) for t in fresh}, {t: F[t]["description"] for t in fresh}, "fresh 450 (holdout)")
print(f"R5 claim: {'PASS' if a == b == 'PASS' else 'not claimed'}")
