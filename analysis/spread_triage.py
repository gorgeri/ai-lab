# Score prereg-spread-triage-2026-12-07.md. Usage: python3 analysis/spread_triage.py
import json, math, random, statistics as st, sys
lg = math.log2
R = "lore-generator/runs/"

def load(path, keyf):
    T, A = {}, {}
    for l in open(R + path):
        r = json.loads(l)
        if r["kind"] == "task": T[r["id"]] = r
        elif r.get("text") and r.get("estimate") and r["estimate"] > 0:
            k = keyf(r)
            if k: A.setdefault(r["task"], {})[k] = r["estimate"]
    return T, A

def panel(T, A, keys):
    """task -> (spread, group estimate, error); tasks with < 3 parsed answers dropped."""
    out, dropped = {}, 0
    for t, task in T.items():
        xs = [lg(A.get(t, {})[k]) for k in keys if k in A.get(t, {})]
        if len(xs) < 3: dropped += 1; continue
        g = st.median(xs)
        out[t] = dict(s=st.pstdev(xs), g=g, err=abs(g - lg(task["real"])), real=task["real"], t1=task["t1"], scale=task.get("scale"))
    return out, dropped

def split_D(rows, key):
    rnd = random.Random(1); rows = rows[:]; rnd.shuffle(rows)
    rows.sort(key=lambda r: r[key]); h = len(rows) // 2
    lo, hi = rows[:h], rows[h:]
    return st.mean(r["err"] for r in hi) - st.mean(r["err"] for r in lo), lo, hi

def boot(rows, f, rounds=10000, seed=1):
    rnd = random.Random(seed); n = len(rows)
    ms = sorted(f([rnd.choice(rows) for _ in range(n)]) for _ in range(rounds))
    return ms[int(.025 * rounds)], ms[int(.975 * rounds) - 1]

def snap(v, scale): return min((lg(x) for x in scale), key=lambda x: abs(x - v))

def within_value(rows, key="s"):
    groups = {}
    for r in rows: groups.setdefault(round(snap(r["g"], r["scale"]), 3), []).append(r)
    big = [g for g in groups.values() if len(g) >= 20]
    def f(gs):
        n = sum(len(g) for g in gs)
        return sum(len(g) * split_D(g, key)[0] for g in gs) / n
    rnd = random.Random(1); ms = []
    for _ in range(2000):
        ms.append(f([[rnd.choice(g) for _ in g] for g in big]))
    ms.sort()
    return f(big), ms[50], ms[1949], [len(g) for g in big]

def spearman(a, b):
    rank = lambda v: {i: r for r, i in enumerate(sorted(range(len(v)), key=lambda i: v[i]))}
    ra, rb = rank(a), rank(b)
    return st.correlation([ra[i] for i in range(len(a))], [rb[i] for i in range(len(b))])

def report(name, rows, decide=False, single=None):
    rows = list(rows.values())
    D, lo, hi = split_D(rows, "s")
    blo, bhi = boot(rows, lambda rs: split_D(rs, "s")[0])
    for r in rows: r["r"] = abs(r["g"] - lg(r["t1"]))
    Dr = split_D(rows, "r")[0]
    wv, wlo, whi, sizes = within_value(rows)
    zero = [r for r in rows if r["s"] == 0]
    print(f"\n## {name} (n={len(rows)})")
    print(f"- D (high - low spread half) = {D:+.3f} [{blo:+.3f}, {bhi:+.3f}]; low half {st.mean(r['err'] for r in lo):.3f}, high half {st.mean(r['err'] for r in hi):.3f}, all {st.mean(r['err'] for r in rows):.3f}")
    print(f"- within-value D = {wv:+.3f} [{wlo:+.3f}, {whi:+.3f}] (groups {sizes})")
    print(f"- no-model score r = |log2(group/T1)|: D_r = {Dr:+.3f} (spread {D:+.3f})")
    print(f"- Spearman(s, error) = {spearman([r['s'] for r in rows], [r['err'] for r in rows]):+.3f}")
    print(f"- s = 0 share {len(zero) / len(rows):.0%}, their error {st.mean(r['err'] for r in zero) if zero else float('nan'):.3f}")
    t1 = {id(r): abs(lg(r['t1'] / r['real'])) for r in rows}
    print(f"- low half: group {st.mean(r['err'] for r in lo):.3f} vs T1 {st.mean(t1[id(r)] for r in lo):.3f}" + (f" vs single {single} {st.mean(r['single'] for r in lo):.3f}" if single else ""))
    srt = sorted(rows, key=lambda r: r["s"])
    print("- risk-coverage: " + ", ".join(f"{c}% {st.mean(r['err'] for r in srt[:max(1, len(srt) * c // 100)]):.3f}" for c in (25, 50, 75, 100)))
    if decide:
        ok1 = D >= .10 and blo > 0; ok2 = wv > 0 and wlo > 0; ok3 = D > Dr
        print(f"- rule 1 {'PASS' if ok1 else 'FAIL'}, rule 2 {'PASS' if ok2 else 'FAIL'}, rule 3 {'PASS' if ok3 else 'FAIL'} -> {'GO' if ok1 and ok2 and ok3 else 'NO-GO'}")

