# Score the Sonnet run with the same code as DeepSeek, plus the pre-registered error correlation.
# Usage: python3 analysis/sonnet_stats.py > analysis/sonnet-result.md
import json, math, statistics as st, sys
sys.path.insert(0, "lore-generator")
from lore import evalrun, stats

def load(p):
    tasks, ans = [], {}
    for l in open(p):
        r = json.loads(l)
        if r["kind"] == "task":
            tasks.append(r)
        elif r.get("text"):
            ans[(r["task"], r["variant"], r["no"])] = r  # last answer wins (retries)
    return tasks, list(ans.values())

def rho(tasks, answers, v="B"):
    by = {(a["task"], a["no"]): a["estimate"] for a in answers if a["variant"] == v}
    real = {t["id"]: t["real"] for t in tasks}
    e = lambda x, t: math.log2(x / real[t]) if x and x > 0 else None
    cols = [[e(by.get((t["id"], n)), t["id"]) for t in tasks] for n in range(1, 6)]
    rs = []
    for i in range(5):
        for j in range(i + 1, 5):
            pr = [(a, b) for a, b in zip(cols[i], cols[j]) if a is not None and b is not None]
            rs.append(st.correlation(*zip(*pr)))
    r = st.mean(rs)
    return r, 5 / (1 + 4 * r)

S = load("lore-generator/runs/sonnet-20261203.jsonl")
D = load("lore-generator/runs/eval-20261202-180921.jsonl")
print(f"Answers: Sonnet {len(S[1])}, DeepSeek {len(D[1])}. Parsed Sonnet: {evalrun.parsed_share(S[1])}\n")
print(evalrun.report(*S))
eS, eD = evalrun.score(*S), evalrun.score(*D)
print("\n## Pre-registered: error correlation of the 5 B repeats\n")
for name, (t, a) in (("Sonnet", S), ("DeepSeek", D)):
    r, n = rho(t, a)
    print(f"- {name}: rho {r:.2f}, n_eff {n:.2f} of 5")
print("\n## Secondary: Sonnet vs DeepSeek, same tasks\n")
for v in ("A", "B", "Л"):
    c = stats.compare(eS[v], eD[v], 1, 10000)
    print(f"- {v}: Sonnet {st.mean(eS[v]):.3f} vs DeepSeek {st.mean(eD[v]):.3f}; {c}")
