# Sleep experiment stats. Prereg: prereg-sleep-2026-12-02.md
# M0=S0, M1=S1 from runs/sprint-full-<p>; M2=S4, M3=S4p from runs/sleep-<p>.
# Usage: python3 sleep_stats.py ~/Projects/lore-lab/runs > sleep-pilot.md
import json, math, random, statistics as st, sys
from collections import defaultdict
from pathlib import Path

RUNS = Path(sys.argv[1])
PROJECTS = ["mesos", "springxd", "titanium", "appceleratorstudio"]
NAME = {"S0": "M0 no memory", "S1": "M1 raw last-3", "S4": "M2 sleep", "S4p": "M3 placebo"}
rows = []
for p in PROJECTS:
    for d, vs in ((f"sprint-full-{p}", ("S0", "S1")), (f"sleep-{p}", ("S4", "S4p"))):
        f = RUNS / d / "sprint_results.json"
        if f.exists():
            rows += [{**r, "project": p} for r in json.load(open(f))["rows"] if r["variant"] in vs]

# key (project, sprint, task) -> variant -> row; keep tickets every variant answered
by = defaultdict(dict)
for r in rows:
    if r["team"] is not None:
        by[(r["project"], r["sprint"], r["task"])][r["variant"]] = r
full = {k: v for k, v in by.items() if len(v) == 4}
late = {k: v for k, v in full.items() if k[1] >= 5}

mae = lambda r: abs(r["team"] - r["truth"])
lg = lambda r: abs(math.log2(r["team"] / r["truth"])) if r["team"] > 0 and r["truth"] > 0 else 2.0

def diff_ci(data, a, b, f, rounds=10000, seed=1):
    cl = defaultdict(list)
    for k, v in data.items():
        cl[(k[0], k[1])].append(f(v[a]) - f(v[b]))
    keys, rng, vals = list(cl), random.Random(seed), []
    for _ in range(rounds):
        s = [x for c in rng.choices(keys, k=len(keys)) for x in cl[c]]
        vals.append(st.mean(s))
    vals.sort()
    point = st.mean(x for c in keys for x in cl[c])
    return point, vals[int(.025 * rounds)], vals[int(.975 * rounds) - 1], len(keys)

def neff(data, v):  # mean pairwise corr of member errors across tickets -> n/(1+(n-1)rho)
    errs = [[(x - r[v]["truth"]) if x is not None else None for x in r[v]["final"]] for r in data.values()]
    cols = list(zip(*errs))
    rs = []
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            pr = [(a, b) for a, b in zip(cols[i], cols[j]) if a is not None and b is not None]
            if len(pr) > 2 and st.pstdev([a for a, _ in pr]) and st.pstdev([b for _, b in pr]):
                rs.append(st.correlation([a for a, _ in pr], [b for _, b in pr]))
    rho = st.mean(rs)
    return rho, 5 / (1 + 4 * rho)

print("# Sleep experiment: result (2026-12-02)\n")
print(f"Tickets answered by all 4 variants: {len(full)}; late sprints 6-10: {len(late)}.\n")
print("| Variant | MAE late | log2 err late | MAE all |\n|---|---|---|---|")
for v in NAME:
    print(f"| {NAME[v]} | {st.mean(mae(r[v]) for r in late.values()):.3f} | "
          f"{st.mean(lg(r[v]) for r in late.values()):.3f} | {st.mean(mae(r[v]) for r in full.values()):.3f} |")
print("\n## Pre-registered comparisons (late sprints, MAE, cluster bootstrap over project x sprint)\n")
res = {}
for a, b in (("S4", "S1"), ("S4", "S4p"), ("S1", "S0")):
    pt, lo, hi, n = diff_ci(late, a, b, mae)
    res[(a, b)] = (pt, lo, hi)
    print(f"- {NAME[a]} - {NAME[b]}: {pt:+.3f} [{lo:+.3f}, {hi:+.3f}], clusters {n}")
go = res[("S4", "S1")][2] < 0 and res[("S4", "S4p")][2] < 0
hurt = res[("S4", "S1")][1] > 0
print(f"\n**Verdict (mechanical):** {'GO' if go else 'NO-GO'}" + (" — sleep hurts (CI above 0)" if hurt else "") + ".\n")
print("## Exploratory\n")
pt, lo, hi, _ = diff_ci(late, "S4", "S1", lg)
print(f"- log2 metric, M2 - M1: {pt:+.3f} [{lo:+.3f}, {hi:+.3f}]")
for v in NAME:
    rho, ne = neff(late, v)
    print(f"- {NAME[v]}: mean error correlation {rho:.2f}, n_eff {ne:.2f} of 5")
for p in PROJECTS:
    sub = {k: v for k, v in late.items() if k[0] == p}
    if sub:
        print(f"- {p}: M1 {st.mean(mae(r['S1']) for r in sub.values()):.2f}, "
              f"M2 {st.mean(mae(r['S4']) for r in sub.values()):.2f}, M3 {st.mean(mae(r['S4p']) for r in sub.values()):.2f}")
print("\nLimitations: M0/M1 reused from an earlier run (time confound); 4 projects, one team seed; "
      "MDE about 0.3 MAE at n=200, so small effects read as NO-GO.")
