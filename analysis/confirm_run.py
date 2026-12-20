# RECONSTRUCTED 2026-12-05 21:27 after the original was overwritten by mistake; NOT the code that produced
# lore-generator/runs/confirm-20261205.jsonl (that run used variant "C", no=1 recent / no=3 similar).
# Kept only as a record of the design. It refuses to run so it cannot append to the original data.
import sys; sys.exit("confirm_run.py is a reconstruction; the confirmation run is already done (analysis/confirm-result.md)")
# Confirmation run on fresh tasks. Prereg: prereg-confirm-2026-12-05.md. Resumable.
# Usage: python3 analysis/confirm_run.py [--dry]
import json, random, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "lore-generator"); sys.path.insert(0, "analysis")
from lore import evalrun, tawos
import importlib.util
spec = importlib.util.spec_from_file_location("dr", "analysis/diverse_run.py")
src = open("analysis/diverse_run.py").read().split("projects = tawos.load_projects")[0]
dr = {}; exec(src, dr)  # reuse priors(), tfidf_top() without running diverse_run

OUT = Path("lore-generator/runs/confirm-20261205.jsonl")
NEUTRAL = "Ты опытный разработчик и оцениваешь задачи."
N = tawos.N_EXAMPLES
projects = tawos.load_projects("lore-generator/data/tawos")
old = set(dr["priors"](projects))
ranked = sorted(projects, key=lambda k: (-len(tawos.eligible(projects[k])), k))[:6]
rng = random.Random(2)
tasks = []
for key in ranked:
    issues = projects[key]
    idx = [i for i in tawos.eligible(issues) if f"{key}:{i}" not in old]
    for i in sorted(rng.sample(idx, 75)):
        prior = [p for p in issues[:i] if p["sp"]]
        ex = prior[-N:]
        tasks.append({"id": f"{key}:{i}", "project": key, "title": issues[i]["title"],
                      "description": issues[i]["description"], "real": issues[i]["sp"], "examples": ex,
                      "t1": sorted(p["sp"] for p in ex)[len(ex) // 2] if len(ex) % 2 else
                            (sorted(p["sp"] for p in ex)[len(ex)//2 - 1] + sorted(p["sp"] for p in ex)[len(ex)//2]) / 2,
                      "scale": sorted({p["sp"] for p in prior})[:12], "_prior": prior})
assert len(tasks) == 450 and not ({t["id"] for t in tasks} & old)

jobs = []
for t in tasks:
    for v, ex in (("R", t["examples"]), ("S", dr["tfidf_top"](t, t["_prior"], N))):
        jobs.append({"task": t["id"], "variant": v, "prompt": tawos.task_prompt({**t, "examples": ex})})

if not OUT.exists():
    with OUT.open("w") as f:
        for t in tasks:
            f.write(json.dumps({"kind": "task", **{k: v for k, v in t.items() if k != "_prior"}}, ensure_ascii=False) + "\n")
done = set()
for l in OUT.open():
    r = json.loads(l)
    if r.get("kind") == "answer" and r.get("text"): done.add((r["task"], r["variant"]))
todo = [j for j in jobs if (j["task"], j["variant"]) not in done]
print(f"jobs {len(jobs)}, done {len(done)}, todo {len(todo)}", flush=True)
if "--dry" in sys.argv:
    print(todo[1]["prompt"][:600]); sys.exit()
lock = threading.Lock()

def one(j):
    d, r = {}, None
    for _ in range(3):
        r = subprocess.run(["claude", "-p", "--system-prompt", NEUTRAL, "--tools", "", "--strict-mcp-config",
                            "--setting-sources", "", "--no-session-persistence", "--model", "sonnet",
                            "--output-format", "json"], input=j["prompt"], capture_output=True, text=True,
                           timeout=300, cwd="/tmp")
        try:
            d = json.loads(r.stdout)
            if d.get("result"): break
        except Exception:
            d = {}
    text = d.get("result")
    row = {"kind": "answer", "task": j["task"], "variant": j["variant"], "text": text,
           "estimate": evalrun.parse_estimate(text or ""), "cost_equiv": d.get("total_cost_usd")}
    if not text: row["error"] = ((r.stderr or r.stdout) if r else "")[:300]
    with lock, OUT.open("a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return bool(text)

with ThreadPoolExecutor(8) as pool:
    ok = 0
    for i, good in enumerate(pool.map(one, todo), 1):
        ok += good
        if i % 150 == 0: print(f"{i}/{len(todo)} ok {ok}", flush=True)
print(f"DONE ok {ok}/{len(todo)}", flush=True)
