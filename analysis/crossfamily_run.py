# Cross-family error correlation. Prereg: prereg-crossfamily-2026-12-08.md. Usage: python3 analysis/crossfamily_run.py [--dry|--stats]
import json, math, os, random, statistics as st, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
os.chdir("lore-generator"); sys.path.insert(0, ".")
from lore import tawos
from lore.client import Client
from lore.evalrun import parse_estimate
lg = math.log2
NEW = ["openai/gpt-6.1-terra", "google/gemini-3.8-flash", "meta-llama/llama-4-maverick", "mistralai/mistral-large-2512", "qwen/qwen3-coder"]
OUT = Path("runs/crossfamily-20261208.jsonl")
P = tawos.load_projects("data/tawos")
TASKS = tawos.build_tasks(P, 6, 75, 1)
REAL = {t["id"]: t["real"] if "real" in t else None for t in TASKS}
def old(path, variant):
    d = {}
    for l in open(path):
        r = json.loads(l)
        if r.get("kind") == "task": REAL[r["id"]] = REAL.get(r["id"]) or r.get("real")
        elif r.get("variant") == variant and r.get("no") == 1: d[r["task"]] = r.get("estimate")
    return d
A = {"deepseek-v4.1-flash": old("runs/eval-20261202-180921.jsonl", "B"), "claude-sonnet-5.5": old("runs/sonnet-20261203.jsonl", "B")}

if "--stats" in sys.argv:
    for l in OUT.open():
        r = json.loads(l); A.setdefault(r["model"].split("/")[1], {})[r["task"]] = r["estimate"]
    ids = [t["id"] for t in TASKS]; names = list(A); new = [m.split("/")[1] for m in NEW]
    ok = lambda e: e is not None and e > 0
    s = {m: {t: lg(A[m][t] / REAL[t]) for t in ids if ok(A[m].get(t))} for m in names}
    err = lambda m, t: abs(s[m][t]) if t in s[m] else 2.0
    def rho(a, b):
        c = [t for t in ids if t in s[a] and t in s[b]]; x = [s[a][t] for t in c]; y = [s[b][t] for t in c]
        mx, my = st.mean(x), st.mean(y)
        return sum((u - mx) * (v - my) for u, v in zip(x, y)) / math.sqrt(sum((u - mx) ** 2 for u in x) * sum((v - my) ** 2 for v in y))
    print("## errors (missing = 2.0), answered share")
    for m in names: print(f"   {m:28s} {st.mean(err(m, t) for t in ids):.3f}  {len(s[m])}/{len(ids)}")
    R = {(a, b): rho(a, b) for i, a in enumerate(names) for b in names[i + 1:]}
    print("## rho matrix"); 
    for (a, b), v in R.items(): print(f"   {a:28s} {b:28s} {v:.3f}")
    xr = [v for (a, b), v in R.items() if a in new or b in new]; mr = st.mean(R.values()); k = len(names)
    print(f"mean rho, pairs with a new model: {st.mean(xr):.3f}; all pairs: {mr:.3f}; n_eff(k={k}) = {k / (1 + (k - 1) * mr):.2f}")
    print(f"mean rho among new models only: {st.mean(v for (a, b), v in R.items() if a in new and b in new):.3f}; "
          f"DeepSeek-Sonnet: {R[(names[0], names[1])]:.3f}")
    def med_err(group, t):
        v = [A[m][t] for m in group if ok(A[m].get(t))]
        return abs(lg(st.median(v) / REAL[t])) if v else 2.0
    d = [err("claude-sonnet-5.5", t) - med_err(names, t) for t in ids]
    r_ = random.Random(1); n = len(d); bs = sorted(sum(r_.choice(d) for _ in range(n)) / n for _ in range(10000))
    D, lo, hi = st.mean(d), bs[250], bs[9749]
    print(f"7-family median error {st.mean(med_err(names, t) for t in ids):.3f}; 5 new only {st.mean(med_err(new, t) for t in ids):.3f}; "
          f"Sonnet {st.mean(err('claude-sonnet-5.5', t) for t in ids):.3f}; D = {D:+.3f} [{lo:+.3f}, {hi:+.3f}]")
    print(f"H-X1: {'GO' if st.mean(xr) < .75 else 'NO-GO'}; H-X2: {'GO' if D >= .03 and lo > 0 else 'NO-GO'}")
    sys.exit()

done = set()
if OUT.exists():
    for l in OUT.open():
        r = json.loads(l)
        if r.get("text"): done.add((r["model"], r["task"]))
jobs = [(m, t) for m in NEW for t in TASKS if (m, t["id"]) not in done]
print(f"jobs {len(jobs)}", flush=True)
if "--dry" in sys.argv: print(tawos.task_prompt(TASKS[0])[-400:]); sys.exit()
C = {m: Client(model=m, budget=8.0 / len(NEW), cache_dir=".cache") for m in NEW}
# gemini-3.8-flash rejects disabled reasoning (HTTP 400): allow low-effort reasoning and a larger token limit
C["google/gemini-3.8-flash"].reasoning = {"effort": "low"}
lock = threading.Lock()
def one(job):
    m, t = job
    try: text = C[m].ask(tawos.task_prompt(t), system=None, answer_no=1, max_tokens=4000 if "gemini" in m else 1500)
    except Exception as e: text = None; print(f"ERR {m} {t['id']}: {type(e).__name__} {str(e)[:120]}", flush=True)
    with lock, OUT.open("a") as f:
        f.write(json.dumps({"model": m, "task": t["id"], "text": text, "estimate": parse_estimate(text)}, ensure_ascii=False) + "\n")
with ThreadPoolExecutor(8) as pool: list(pool.map(one, jobs))
print("DONE spent " + ", ".join(f"{m.split('/')[1]} {C[m].spent:.2f}$" for m in NEW), flush=True)
