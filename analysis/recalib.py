# Exploratory (not pre-registered): post-hoc recalibration of existing B answers, leave-one-project-out.
import json, math, statistics as st, random
def load(p):
    T, A = {}, {}
    for l in open(p):
        r = json.loads(l)
        if r["kind"] == "task": T[r["id"]] = r
        elif r.get("text") and r["variant"] == "B" and r.get("estimate"): A.setdefault(r["task"], {})[r["no"]] = r["estimate"]
    return T, A
lg = math.log2
def rows(p):
    T, A = load(p); out = {}
    for t, r in T.items():
        e = list(A.get(t, {}).values())
        if e: out[t] = dict(P=r["id"].split(":")[0], R=lg(r["real"]), L=lg(st.median(e)), E=lg(r["t1"]), S=SCALE.get(t))
    return out
SCALE = {json.loads(l)["id"]: json.loads(l)["scale"] for l in open("lore-generator/runs/sonnet-20261203.jsonl") if '"kind": "task"' in l}
D, S = rows("lore-generator/runs/eval-20261202-180921.jsonl"), rows("lore-generator/runs/sonnet-20261203.jsonl")
ids = sorted(set(D) & set(S))

def ols(X, y):  # tiny normal-equations least squares
    k = len(X[0]); A = [[sum(x[i]*x[j] for x in X) for j in range(k)] for i in range(k)]
    b = [sum(x[i]*v for x, v in zip(X, y)) for i in range(k)]
    for i in range(k):  # gaussian elimination
        p = A[i][i]
        for j in range(i+1, k):
            f = A[j][i]/p; A[j] = [a - f*c for a, c in zip(A[j], A[i])]; b[j] -= f*b[i]
    w = [0]*k
    for i in reversed(range(k)): w[i] = (b[i] - sum(A[i][j]*w[j] for j in range(i+1, k)))/A[i][i]
    return w
def snap(v, scale): return min((lg(s) for s in scale), key=lambda s: abs(s - v))

feats = {
 "raw B (Sonnet)": None,
 "bias shift": lambda d: [1, d["L"]] ,
 "linear on own answer": lambda d: [1, d["L"]],
 "answer + T1 anchor": lambda d: [1, d["L"], d["E"]],
 "both models + T1": lambda d: [1, d["L"], d["Ld"], d["E"]],
}
for t in ids: S[t]["Ld"] = D[t]["L"]
projects = sorted({S[t]["P"] for t in ids})
res = {}
for name, f in feats.items():
    err = {}
    for p in projects:
        tr = [S[t] for t in ids if S[t]["P"] != p]; te = [t for t in ids if S[t]["P"] == p]
        if f is None:
            pred = {t: S[t]["L"] for t in te}
        elif name == "bias shift":
            b = st.mean(d["R"] - d["L"] for d in tr); pred = {t: S[t]["L"] + b for t in te}
        else:
            w = ols([f(d) for d in tr], [d["R"] for d in tr])
            pred = {t: sum(a*c for a, c in zip(w, f(S[t]))) for t in te}
        for t in te: err[t] = abs(snap(pred[t], S[t]["S"]) - S[t]["R"])
    res[name] = err
base = res["raw B (Sonnet)"]
rnd = random.Random(1)
for name, err in res.items():
    m = st.mean(err[t] for t in ids)
    gains = []
    for _ in range(4000):
        s = [rnd.choice(ids) for _ in ids]
        b0 = sum(base[t] for t in s); gains.append((b0 - sum(err[t] for t in s))/b0)
    gains.sort()
    print(f"{name:28s} {m:.3f}  gain {100*(st.mean(gains)):+.1f}% [{100*gains[100]:+.1f}, {100*gains[3899]:+.1f}]")
