# Full TAWOS run on Sonnet 5.5 via `claude -p` (subscription). Prereg: prereg-sonnet-2026-12-03.md
# Resumable: skips (task, variant, no) already in OUT. Usage: python3 analysis/sonnet_run.py
import json, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "lore-generator")
from lore import evalrun, tawos

OUT = Path("lore-generator/runs/sonnet-20261203.jsonl")
NEUTRAL = "Ты опытный разработчик и оцениваешь задачи."
tasks = tawos.build_tasks(tawos.load_projects("lore-generator/data/tawos"), 6, 75, 1)  # same 450 tasks as DeepSeek
jobs = evalrun.plan_jobs(tasks, "lore-generator/lores", 1)
done = set()
if OUT.exists():
    for l in OUT.open():
        r = json.loads(l)
        if r.get("kind") == "answer" and r.get("text"):
            done.add((r["task"], r["variant"], r["no"]))
else:
    with OUT.open("w") as f:
        for t in tasks:
            f.write(json.dumps({"kind": "task", **t}, ensure_ascii=False) + "\n")
todo = [j for j in jobs if (j["task"], j["variant"], j["no"]) not in done]
print(f"jobs {len(jobs)}, done {len(done)}, todo {len(todo)}", flush=True)
lock = threading.Lock()

def one(j):
    for _ in range(3):
        r = subprocess.run(["claude", "-p", "--system-prompt", j["system"] or NEUTRAL, "--tools", "",
                            "--strict-mcp-config", "--setting-sources", "", "--no-session-persistence",
                            "--model", "sonnet", "--output-format", "json"],
                           input=j["prompt"], capture_output=True, text=True, timeout=300, cwd="/tmp")
        try:
            d = json.loads(r.stdout)
            if d.get("result"):
                break
        except Exception:
            d = {}
    text = d.get("result")
    row = {"kind": "answer", "task": j["task"], "variant": j["variant"], "no": j["no"], "agent": j["agent"],
           "text": text, "estimate": evalrun.parse_estimate(text or ""), "cost_equiv": d.get("total_cost_usd")}
    if not text:
        row["error"] = (r.stderr or r.stdout)[:300]
    with lock, OUT.open("a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return bool(text)

with ThreadPoolExecutor(8) as pool:
    ok = 0
    for i, good in enumerate(pool.map(one, todo), 1):
        ok += good
        if i % 250 == 0:
            print(f"{i}/{len(todo)} ok {ok}", flush=True)
print(f"DONE ok {ok}/{len(todo)}", flush=True)