if "--seed3" in sys.argv:  # addendum in the prereg: distance from T1 as a risk flag, untouched seed-3 sample
    sys.path.insert(0, "lore-generator"); from lore import tawos
    P = tawos.load_projects("lore-generator/data/tawos")
    used = {t["id"] for t in tawos.build_tasks(P, 6, 75, 1)}
    used |= {json.loads(l)["id"] for l in open(R + "confirm-20261205.jsonl") if '"kind": "task"' in l}
    keys = sorted({i.split(":")[0] for i in used}, key=lambda k: (-len(tawos.eligible(P[k])), k))
    rng, T3 = random.Random(3), {}
    for key in keys:  # same code as r4confirm_run.py
        idx = [i for i in tawos.eligible(P[key]) if f"{key}:{i}" not in used]
        for i in sorted(rng.sample(idx, 75)):
            pr = [p for p in P[key][:i] if p["sp"]]
            T3[f"{key}:{i}"] = dict(real=P[key][i]["sp"], scale=sorted({p["sp"] for p in pr})[:12], t1=st.median(p["sp"] for p in pr[-8:]))
    A3 = {}
    for l in open(R + "r4confirm-20261205.jsonl"):
        r = json.loads(l)
        if r.get("text") and r.get("estimate") and r["estimate"] > 0: A3.setdefault(r["task"], {})[r["variant"]] = r["estimate"]
    assert set(A3) == set(T3), (len(set(A3) & set(T3)), len(T3))
    for v in ("c1", "k16"):
        rows = []
        for t, task in T3.items():
            e = A3[t].get(v); g = lg(e) if e else lg(task["t1"])
            rows.append(dict(g=g, err=abs(g - lg(task["real"])) if e else 2.0, r=abs(g - lg(task["t1"])), scale=task["scale"]))
        D, lo, hi = split_D(rows, "r"); blo, bhi = boot(rows, lambda rs: split_D(rs, "r")[0])
        wv, wlo, whi, sizes = within_value(rows, "r")
        print(f"## seed 3, {v}: D_r = {D:+.3f} [{blo:+.3f}, {bhi:+.3f}]; low half {st.mean(r['err'] for r in lo):.3f}, high half {st.mean(r['err'] for r in hi):.3f}; r = 0 share {sum(r['r'] == 0 for r in rows) / len(rows):.0%}")
        print(f"   within-value D_r = {wv:+.3f} [{wlo:+.3f}, {whi:+.3f}] (groups {sizes})")
        if v == "c1": print(f"   -> {'GO' if D >= .10 and blo > 0 and wv > 0 and wlo > 0 else 'NO-GO'}")
    sys.exit()

# Discovery: seed 1
TS, AS = load("sonnet-20261203.jsonl", lambda r: (r["variant"], r["no"]))
_, AD = load("eval-20261202-180921.jsonl", lambda r: (r["variant"], r["no"]))
print("# Discovery (seed 1), no decision")
for name, A, v in (("DeepSeek B", AD, "B"), ("Sonnet B", AS, "B"), ("Sonnet P (personas)", AS, "Л")):
    rows, dr = panel(TS, A, [(v, i) for i in range(1, 6)])
    report(name, rows)
    if dr: print(f"- dropped {dr}")

# Confirmation: seed 2
T2, A2 = load("confirm-20261205.jsonl", lambda r: f"c{r['no']}")
for l in open(R + "round2-20261205.jsonl"):
    r = json.loads(l)
    if r["kind"] == "answer" and r.get("text") and r.get("estimate") and r["estimate"] > 0:
        A2.setdefault(r["task"], {})[r["variant"]] = r["estimate"]
rows, dr = panel(T2, A2, ["c1", "c3", "k16", "k32", "opus", "haiku"])
for t, r in rows.items():
    e = A2.get(t, {}).get("c1"); r["single"] = abs(lg(e / r["real"])) if e else 2.0
print("\n# Confirmation (seed 2), decision")
report("six Claude answers", rows, decide=True, single="c1")
if dr: print(f"- dropped {dr}")
