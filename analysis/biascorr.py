# Prereg: prereg-biascorr-2026-12-07.md. Usage: python3 analysis/biascorr.py
import json, math, random, statistics as st, sys
sys.path.insert(0, "lore-generator"); from lore import tawos
lg = math.log2; R = "lore-generator/runs/"
P = tawos.load_projects("lore-generator/data/tawos")
rows = {}
def add(path, keep):
    for l in open(R + path):
        r = json.loads(l)
        if r.get("kind") == "answer" and keep(r) and r.get("estimate") and r["estimate"] > 0:
            rows[r["task"]] = r["estimate"]
add("sonnet-20261203.jsonl", lambda r: r["variant"] == "B" and r["no"] == 1)
add("confirm-20261205.jsonl", lambda r: r["no"] == 1)
add("r4confirm-20261205.jsonl", lambda r: r["variant"] == "c1")
seed = {}
for path, s in (("sonnet-20261203.jsonl", 1), ("confirm-20261205.jsonl", 2)):
    for l in open(R + path):
        r = json.loads(l)
        if r["kind"] == "task": seed[r["id"]] = s
for l in open(R + "r4confirm-20261205.jsonl"):
    t = json.loads(l)["task"]; seed.setdefault(t, 3)
T = []
for tid, s in seed.items():
    k, i = tid.split(":"); i = int(i)
    pr = [p for p in P[k][:i] if p["sp"]]
    T.append(dict(id=tid, key=k, i=i, seed=s, real=P[k][i]["sp"], est=rows.get(tid), scale=sorted({p["sp"] for p in pr})[:12],
                  t1=st.median(p["sp"] for p in pr[-8:])))
T.sort(key=lambda t: (t["key"], t["i"]))
missing = sum(t["est"] is None for t in T)
snap = lambda v, s: min((lg(x) for x in s), key=lambda x: abs(x - v))
def run(K, alpha, field="est"):
    raw, cor, by = [], [], []
    hist = {}
    for t in T:
        x = lg(t[field]) if t[field] else lg(t["t1"])
        h = hist.setdefault(t["key"], [])
        b = st.mean(h[-K:]) if len(h) >= K else 0
        c = snap(x - alpha * b, t["scale"])
        raw.append(abs(x - lg(t["real"]))); cor.append(abs(c - lg(t["real"]))); by.append(t["seed"])
        h.append(x - lg(t["real"]))
    return raw, cor, by
def boot(d, rounds=10000, s=1):
    rnd = random.Random(s); n = len(d)
    v = sorted(sum(rnd.choice(d) for _ in range(n)) / n for _ in range(rounds))
    return st.mean(d), v[int(.025 * rounds)], v[int(.975 * rounds) - 1]
print(f"tasks {len(T)}, missing estimates {missing} (fallback T1)")
ac = []
for k in sorted({t["key"] for t in T}):
    e = [lg((t["est"] or t["t1"]) / t["real"]) for t in T if t["key"] == k]
    ac.append(st.correlation(e[:-1], e[1:]))
print("lag-1 autocorrelation of signed error per project: " + ", ".join(f"{a:+.2f}" for a in ac))
raw, cor, by = run(10, 1)
g, lo, hi = boot([a - b for a, b in zip(raw, cor)])
per = [st.mean(a - b for a, b, s in zip(raw, cor, by) if s == q) for q in (1, 2, 3)]
print(f"PRIMARY K=10 full: raw {st.mean(raw):.3f}, corrected {st.mean(cor):.3f}, gain {g:+.3f} [{lo:+.3f}, {hi:+.3f}]; per seed " + ", ".join(f"{x:+.3f}" for x in per))
print(f"-> {'GO' if g >= .02 and lo > 0 and sum(x > 0 for x in per) >= 2 else 'NO-GO'}")
for K, a in ((5, 1), (20, 1), (10, .5)):
    raw, cor, _ = run(K, a); g, lo, hi = boot([x - y for x, y in zip(raw, cor)])
    print(f"secondary K={K} alpha={a}: gain {g:+.3f} [{lo:+.3f}, {hi:+.3f}]")
raw, cor, _ = run(10, 1, "t1"); g, lo, hi = boot([x - y for x, y in zip(raw, cor)])
print(f"secondary T1 corrected: raw {st.mean(raw):.3f}, corrected {st.mean(cor):.3f}, gain {g:+.3f} [{lo:+.3f}, {hi:+.3f}]")
