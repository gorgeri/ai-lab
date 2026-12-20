# Near-identical pairs: model vs team consistency. Prereg: prereg-pairs-2026-12-07.md
# Usage: python3 analysis/pairs_run.py [--stats|--dry]   (resumable)
import json, math, random, statistics as st, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "lore-generator")
from lore import evalrun, tawos

src = open("analysis/r135.py").read()  # reuse R1's TF-IDF code without running r135 (its confirm_run import is broken)
exec(src.split("def pairs_for(")[0].replace("from confirm_run import fresh_tasks", ""))
OUT = Path("lore-generator/runs/pairs-20261207.jsonl")
NEUTRAL = "Ты опытный разработчик и оцениваешь задачи."

def pairs_with_ids(key, window=500):  # same rule as r135.pairs_for, keeps original indices
    its = [(i, p) for i, p in enumerate(projects[key]) if p["sp"] and p["description"]]
    vs = unit_vecs([words(p["title"] + " " + p["description"]) for _, p in its])
    cand = []
    for a in range(1, len(its)):
        best, bb = -1, None
        for b in range(max(0, a - window), a):
            c = dot(vs[a], vs[b])
            if c > best: best, bb = c, b
        cand.append((best, a, bb))
    used, out = set(), []
    for c, a, b in sorted(cand, reverse=True):
        if a not in used and b not in used and c >= .80:
            used.update((a, b)); out.append((its[a][0], its[b][0]))
    return out

def task(key, i, twin):
    pr = [p for k, p in enumerate(projects[key][:i]) if p["sp"] and k != twin]
    ex = pr[-8:]
    return {"id": f"{key}:{i}", "title": projects[key][i]["title"], "description": projects[key][i]["description"],
            "real": projects[key][i]["sp"], "scale": sorted({p["sp"] for p in pr})[:12], "examples": ex,
            "t1": st.median(p["sp"] for p in ex) if ex else None}

PAIRS, T = [], {}
for key in sorted(projects):
    for i, j in pairs_with_ids(key):
        a, b = task(key, i, j), task(key, j, i)
        if len(a["examples"]) < 3 or len(b["examples"]) < 3: continue
        PAIRS.append((a["id"], b["id"], "study" if key in STUDY else "replication")); T[a["id"]] = a; T[b["id"]] = b

if "--stats" in sys.argv:
    lg = math.log2; E = {}
    for l in OUT.open():
        r = json.loads(l)
        if r.get("estimate") and r["estimate"] > 0: E[r["task"]] = r["estimate"]
    def boot(xs, rounds=10000, seed=1):
        rnd = random.Random(seed); n = len(xs)
        v = sorted(sum(rnd.choice(xs) for _ in range(n)) / n for _ in range(rounds))
        return st.mean(xs), v[int(.025 * rounds)], v[int(.975 * rounds) - 1]
    verdicts = []
    for s in ("study", "replication"):
        P = [(a, b) for a, b, g in PAIRS if g == s]; ok = [(a, b) for a, b in P if a in E and b in E]
        d = [abs(lg(T[a]["real"] / T[b]["real"])) for a, b in ok]
        m = [abs(lg(E[a] / E[b])) for a, b in ok]
        t = [abs(lg(T[a]["t1"] / T[b]["t1"])) for a, b in ok]
        em = [(abs(lg(E[a] / T[a]["real"])) + abs(lg(E[b] / T[b]["real"]))) / 2 for a, b in ok]
        et = [(abs(lg(T[a]["t1"] / T[a]["real"])) + abs(lg(T[b]["t1"] / T[b]["real"]))) / 2 for a, b in ok]
        D, lo, hi = boot([x - y for x, y in zip(d, m)]); A, alo, ahi = boot([x - y for x, y in zip(et, em)])
        v = D >= .05 and lo > 0 and alo > 0; verdicts.append(v)
        print(f"## {s}: pairs {len(P)}, with both answers {len(ok)}")
        print(f"- team d {st.mean(d):.3f}, model m {st.mean(m):.3f}, T1 t {st.mean(t):.3f}; d - m = {D:+.3f} [{lo:+.3f}, {hi:+.3f}]")
        print(f"- error on pair tasks: model {st.mean(em):.3f}, T1 {st.mean(et):.3f}; T1 - model = {A:+.3f} [{alo:+.3f}, {ahi:+.3f}] -> {'PASS' if v else 'FAIL'}")
        print(f"- second-human baseline: twin label as estimate, mean error {st.mean(d):.3f} vs model {st.mean(em):.3f}")
        big = [(a, b) for a, b in ok if abs(lg(T[a]["real"] / T[b]["real"])) >= 1]
        agree = [(a, b) for a, b in big if abs(lg(E[a] / E[b])) <= .5]
        side = [abs(lg(E[a] / T[a]["real"])) < abs(lg(E[a] / T[b]["real"])) for a, b in agree]
        print(f"- audit: pairs with d >= 1: {len(big)}; model agrees with itself (<= 0.5) on {len(agree)}"
              + (f"; sides with the label of the later task in {sum(side) / len(side):.0%}" if side else ""))
    print(f"H-A: {'GO' if all(verdicts) else 'NO-GO'}")
    sys.exit()

jobs = [{"task": t["id"], "prompt": tawos.task_prompt(t)} for t in T.values()]
done = set()
if OUT.exists():
    for l in OUT.open():
        r = json.loads(l)
        if r.get("text"): done.add(r["task"])
todo = [j for j in jobs if j["task"] not in done]
print(f"pairs {len(PAIRS)} (study {sum(g == 'study' for *_, g in PAIRS)}), jobs {len(jobs)}, todo {len(todo)}", flush=True)
if "--dry" in sys.argv: print(jobs[0]["prompt"][:1200]); sys.exit()
lock = threading.Lock()

def one(j):  # same call as r4confirm_run.py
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
    row = {"kind": "answer", "task": j["task"], "variant": "pair", "text": text, "estimate": evalrun.parse_estimate(text or "")}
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
