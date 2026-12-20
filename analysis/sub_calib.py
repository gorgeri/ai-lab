# Subscription calibration: N real TAWOS "B" prompts through `claude -p` (Sonnet 5.5), to measure plan-limit cost.
# Usage: python3 analysis/sub_calib.py 200 > analysis/sub-calib.jsonl
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "lore-generator")
from lore import evalrun, tawos

N = int(sys.argv[1])
tasks = tawos.build_tasks(tawos.load_projects("lore-generator/data/tawos"), 15, 30, 1)
jobs = [j for j in evalrun.plan_jobs(tasks, "lore-generator/lores", 1) if j["variant"] == "B"][:N]
SYS = "Ты опытный разработчик и оцениваешь задачи."  # ponytail: B variant has no system prompt; CLI needs one, keep it neutral

def one(j):
    r = subprocess.run(["claude", "-p", "--system-prompt", SYS, "--tools", "", "--strict-mcp-config",
                        "--setting-sources", "", "--no-session-persistence", "--model", "sonnet",
                        "--output-format", "json"], input=j["prompt"], capture_output=True, text=True,
                       timeout=180, cwd="/tmp")
    try:
        d = json.loads(r.stdout)
        return {"task": j["task"], "no": j["no"], "text": d.get("result"), "cost_equiv": d.get("total_cost_usd"),
                "usage": d.get("usage")}
    except Exception:
        return {"task": j["task"], "no": j["no"], "error": (r.stderr or r.stdout)[:300]}

with ThreadPoolExecutor(8) as pool:
    for row in pool.map(one, jobs):
        print(json.dumps(row, ensure_ascii=False), flush=True)
