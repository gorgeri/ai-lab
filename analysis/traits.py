# Which lore trait hurts? Per-answer analysis of a lore-generator eval run.
# Paired design: the same agent id answers the same task once with its lore (Л) and
# once with its length-matched placebo (П). Difference Л − П isolates the lore content.
# Usage: python3 traits.py <eval.jsonl> <lores/index.csv>
import csv, json, math, random, sys, statistics as st
from collections import defaultdict

rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
real = {r["id"]: r["real"] for r in rows if r["kind"] == "task"}
ans = {(r["task"], r["variant"], r["agent"]): r["estimate"] for r in rows if r["kind"] == "answer"}
idx = {r["id"]: r for r in csv.DictReader(open(sys.argv[2], encoding="utf-8"))}
TRAITS = ["style", "experience", "burned", "conscientiousness", "anxiety", "diet", "stance"]

def lg(x, t):  # signed log2 bias; positive = overestimate
    return math.log2(x / t) if x and x > 0 else None

pairs = []  # (task, agent, bias_lore, bias_placebo)
for (task, v, agent), est in ans.items():
    if v != "Л":
        continue
    bl, bp = lg(est, real[task]), lg(ans.get((task, "П", agent)), real[task])
    if bl is not None and bp is not None:
        pairs.append((task, agent, bl, bp))
b_bias = [lg(e, real[t]) for (t, v, _), e in ans.items() if v == "B" and lg(e, real[t]) is not None]
print(f"answers paired: {len(pairs)}; B mean bias {st.mean(b_bias):+.3f}, B mean |err| {st.mean(map(abs, b_bias)):.3f}\n")

def ci(items, f, rounds=2000, seed=1):  # bootstrap over tasks (cluster), 95%
    by = defaultdict(list)
    for p in items:
        by[p[0]].append(p)
    tasks, rng, vals = list(by), random.Random(seed), []
    for _ in range(rounds):
        s = [p for t in rng.choices(tasks, k=len(tasks)) for p in by[t]]
        vals.append(f(s))
    vals.sort()
    return vals[int(.025 * rounds)], vals[int(.975 * rounds)]

bias_d = lambda s: st.mean(p[2] - p[3] for p in s)            # lore shift vs placebo
err_d = lambda s: st.mean(abs(p[2]) - abs(p[3]) for p in s)   # lore |err| minus placebo |err|
print("trait=value          n   bias Л   bias П   shift Л−П [95%]          |err| Л−П [95%]")
for tr in TRAITS:
    for val in sorted({idx[a][tr] for a in idx}):
        s = [p for p in pairs if idx[p[1]][tr] == val]
        lo, hi = ci(s, bias_d); elo, ehi = ci(s, err_d)
        print(f"{tr+'='+val:20}{len(s):5} {st.mean(p[2] for p in s):+7.3f}  {st.mean(p[3] for p in s):+7.3f}  "
              f"{bias_d(s):+.3f} [{lo:+.3f},{hi:+.3f}]   {err_d(s):+.3f} [{elo:+.3f},{ehi:+.3f}]")
    print()
lo, hi = ci(pairs, err_d)
print(f"ALL: |err| Л−П {err_d(pairs):+.3f} [{lo:+.3f},{hi:+.3f}]  (no correction for 7 traits x levels: exploratory)")
