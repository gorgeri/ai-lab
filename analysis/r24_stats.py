# Score R2 and R4 against prereg-round2-2026-12-05.md. Usage: python3 analysis/r24_stats.py
import json, math, random, statistics as st, sys
sys.path.insert(0, "lore-generator"); sys.path.insert(0, "analysis")
from lore import tawos
from confirm_run import fresh_tasks
lg = math.log2
projects = tawos.load_projects("lore-generator/data/tawos")
F = {t["id"]: t for t in fresh_tasks(projects)}; ids = list(F)
A = {}
for l in open("lore-generator/runs/confirm-20261205.jsonl"):
    r = json.loads(l)
    if r.get("kind") == "answer" and r.get("text") and r["no"] == 1: A.setdefault(r["task"], {})["c1"] = r.get("estimate")
for l in open("lore-generator/runs/round2-20261205.jsonl"):
    r = json.loads(l)
    if r.get("text"): A.setdefault(r["task"], {})[r["variant"]] = r.get("estimate")
err = lambda e, t: abs(lg(e / F[t]["real"])) if e and e > 0 else 2.0
sgn = lambda e, t: lg(e / F[t]["real"]) if e and e > 0 else None
def prior(t):
    k, i = t.split(":"); return [p for p in projects[k][:int(i)] if p["sp"]]
def med3(t):
    v = [A[t].get(k) for k in ("c1", "haiku", "opus") if A[t].get(k)]; return st.median(v) if v else None
E = {k: {t: err(A.get(t, {}).get(k), t) for t in ids} for k in ("c1", "haiku", "opus", "k16", "k32")}
E["median3"] = {t: err(med3(t), t) for t in ids}
for n in (8, 16, 32): E[f"T{n}"] = {t: err(st.median(p["sp"] for p in prior(t)[-n:]), t) for t in ids}
def boot(a, b, rounds=10000, seed=1):
    rnd = random.Random(seed); d = [a[t] - b[t] for t in ids]; n = len(d)
    ms = sorted(sum(rnd.choice(d) for _ in range(n)) / n for _ in range(rounds))
    return st.mean(d), ms[int(.025 * rounds)], ms[int(.975 * rounds) - 1]
def corr(x, y):
    pr = [(sgn(A[t].get(x), t), sgn(A[t].get(y), t)) for t in ids]; pr = [p for p in pr if None not in p]
    return st.correlation(*zip(*pr))
print("parsed: " + ", ".join(f"{k} {sum(1 for t in ids if A.get(t, {}).get(k))}" for k in ("c1", "haiku", "opus", "k16", "k32")))
print("| condition | mean error |\n|---|---|\n" + "\n".join(f"| {k} | {st.mean(v.values()):.3f} |" for k, v in E.items()))
print("\n## R2 capability ladder")
m, lo, hi = boot(E["c1"], E["opus"])
print(f"(a) c1 - opus = {m:+.3f} [{lo:+.3f}, {hi:+.3f}] -> " + ("REFUTED (opus better)" if m >= .03 and lo > 0 else "flat (inside +/-0.04)" if lo > -.04 and hi < .04 else "inconclusive"))
rso, rsh, rho = corr("c1", "opus"), corr("c1", "haiku"), corr("haiku", "opus")
print(f"(b) signed-error correlation Sonnet-Opus {rso:.2f}, Sonnet-Haiku {rsh:.2f}, Haiku-Opus {rho:.2f} -> " +
      ("shared (both >= 0.75)" if min(rso, rsh) >= .75 else "INDEPENDENCE (< 0.60)" if min(rso, rsh) < .60 else "between"))
m, lo, hi = boot(E["c1"], E["median3"])
print(f"(c) c1 - median of three = {m:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {'GO for mixing' if m >= .02 and lo > 0 else 'no ensemble gain'}")
m, lo, hi = boot(E["haiku"], E["c1"]); print(f"secondary: haiku - c1 = {m:+.3f} [{lo:+.3f}, {hi:+.3f}]")
m, lo, hi = boot(E["T8"], E["haiku"]); print(f"secondary: T1 - haiku = {m:+.3f} [{lo:+.3f}, {hi:+.3f}]")
print("\n## R4 more examples")
m, lo, hi = boot(E["c1"], E["k32"]); m16, lo16, hi16 = boot(E["c1"], E["k16"])
go = m >= .02 and lo > 0
mean = lambda k: st.mean(E[k].values())
stable = mean("k32") <= mean("k16") <= mean("c1") or m16 >= .01
print(f"c1 - k32 = {m:+.3f} [{lo:+.3f}, {hi:+.3f}]; c1 - k16 = {m16:+.3f} [{lo16:+.3f}, {hi16:+.3f}] -> " +
      ("GO" + ("" if stable else " (unstable)") if go else "NO-GO, 8 are enough" if lo > -.03 and hi < .03 else "NO-GO, inconclusive"))
for n in (16, 32):
    m, lo, hi = boot(E[f"T{n}"], E[f"k{n}"]); print(f"secondary: T{n} - k{n} = {m:+.3f} [{lo:+.3f}, {hi:+.3f}]")
