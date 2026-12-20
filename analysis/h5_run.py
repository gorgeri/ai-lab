# H5 ablations. Prereg: prereg-h5-ablation-2026-12-05.md
# Usage: python3 analysis/h5_run.py [--dry | --stats]   (resumable)
import json, math, random, statistics as st, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "lore-generator")
from lore import evalrun, tawos

OUT = Path("lore-generator/runs/h5-20261205.jsonl")
NEUTRAL = "Ты опытный разработчик и оцениваешь задачи."
tasks = tawos.build_tasks(tawos.load_projects("lore-generator/data/tawos"), 6, 75, 1)

def derange(tid, labels):
    """Seeded shuffle that changes as many positions as possible (repeated values may block a full derangement)."""
    if len(set(labels)) == 1: return labels
    rnd, best = random.Random(f"{tid}:S"), labels
    moved = lambda p: sum(a != b for a, b in zip(p, labels))
    for _ in range(2000):  # ponytail: brute force, 8 labels only
        p = labels[:]; rnd.shuffle(p)
        if moved(p) > moved(best): best = p
        if moved(best) == len(labels): break
    return best

def prompts(t):
    lab = derange(t["id"], [e["sp"] for e in t["examples"]])
    s = {**t, "examples": [{**e, "sp": v} for e, v in zip(t["examples"], lab)]}
    return {"S": tawos.task_prompt(s), "T": tawos.task_prompt({**t, "description": ""})}

if "--stats" in sys.argv:
    lg = math.log2; T = {t["id"]: t for t in tasks}; ids = list(T); A, B = {}, {}
    for l in OUT.open():
        r = json.loads(l)
        if r.get("text"): A.setdefault(r["task"], {})[r["variant"]] = r.get("estimate")
    for l in open("lore-generator/runs/sonnet-20261203.jsonl"):
        r = json.loads(l)
        if r.get("text") and r.get("variant") == "B": B.setdefault(r["task"], {})[r["no"]] = r.get("estimate")
    err = lambda e, t: abs(lg(e / T[t]["real"])) if e and e > 0 else 2.0
    E = {"d1": {t: err(B[t].get(1), t) for t in ids}, "B2": {t: err(B[t].get(2), t) for t in ids},
         "S": {t: err(A.get(t, {}).get("S"), t) for t in ids}, "T": {t: err(A.get(t, {}).get("T"), t) for t in ids}}
    def boot(a, b, rounds=10000, seed=1):
        rnd = random.Random(seed); d = [a[t] - b[t] for t in ids]; n = len(d)
        ms = sorted(sum(rnd.choice(d) for _ in range(n)) / n for _ in range(rounds))
        return st.mean(d), ms[int(.025 * rounds)], ms[int(.975 * rounds) - 1]
    print("parsed: " + ", ".join(f"{v} {sum(1 for t in ids if A.get(t, {}).get(v))}/450" for v in "ST"))
    print("| condition | mean error |\n|---|---|\n" + "\n".join(f"| {k} | {st.mean(v.values()):.3f} |" for k, v in E.items()))
    m, lo, hi = boot(E["S"], E["d1"])
    print(f"S - d1 = {m:+.3f} [{lo:+.3f}, {hi:+.3f}] -> " + ("no reliance on mapping" if hi < .03 else "HARM" if m >= .03 and lo > 0 else "inconclusive"))
    m, lo, hi = boot(E["T"], E["d1"])
    print(f"T - d1 = {m:+.3f} [{lo:+.3f}, {hi:+.3f}] -> " + ("HARM" if m >= .03 and lo > 0 else "description not used" if hi < .03 else "inconclusive"))
    m, lo, hi = boot(E["B2"], E["d1"])
    print(f"placebo B2 - d1 = {m:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {'ok' if abs(m) <= .01 else 'DRIFT'}")
    sys.exit()

jobs = [{"task": t["id"], "variant": v, "prompt": p} for t in tasks for v, p in prompts(t).items()]
done = set()
if OUT.exists():
    for l in OUT.open():
        r = json.loads(l)
        if r.get("text"): done.add((r["task"], r["variant"]))
todo = [j for j in jobs if (j["task"], j["variant"]) not in done]
print(f"jobs {len(jobs)}, done {len(done)}, todo {len(todo)}", flush=True)
if "--dry" in sys.argv:
    print(todo[0]["prompt"][:1500]); print("-----"); print(todo[1]["prompt"][-500:]); sys.exit()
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
    row = {"kind": "answer", "task": j["task"], "variant": j["variant"], "no": 1, "text": text,
           "estimate": evalrun.parse_estimate(text or ""), "cost_equiv": d.get("total_cost_usd")}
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
