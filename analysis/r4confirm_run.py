# Blind confirmation of R4 on a third sample. Prereg: prereg-r4-confirm-seed3-2026-12-05.md
# Usage: python3 analysis/r4confirm_run.py [--stats]   (resumable)
import json, math, random, statistics as st, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "lore-generator"); sys.path.insert(0, "analysis")
from lore import evalrun, tawos
from confirm_run import fresh_tasks

OUT = Path("lore-generator/runs/r4confirm-20261205.jsonl")
NEUTRAL = "Ты опытный разработчик и оцениваешь задачи."
P = tawos.load_projects("lore-generator/data/tawos")
used = {t["id"] for t in tawos.build_tasks(P, 6, 75, 1)} | {t["id"] for t in fresh_tasks(P)}
keys = sorted({i.split(":")[0] for i in used}, key=lambda k: (-len(tawos.eligible(P[k])), k))
rng, tasks = random.Random(3), []
for key in keys:
    idx = [i for i in tawos.eligible(P[key]) if f"{key}:{i}" not in used]
    for i in sorted(rng.sample(idx, 75)):
        pr = [p for p in P[key][:i] if p["sp"]]
        tasks.append({"id": f"{key}:{i}", "title": P[key][i]["title"], "description": P[key][i]["description"],
                      "real": P[key][i]["sp"], "scale": sorted({p["sp"] for p in pr})[:12], "pr": pr})
assert len(tasks) == 450 and not ({t["id"] for t in tasks} & used)

if "--stats" in sys.argv:
    lg = math.log2; A = {}
    for l in OUT.open():
        r = json.loads(l)
        if r.get("text"): A.setdefault(r["task"], {})[r["variant"]] = r.get("estimate")
    T = {t["id"]: t for t in tasks}; ids = list(T)
    err = lambda e, t: abs(lg(e / T[t]["real"])) if e and e > 0 else 2.0
    E = {v: {t: err(A.get(t, {}).get(v), t) for t in ids} for v in ("c1", "k16")}
    for n in (8, 16): E[f"T{n}"] = {t: err(st.median(p["sp"] for p in T[t]["pr"][-n:]), t) for t in ids}
    def boot(a, b, rounds=10000, seed=1):
        rnd = random.Random(seed); d = [a[t] - b[t] for t in ids]; n = len(d)
        ms = sorted(sum(rnd.choice(d) for _ in range(n)) / n for _ in range(rounds))
        return st.mean(d), ms[int(.025 * rounds)], ms[int(.975 * rounds) - 1]
    print("parsed: " + ", ".join(f"{v} {sum(1 for t in ids if A.get(t, {}).get(v))}/450" for v in ("c1", "k16")))
    print("| condition | mean error |\n|---|---|\n" + "\n".join(f"| {k} | {st.mean(v.values()):.3f} |" for k, v in E.items()))
    m, lo, hi = boot(E["c1"], E["k16"])
    print(f"c1 - k16 = {m:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {'GO' if m >= .02 and lo > 0 else 'NO-GO'}")
    m, lo, hi = boot(E["T16"], E["k16"]); print(f"secondary: T16 - k16 = {m:+.3f} [{lo:+.3f}, {hi:+.3f}]")
    sys.exit()

jobs = [{"task": t["id"], "variant": v, "prompt": tawos.task_prompt({**t, "examples": t["pr"][-n:]})} for t in tasks for v, n in (("c1", 8), ("k16", 16))]
done = set()
if OUT.exists():
    for l in OUT.open():
        r = json.loads(l)
        if r.get("text"): done.add((r["task"], r["variant"]))
todo = [j for j in jobs if (j["task"], j["variant"]) not in done]
print(f"jobs {len(jobs)}, done {len(done)}, todo {len(todo)}", flush=True)
lock = threading.Lock()

def one(j):
    d, r = {}, None
    for _ in range(3):
        r = subprocess.run(["claude", "-p", "--system-prompt", NEUTRAL, "--tools", "", "--strict-mcp-config",
                            "--setting-sources", "", "--no-session-persistence", "--model", "sonnet",
                            "--output-format", "json"], input=j["prompt"], capture_output=True, text=True,
                           timeout=600, cwd="/tmp")
        try:
            d = json.loads(r.stdout)
            if d.get("result"): break
        except Exception:
            d = {}
    text = d.get("result")
    row = {"kind": "answer", "task": j["task"], "variant": j["variant"], "text": text, "estimate": evalrun.parse_estimate(text or "")}
    if not text: row["error"] = ((r.stderr or r.stdout) if r else "")[:300]
    with lock, OUT.open("a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return bool(text)

with ThreadPoolExecutor(8) as pool:
    ok = 0
    for i, good in enumerate(pool.map(one, todo), 1):
        ok += good
        if i % 100 == 0: print(f"{i}/{len(todo)} ok {ok}", flush=True)
print(f"DONE ok {ok}/{len(todo)}", flush=True)
