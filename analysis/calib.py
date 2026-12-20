# Isotonic map from the model's estimate to the team's scale. Prereg: prereg-calib-2026-12-07.md. Usage: python3 analysis/calib.py
import json, math, random, statistics as st, sys
sys.path.insert(0, "lore-generator")
from lore import tawos
lg = math.log2; R = "lore-generator/runs/"
P = tawos.load_projects("lore-generator/data/tawos")
est = lambda r: r["estimate"] if r.get("estimate") and r["estimate"] > 0 else None
S = {1: {}, 2: {}, 3: {}}
for l in open(R + "sonnet-20261203.jsonl"):
    r = json.loads(l)
    if r["kind"] == "task": S[1].setdefault(r["id"], None)
    elif r.get("variant") == "B" and r.get("no") == 1: S[1][r["task"]] = est(r)
for l in open(R + "confirm-20261205.jsonl"):
    r = json.loads(l)
    if r["kind"] == "task": S[2].setdefault(r["id"], None)
    elif r.get("no") == 1: S[2][r["task"]] = est(r)
used = {t["id"] for t in tawos.build_tasks(P, 6, 75, 1)} | set(S[2])
keys = sorted({i.split(":")[0] for i in used}, key=lambda k: (-len(tawos.eligible(P[k])), k))
rnd = random.Random(3)
for key in keys:
    idx = [i for i in tawos.eligible(P[key]) if f"{key}:{i}" not in used]
    for i in sorted(rnd.sample(idx, 75)): S[3][f"{key}:{i}"] = None
for l in open(R + "r4confirm-20261205.jsonl"):
    r = json.loads(l)
    if r.get("variant") == "c1" and r.get("task") in S[3]: S[3][r["task"]] = est(r)
assert all(len(v) == 450 for v in S.values()), [len(v) for v in S.values()]
ALL = [(int(t.split(":")[1]), t.split(":")[0], e, s) for s in S for t, e in S[s].items()]

def pav(xs, ys):  # isotonic regression, returns sorted unique x and fitted y
    pts = {}
    for x, y in zip(xs, ys): pts.setdefault(x, []).append(y)
    blocks = [[x, st.mean(v), len(v)] for x, v in sorted(pts.items())]
    out = []
    for b in blocks:
        out.append([[b[0]], b[1], b[2]])
        while len(out) > 1 and out[-2][1] > out[-1][1]:
            a, c = out[-2], out.pop()
            a[1] = (a[1] * a[2] + c[1] * c[2]) / (a[2] + c[2]); a[2] += c[2]; a[0] += c[0]
    return [(x, y) for xs_, y, _ in out for x in xs_]

def calibrate(key, i, e):
    tr = [(lg(ee), lg(P[k][j]["sp"])) for j, k, ee, _ in ALL if k == key and j < i and ee]
    if len(tr) < 15 or not e: return e, False
    fit = pav([x for x, _ in tr], [y for _, y in tr]); x = lg(e)
    return 2 ** min(fit, key=lambda p: abs(p[0] - x))[1], True

def boot(xs, rounds=10000, seed=1):
    r = random.Random(seed); n = len(xs)
    v = sorted(sum(r.choice(xs) for _ in range(n)) / n for _ in range(rounds))
    return st.mean(xs), v[int(.025 * rounds)], v[int(.975 * rounds) - 1]

def concord(rows, f):
    out, by = [], {}
    for t in rows: by.setdefault(t["key"], []).append(t)
    for g in by.values():
        for a in range(len(g)):
            for b in range(a + 1, len(g)):
                x, y = g[a], g[b]; sc = x["scale"] if x["i"] > y["i"] else y["scale"]
                step = lambda v: min(range(len(sc)), key=lambda k: abs(lg(sc[k]) - lg(v)))
                if abs(step(x["real"]) - step(y["real"])) < 2: continue
                d = (f(y) - f(x)) * (1 if y["real"] > x["real"] else -1)
                out.append(1 if d > 0 else .5 if d == 0 else 0)
    return st.mean(out)

res = {}
for s, name in ((3, "seed 3 (primary)"), (2, "seed 2 (replication)"), (1, "seed 1 (exploratory)")):
    rows = []
    for t, e in S[s].items():
        key, i = t.split(":"); i = int(i); real = P[key][i]["sp"]; pr = [p for p in P[key][:i] if p["sp"]]
        t1 = st.median(p["sp"] for p in pr[-8:]); c, used_ = calibrate(key, i, e)
        rows.append(dict(key=key, i=i, real=real, scale=sorted({p["sp"] for p in pr}), e=e or t1, c=c or t1, fit=used_,
                         er=abs(lg(e / real)) if e else 2.0, ec=abs(lg(c / real)) if c else 2.0, et=abs(lg(t1 / real))))
    D, lo, hi = boot([r["er"] - r["ec"] for r in rows]); res[s] = (D, lo, hi)
    print(f"## {name}: error raw {st.mean(r['er'] for r in rows):.3f}, calibrated {st.mean(r['ec'] for r in rows):.3f}, T1 {st.mean(r['et'] for r in rows):.3f}; "
          f"D = {D:+.3f} [{lo:+.3f}, {hi:+.3f}]; calibrated (not fallback) {sum(r['fit'] for r in rows)}/{len(rows)}")
    print(f"   ordering: raw {concord(rows, lambda t: t['e']):.3f}, calibrated {concord(rows, lambda t: t['c']):.3f}")
print(f"H-CAL: {'GO' if res[3][0] >= .03 and res[3][1] > 0 and res[2][0] > 0 else 'NO-GO'}")
