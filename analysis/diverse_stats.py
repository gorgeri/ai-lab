# Score condition D against prereg-diverse-examples-2026-12-03.md. Usage: python3 analysis/diverse_stats.py
import json, math, random, statistics as st
lg = math.log2
T, B, D = {}, {}, {}
for l in open("lore-generator/runs/sonnet-20261203.jsonl"):
    r = json.loads(l)
    if r["kind"] == "task": T[r["id"]] = r
    elif r.get("text") and r["variant"] == "B": B.setdefault(r["task"], {})[r["no"]] = r.get("estimate")
for l in open("lore-generator/runs/diverse-20261203.jsonl"):
    r = json.loads(l)
    if r.get("text"): D.setdefault(r["task"], {})[r["no"]] = r.get("estimate")
ids = list(T)
for t in ids: D.setdefault(t, {})[1] = B[t].get(1)  # d1 = B answer no.1 (prereg)

err = lambda est, t: abs(lg(est / T[t]["real"])) if est and est > 0 else 2.0
def med_err(ans, t):
    e = [v for v in ans.values() if v and v > 0]
    return err(st.median(e), t) if e else 2.0
eB = {t: med_err(B[t], t) for t in ids}
eD = {t: med_err(D[t], t) for t in ids}

def boot(a, b, rounds=10000, seed=1):  # mean(a - b), paired over tasks
    rnd = random.Random(seed); d = [a[t] - b[t] for t in ids]; n = len(d)
    ms = sorted(sum(rnd.choice(d) for _ in range(n)) / n for _ in range(rounds))
    return st.mean(d), ms[int(.025 * rounds)], ms[int(.975 * rounds)]

def rho(ans_by_task, nos):
    cols = {n: [lg(ans_by_task[t][n] / T[t]["real"]) if ans_by_task[t].get(n) else None for t in ids] for n in nos}
    rs = []
    for i in nos:
        for j in nos:
            if i < j:
                pr = [(a, b) for a, b in zip(cols[i], cols[j]) if a is not None and b is not None]
                rs.append(st.correlation(*zip(*pr)))
    return st.mean(rs)

n_ans = sum(1 for t in ids for n in range(2, 6) if D[t].get(n))
print(f"D answers parsed: {n_ans}/1800\n")
r = rho(D, [1, 2, 3, 4, 5])
print("## Primary")
print(f"(a) mean pairwise error correlation in D: {r:.2f} (B: {rho(B, [1,2,3,4,5]):.2f}); n_eff {5/(1+4*r):.2f}; rule < 0.75 -> {'PASS' if r < 0.75 else 'FAIL'}")
m, lo, hi = boot(eB, eD)
print(f"(b) error B median {st.mean(eB.values()):.3f}, D median {st.mean(eD.values()):.3f}; B - D = {m:+.3f} [{lo:+.3f}, {hi:+.3f}]; rule >= 0.02 and lo > 0 -> {'PASS' if m >= 0.02 and lo > 0 else 'FAIL'}")
print("\n## Secondary: single example strategies vs d1 (most recent)")
names = {2: "range-covering", 3: "most similar (TF-IDF)", 4: "random older", 5: "random older 2"}
e1 = {t: err(D[t].get(1), t) for t in ids}
for n, nm in names.items():
    en = {t: err(D[t].get(n), t) for t in ids}
    m, lo, hi = boot(e1, en)
    print(f"- d{n} {nm}: {st.mean(en.values()):.3f} vs d1 {st.mean(e1.values()):.3f}; d1 - d{n} = {m:+.3f} [{lo:+.3f}, {hi:+.3f}]")

print("\n## Secondary: stacking D median + T1, leave-one-project-out")
def fit(rows):  # least squares y = a + b*x1 + c*x2
    X = [[1, x1, x2] for x1, x2, _ in rows]; y = [r[2] for r in rows]
    A = [[sum(x[i]*x[j] for x in X) for j in range(3)] for i in range(3)]; v = [sum(x[i]*yy for x, yy in zip(X, y)) for i in range(3)]
    for i in range(3):
        for j in range(i+1, 3):
            f = A[j][i]/A[i][i]; A[j] = [a-f*c for a, c in zip(A[j], A[i])]; v[j] -= f*v[i]
    w = [0]*3
    for i in (2, 1, 0): w[i] = (v[i]-sum(A[i][j]*w[j] for j in range(i+1, 3)))/A[i][i]
    return w
def dmed(t):
    e = [v for v in D[t].values() if v and v > 0]; return lg(st.median(e)) if e else lg(T[t]["t1"])
snap = lambda v, s: min((lg(x) for x in s), key=lambda x: abs(x - v))
eS = {}
for p in sorted({t.split(":")[0] for t in ids}):
    w = fit([(dmed(t), lg(T[t]["t1"]), lg(T[t]["real"])) for t in ids if not t.startswith(p + ":")])
    for t in ids:
        if t.startswith(p + ":"):
            eS[t] = abs(snap(w[0] + w[1]*dmed(t) + w[2]*lg(T[t]["t1"]), T[t]["scale"]) - lg(T[t]["real"]))
m, lo, hi = boot(eD, eS)
print(f"stacked {st.mean(eS.values()):.3f} vs D median {st.mean(eD.values()):.3f}; D - stacked = {m:+.3f} [{lo:+.3f}, {hi:+.3f}]")
m, lo, hi = boot(eB, eS)
print(f"stacked vs B median: B - stacked = {m:+.3f} [{lo:+.3f}, {hi:+.3f}]")
