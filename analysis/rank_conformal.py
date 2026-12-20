# Score prereg-rank-conformal-2026-12-07.md. $0, existing answers. Usage: python3 analysis/rank_conformal.py
import json, math, random, re, statistics as st, sys
from collections import Counter
sys.path.insert(0, "lore-generator")
from lore import tawos
lg = math.log2; R = "lore-generator/runs/"
P = tawos.load_projects("lore-generator/data/tawos")
src = open("analysis/r135.py").read()  # reuse R1's TF-IDF helpers without running r135
exec(src[src.index("def unit_vecs"):src.index("def pairs_for(")])
words = lambda t: re.findall(r"[a-z]{3,}", (t or "").lower())

def rng_of(text):
    m = re.search(r"ДИАПАЗОН:\s*([\d.,]+)\s*[-–—]\s*([\d.,]+)", text or "")
    try: return (float(m.group(1).replace(",", ".")), float(m.group(2).replace(",", "."))) if m else None
    except ValueError: return None

def task(key, i):
    pr = [p for p in P[key][:i] if p["sp"]]
    ex = pr[-8:]
    return dict(key=key, i=i, real=P[key][i]["sp"], t1=st.median(p["sp"] for p in ex),
                scale=sorted({p["sp"] for p in pr}), s=st.pstdev([lg(p["sp"]) for p in ex]))

# seed 2
T2 = {}
for l in open(R + "confirm-20261205.jsonl"):
    r = json.loads(l)
    if r["kind"] == "task": k, i = r["id"].split(":"); T2[r["id"]] = task(k, int(i))
    elif r.get("no") == 1 and r["task"] in T2:
        T2[r["task"]]["est"] = r["estimate"] if r.get("estimate") and r["estimate"] > 0 else None
        T2[r["task"]]["rng"] = rng_of(r.get("text"))
# seed 3, same code as spread_triage.py --seed3
used = {t["id"] for t in tawos.build_tasks(P, 6, 75, 1)} | set(T2)
keys = sorted({i.split(":")[0] for i in used}, key=lambda k: (-len(tawos.eligible(P[k])), k))
rnd, T3 = random.Random(3), {}
for key in keys:
    idx = [i for i in tawos.eligible(P[key]) if f"{key}:{i}" not in used]
    for i in sorted(rnd.sample(idx, 75)): T3[f"{key}:{i}"] = task(key, i)
for l in open(R + "r4confirm-20261205.jsonl"):
    r = json.loads(l)
    if r.get("variant") == "c1" and r.get("task") in T3:
        T3[r["task"]]["est"] = r["estimate"] if r.get("estimate") and r["estimate"] > 0 else None
        T3[r["task"]]["rng"] = rng_of(r.get("text"))
assert all("est" in t for t in T3.values()) and all("est" in t for t in T2.values())

def add_tsim(T):
    for key in {t["key"] for t in T.values()}:
        its = [(i, p) for i, p in enumerate(P[key]) if p["sp"] and p["description"]]
        vs = unit_vecs([words(p["title"] + " " + p["description"]) for _, p in its])
        pos = {i: n for n, (i, _) in enumerate(its)}
        for t in T.values():
            if t["key"] != key: continue
            me = pos.get(t["i"])
            v = vs[me] if me is not None else unit_vecs([words(P[key][t["i"]]["title"] + " " + P[key][t["i"]]["description"])] + [])[0]
            lim = me if me is not None else sum(1 for i, _ in its if i < t["i"])
            best = max(range(max(0, lim - 500), lim), key=lambda j: dot(v, vs[j]), default=None)
            t["tsim"] = its[best][1]["sp"] if best is not None else t["t1"]
for T in (T2, T3): add_tsim(T)

def concord(ts):
    out = {"model": [], "t1": [], "tsim": []}
    by = {}
    for t in ts: by.setdefault(t["key"], []).append(t)
    for g in by.values():
        for a in range(len(g)):
            for b in range(a + 1, len(g)):
                x, y = g[a], g[b]
                sc = x["scale"] if x["i"] > y["i"] else y["scale"]
                step = lambda v: min(range(len(sc)), key=lambda k: abs(lg(sc[k]) - lg(v)))
                if abs(step(x["real"]) - step(y["real"])) < 2 or x["real"] == y["real"]: continue
                sign = 1 if y["real"] > x["real"] else -1
                for name, f in (("model", lambda t: t["est"] or t["t1"]), ("t1", lambda t: t["t1"]), ("tsim", lambda t: t["tsim"])):
                    d = (f(y) - f(x)) * sign
                    out[name].append(1 if d > 0 else .5 if d == 0 else 0)
    return {k: st.mean(v) for k, v in out.items()}, len(out["model"])

def rank_report(name, T):
    ts = list(T.values()); c, n = concord(ts)
    rnd = random.Random(1); bs = []
    for _ in range(2000):
        s = [rnd.choice(ts) for _ in ts]
        # resampled duplicates are distinct draws; keep them, a duplicate pair with itself has equal labels and is skipped
        bs.append(concord(s)[0])
    ci = lambda f: (sorted(f(b) for b in bs)[50], sorted(f(b) for b in bs)[1949])
    lo, hi = ci(lambda b: b["model"] - b["tsim"])
    print(f"## {name}: pairs {n}; concordance model {c['model']:.3f} {ci(lambda b: b['model'])}, T1 {c['t1']:.3f}, T_sim {c['tsim']:.3f}; model - T_sim {c['model'] - c['tsim']:+.3f} [{lo:+.3f}, {hi:+.3f}]")
    return c, lo

c2, lo2 = rank_report("seed 2 (primary)", T2)
c3, _ = rank_report("seed 3 (replication)", T3)
print(f"H-R: {'GO' if c2['model'] >= .70 and lo2 > 0 and c3['model'] >= .65 and c3['model'] > c3['tsim'] else 'NO-GO'}")

# H-C
est = lambda t: t["est"] or t["t1"]
r2 = sorted(abs(lg(est(t) / t["real"])) for t in T2.values()); n = len(r2)
q = r2[math.ceil(.8 * (n + 1)) - 1]
a2 = sorted(abs(lg(est(t) / t["real"])) / (t["s"] + .25) for t in T2.values()); qa = a2[math.ceil(.8 * (n + 1)) - 1]
t3 = list(T3.values())
cov = st.mean(abs(lg(est(t) / t["real"])) <= q for t in t3)
cova = st.mean(abs(lg(est(t) / t["real"])) <= qa * (t["s"] + .25) for t in t3)
wa = st.mean(qa * (t["s"] + .25) for t in t3)
own = [t for t in t3 if t["rng"] and t["rng"][0] <= t["rng"][1]]
covo = st.mean(t["rng"][0] <= t["real"] <= t["rng"][1] for t in own)
print(f"\n## conformal: plain q = {q:.3f} log2 (x/÷ {2 ** q:.2f}); coverage on seed 3 {cov:.3f}")
print(f"- adaptive: coverage {cova:.3f}, mean width {wa:.3f} vs plain {q:.3f} ({(1 - wa / q):+.0%} narrower)")
print(f"- model's own stated range: coverage {covo:.3f} on {len(own)} tasks")
for key in sorted({t['key'] for t in t3}):
    print(f"   {key}: plain coverage {st.mean(abs(lg(est(t) / t['real'])) <= q for t in t3 if t['key'] == key):.2f}")
print(f"H-C: {'GO' if .76 <= cov <= .84 and .76 <= cova <= .84 and wa <= .9 * q else 'NO-GO'}")
