# Round 2: R2 (haiku/opus) and R4 (16/32 examples) on the fresh 450. Prereg: prereg-round2-2026-12-05.md
# Usage: python3 analysis/r24_run.py [--dry | --only opus --limit 20]   (resumable)
import json, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "lore-generator"); sys.path.insert(0, "analysis")
from lore import evalrun, tawos
from confirm_run import fresh_tasks

OUT = Path("lore-generator/runs/round2-20261205.jsonl")
NEUTRAL = "Ты опытный разработчик и оцениваешь задачи."
projects = tawos.load_projects("lore-generator/data/tawos")
tasks = fresh_tasks(projects)

def prior(t):
    key, i = t["id"].split(":"); return [p for p in projects[key][:int(i)] if p["sp"]]

jobs = []
for t in tasks:
    pr = prior(t); assert pr[-8:] == t["examples"], t["id"]
    for v, model, ex in (("haiku", "haiku", t["examples"]), ("opus", "opus", t["examples"]),
                         ("k16", "sonnet", pr[-16:]), ("k32", "sonnet", pr[-32:])):
        jobs.append({"task": t["id"], "variant": v, "model": model, "n_ex": len(ex), "prompt": tawos.task_prompt({**t, "examples": ex})})

done = set()
if OUT.exists():
    for l in OUT.open():
        r = json.loads(l)
        if r.get("text"): done.add((r["task"], r["variant"]))
todo = [j for j in jobs if (j["task"], j["variant"]) not in done]
if "--only" in sys.argv: todo = [j for j in todo if j["variant"] == sys.argv[sys.argv.index("--only") + 1]]
if "--limit" in sys.argv: todo = todo[:int(sys.argv[sys.argv.index("--limit") + 1])]
todo.sort(key=lambda j: j["variant"] == "opus")  # ponytail: opus last, so a limit hit costs the cheap ones least
print(f"jobs {len(jobs)}, done {len(done)}, todo {len(todo)}; k32 examples <32: {sum(1 for j in jobs if j['variant'] == 'k32' and j['n_ex'] < 32)}", flush=True)
if "--dry" in sys.argv:
    j = [j for j in jobs if j["variant"] == "k32"][0]; print(len(j["prompt"].split()), "words in k32 prompt"); sys.exit()
lock = threading.Lock()

def one(j):
    d, r = {}, None
    for _ in range(3):
        r = subprocess.run(["claude", "-p", "--system-prompt", NEUTRAL, "--tools", "", "--strict-mcp-config",
                            "--setting-sources", "", "--no-session-persistence", "--model", j["model"],
                            "--output-format", "json"], input=j["prompt"], capture_output=True, text=True,
                           timeout=600, cwd="/tmp")
        try:
            d = json.loads(r.stdout)
            if d.get("result"): break
        except Exception:
            d = {}
    text = d.get("result")
    row = {"kind": "answer", "task": j["task"], "variant": j["variant"], "n_ex": j["n_ex"], "text": text,
           "estimate": evalrun.parse_estimate(text or ""), "model_id": list((d.get("modelUsage") or {}).keys()),
           "cost_equiv": d.get("total_cost_usd")}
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
