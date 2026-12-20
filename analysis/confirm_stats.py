# Score the confirmation run against prereg-confirm-2026-12-05.md. Usage: python3 analysis/confirm_stats.py
import json, math, random, statistics as st
lg = math.log2
T, A = {}, {}
for l in open("lore-generator/runs/confirm-20261205.jsonl"):
    r = json.loads(l)
    if r["kind"] == "task": T[r["id"]] = r
    elif r.get("text"): A.setdefault(r["task"], {})[r["no"]] = r.get("estimate")
ids = list(T)
W = {1: (-0.1529, 0.6652, 0.3225), 3: (-0.1705, 0.7013, 0.2880)}  # frozen in prereg

err = lambda est, t: abs(lg(est / T[t]["real"])) if est and est > 0 else 2.0
snap = lambda v, s: min((lg(x) for x in s), key=lambda x: abs(x - v))
def stack(no, t):
    a, b, c = W[no]; e = A.get(t, {}).get(no)
    x = lg(e) if e and e > 0 else lg(T[t]["t1"])
    return abs(snap(a + b * x + c * lg(T[t]["t1"]), T[t]["scale"]) - lg(T[t]["real"]))

E = {"c1": {t: err(A.get(t, {}).get(1), t) for t in ids}, "c3": {t: err(A.get(t, {}).get(3), t) for t in ids},
     "S1": {t: stack(1, t) for t in ids}, "S3": {t: stack(3, t) for t in ids},
     "T1": {t: err(T[t]["t1"], t) for t in ids}, "T0": {t: err(T[t]["t0"], t) for t in ids}}

def boot(a, b, level=.95, rounds=10000, seed=1):  # mean(a - b), paired over tasks
    rnd = random.Random(seed); d = [a[t] - b[t] for t in ids]; n = len(d)
    ms = sorted(sum(rnd.choice(d) for _ in range(n)) / n for _ in range(rounds)); q = (1 - level) / 2
    return st.mean(d), ms[int(q * rounds)], ms[int((1 - q) * rounds) - 1]

parsed = {no: sum(1 for t in ids if A.get(t, {}).get(no)) for no in (1, 3)}
print(f"tasks {len(ids)}; parsed c1 {parsed[1]}/{len(ids)}, c3 {parsed[3]}/{len(ids)}\n")
print("| condition | mean error |\n|---|---|")
for k, v in E.items(): print(f"| {k} | {st.mean(v.values()):.3f} |")
print("\n## Primary (97.5% intervals, Bonferroni for 2 tests)")
for h, k in (("H1 similar examples", "c3"), ("H2 stacking", "S1")):
    m, lo, hi = boot(E["c1"], E[k], .975)
    print(f"{h}: c1 - {k} = {m:+.3f} [{lo:+.3f}, {hi:+.3f}]; rule >= 0.02 and lo > 0 -> {'GO' if m >= .02 and lo > 0 else 'NO-GO'}")
print("\n## Secondary (95% intervals)")
for a, b in (("c1", "S3"), ("T1", "c1"), ("T0", "c1"), ("c3", "S3")):
    m, lo, hi = boot(E[a], E[b])
    print(f"- {a} - {b} = {m:+.3f} [{lo:+.3f}, {hi:+.3f}] ({100 * m / st.mean(E[a].values()):+.0f}%)")
print("\n| project | c1 | c3 | S1 | S3 | T1 |\n|---|---|---|---|---|---|")
for p in sorted({t.split(':')[0] for t in ids}):
    pt = [t for t in ids if t.startswith(p + ":")]
    print(f"| {p} | " + " | ".join(f"{st.mean(E[k][t] for t in pt):.3f}" for k in ("c1", "c3", "S1", "S3", "T1")) + " |")
