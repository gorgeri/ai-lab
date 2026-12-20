# Condition D: five agents, five different example sets. Prereg: prereg-diverse-examples-2026-12-03.md
# Resumable. Usage: python3 analysis/diverse_run.py [--dry]   (d1 = existing Sonnet B answer no.1, not re-run)
import json, math, random, re, subprocess, sys, threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "lore-generator")
from lore import evalrun, tawos

OUT = Path("lore-generator/runs/diverse-20261203.jsonl")
NEUTRAL = "Ты опытный разработчик и оцениваешь задачи."
N = tawos.N_EXAMPLES

def priors(projects, n_projects=6, per_project=75, seed=1):
    """Same selection as tawos.build_tasks, but keeps the full prior list."""
    rng = random.Random(seed)
    ranked = sorted(projects, key=lambda k: (-len(tawos.eligible(projects[k])), k))
    out = {}
    for key in ranked[:n_projects]:
        issues = projects[key]
        idx = tawos.eligible(issues)
        if len(idx) < per_project:
            continue
        for i in sorted(rng.sample(idx, per_project)):
            out[f"{key}:{i}"] = [p for p in issues[:i] if p["sp"]]
    return out

words = lambda t: re.findall(r"[a-z]{3,}", (t or "").lower())
def tfidf_top(task, prior, k):
    docs = [words(p["title"] + " " + (p["description"] or "")) for p in prior]
    df = Counter(w for d in docs for w in set(d)); n = len(docs)
    vec = lambda ws: {w: c * math.log((n + 1) / (df.get(w, 0) + 1)) for w, c in Counter(ws).items()}
    def cos(a, b):
        num = sum(v * b.get(w, 0) for w, v in a.items())
        den = math.sqrt(sum(v * v for v in a.values()) * sum(v * v for v in b.values())) or 1
        return num / den
    q = vec(words(task["title"] + " " + (task["description"] or "")))
    vs = [vec(d) for d in docs]
    best = sorted(range(n), key=lambda i: -cos(q, vs[i]))[:k]
    return [prior[i] for i in sorted(best)]

def range_cover(prior, k):
    vals = sorted({p["sp"] for p in prior})
    picks = [vals[round(j * (len(vals) - 1) / (k - 1))] for j in range(k)] if len(vals) > 1 else vals * k
    chosen, used = [], set()
    for v in picks:  # most recent unused task with that value
        for i in range(len(prior) - 1, -1, -1):
            if prior[i]["sp"] == v and i not in used:
                used.add(i); chosen.append(i); break
    for i in range(len(prior) - 1, -1, -1):  # fill up with most recent
        if len(chosen) >= k: break
        if i not in used: used.add(i); chosen.append(i)
    return [prior[i] for i in sorted(chosen)]

def random_older(tid, prior, k, salt):
    pool = prior[:-k] if len(prior) >= 2 * k else prior
    rnd = random.Random(f"{tid}:{salt}")
    idx = sorted(rnd.sample(range(len(pool)), min(k, len(pool))))
    return [pool[i] for i in idx]

projects = tawos.load_projects("lore-generator/data/tawos")
tasks = tawos.build_tasks(projects, 6, 75, 1)
P = priors(projects)
assert [t["id"] for t in tasks] == list(P), "task selection mismatch"
for t in tasks:
    assert P[t["id"]][-N:] == t["examples"], t["id"]

jobs = []
for t in tasks:
    pr = P[t["id"]]
    sets = {2: range_cover(pr, N), 3: tfidf_top(t, pr, N), 4: random_older(t["id"], pr, N, 4), 5: random_older(t["id"], pr, N, 5)}
    for no, ex in sets.items():
        jobs.append({"task": t["id"], "no": no, "prompt": tawos.task_prompt({**t, "examples": ex})})

done = set()
if OUT.exists():
    for l in OUT.open():
        r = json.loads(l)
        if r.get("text"): done.add((r["task"], r["no"]))
todo = [j for j in jobs if (j["task"], j["no"]) not in done]
print(f"jobs {len(jobs)}, done {len(done)}, todo {len(todo)}", flush=True)
if "--dry" in sys.argv:
    for no in (2, 3, 4): print(f"--- d{no}\n" + [j for j in jobs if j["no"] == no][0]["prompt"][:900])
    sys.exit()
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
    row = {"kind": "answer", "task": j["task"], "variant": "D", "no": j["no"], "text": text,
           "estimate": evalrun.parse_estimate(text or ""), "cost_equiv": d.get("total_cost_usd")}
    if not text: row["error"] = ((r.stderr or r.stdout) if r else "")[:300]
    with lock, OUT.open("a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return bool(text)

with ThreadPoolExecutor(8) as pool:
    ok = 0
    for i, good in enumerate(pool.map(one, todo), 1):
        ok += good
        if i % 200 == 0: print(f"{i}/{len(todo)} ok {ok}", flush=True)
print(f"DONE ok {ok}/{len(todo)}", flush=True)
