# Quantum (ZZFeatureMap fidelity) vs classical RBF kernel ridge for story points. Prereg: prereg-quantum-kernel-2026-12-07.md
# Exact statevector simulation, 8 qubits. Usage: python3.12 analysis/quantum_kernel.py
import json, math, random, re, statistics as st, sys
from collections import Counter
import numpy as np
sys.path.insert(0, "lore-generator")
from lore import tawos
lg = math.log2; R = "lore-generator/runs/"
P = tawos.load_projects("lore-generator/data/tawos")
words = lambda t: re.findall(r"[a-z]{3,}", (t or "").lower())
NQ, LAM, NTRAIN = 8, 1.0, 200

# ---- tasks and LLM answers: same construction as rank_conformal.py
S2, S3 = {}, {}
for l in open(R + "confirm-20261205.jsonl"):
    r = json.loads(l)
    if r["kind"] == "task": S2[r["id"]] = None
    elif r.get("no") == 1 and r["task"] in S2: S2[r["task"]] = r["estimate"] if r.get("estimate") and r["estimate"] > 0 else None
used = {t["id"] for t in tawos.build_tasks(P, 6, 75, 1)} | set(S2)
keys = sorted({i.split(":")[0] for i in used}, key=lambda k: (-len(tawos.eligible(P[k])), k))
rnd = random.Random(3)
for key in keys:
    idx = [i for i in tawos.eligible(P[key]) if f"{key}:{i}" not in used]
    for i in sorted(rnd.sample(idx, 75)): S3[f"{key}:{i}"] = None
for l in open(R + "r4confirm-20261205.jsonl"):
    r = json.loads(l)
    if r.get("variant") == "c1" and r.get("task") in S3: S3[r["task"]] = r["estimate"] if r.get("estimate") and r["estimate"] > 0 else None

# ---- features per project: TF-IDF (top 2000 words) -> SVD 8 -> scale to [0, pi]
FEAT = {}
for key in keys:
    its = [i for i, p in enumerate(P[key]) if p["sp"] and p["description"]]
    docs = [words(P[key][i]["title"] + " " + P[key][i]["description"]) for i in its]
    vocab = [w for w, _ in Counter(w for d in docs for w in d).most_common(2000)]; vi = {w: n for n, w in enumerate(vocab)}
    df = Counter(w for d in docs for w in set(d) if w in vi); N = len(docs)
    X = np.zeros((N, len(vocab)))
    for r, d in enumerate(docs):
        for w, c in Counter(d).items():
            if w in vi: X[r, vi[w]] = c * math.log((N + 1) / (df[w] + 1))
    X /= np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-12)
    U, s, Vt = np.linalg.svd(X - X.mean(0), full_matrices=False)
    Z = U[:, :NQ] * s[:NQ]
    Z = (Z - Z.min(0)) / np.maximum(Z.max(0) - Z.min(0), 1e-12) * math.pi
    FEAT[key] = {i: Z[n] for n, i in enumerate(its)}

# ---- ZZFeatureMap statevector
bits = np.array([[(s >> k) & 1 for k in range(NQ)] for s in range(2 ** NQ)])
H1 = np.array([[1, 1], [1, -1]]) / math.sqrt(2); H = H1
for _ in range(NQ - 1): H = np.kron(H, H1)
pairs = [(j, k) for j in range(NQ) for k in range(j + 1, NQ)]
xor = np.stack([bits[:, j] ^ bits[:, k] for j, k in pairs], 1)
def state(x):
    ph = 2 * bits @ x + 2 * xor @ np.array([(math.pi - x[j]) * (math.pi - x[k]) for j, k in pairs])
    v = np.zeros(2 ** NQ, complex); v[0] = 1
    for _ in range(2): v = np.exp(1j * ph) * (H @ v)
    return v
SV = {}
def sv(key, i):
    if (key, i) not in SV: SV[(key, i)] = state(FEAT[key][i])
    return SV[(key, i)]

def krr(K, k, y):
    m = y.mean(); return m + k @ np.linalg.solve(K + LAM * np.eye(len(y)), y - m)

def predict(tid):
    key, i = tid.split(":"); i = int(i)
    tr = [j for j in FEAT[key] if j < i][-NTRAIN:]
    y = np.array([lg(P[key][j]["sp"]) for j in tr])
    Xtr = np.array([FEAT[key][j] for j in tr]); x = FEAT[key].get(i)
    if x is None: return None
    Vtr = np.array([sv(key, j) for j in tr]); v = sv(key, i)
    Kq = np.abs(Vtr.conj() @ Vtr.T) ** 2; kq = np.abs(Vtr.conj() @ v) ** 2
    d2 = ((Xtr[:, None] - Xtr[None]) ** 2).sum(-1); g = 1 / np.median(d2[np.triu_indices(len(tr), 1)])
    Kc = np.exp(-g * d2); kc = np.exp(-g * ((Xtr - x) ** 2).sum(-1))
    return krr(Kq, kq, y), krr(Kc, kc, y)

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
for name, S in (("seed 2 (primary)", S2), ("seed 3 (replication)", S3)):
    rows = []
    for tid, est in S.items():
        p = predict(tid)
        if p is None: continue
        key, i = tid.split(":"); i = int(i); pr = [q for q in P[key][:i] if q["sp"]]; t1 = st.median(q["sp"] for q in pr[-8:])
        real = P[key][i]["sp"]
        rows.append(dict(key=key, i=i, real=real, scale=sorted({q["sp"] for q in pr}), q=p[0], c=p[1], llm=lg(est) if est else lg(t1),
                         eq=abs(p[0] - lg(real)), ec=abs(p[1] - lg(real)), el=abs(lg(est / real)) if est else 2.0, et=abs(lg(t1 / real))))
    D, lo, hi = boot([r["ec"] - r["eq"] for r in rows]); res[name] = (D, lo, hi)
    print(f"## {name}: n {len(rows)}; error quantum {st.mean(r['eq'] for r in rows):.3f}, classical RBF {st.mean(r['ec'] for r in rows):.3f}, "
          f"LLM {st.mean(r['el'] for r in rows):.3f}, T1 {st.mean(r['et'] for r in rows):.3f}; D = {D:+.3f} [{lo:+.3f}, {hi:+.3f}]")
    print(f"   ordering concordance: quantum {concord(rows, lambda t: t['q']):.3f}, classical {concord(rows, lambda t: t['c']):.3f}, LLM {concord(rows, lambda t: t['llm']):.3f}")
D2, lo2, _ = res["seed 2 (primary)"]
print(f"H-Q: {'GO' if D2 >= .03 and lo2 > 0 and res['seed 3 (replication)'][0] > 0 else 'NO-GO'}")
