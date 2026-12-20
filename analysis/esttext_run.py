# Old (estimation-time) vs final ticket text. Prereg: prereg-esttext-2026-12-07.md
# Usage: python3 analysis/esttext_run.py [--build|--dry|--stats]   (resumable)
import json, math, random, re, statistics as st, subprocess, sys, threading, collections
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "lore-generator")
from lore import evalrun, tawos

TASKS = Path("lore-generator/runs/esttext-tasks.json")
OUT = Path("lore-generator/runs/esttext-20261207.jsonl")
NEUTRAL = "Ты опытный разработчик и оцениваешь задачи."
STUDY = {"DM", "DNN", "EVG", "MULE", "TIMOB", "TISTUD"}

def clean(t):
    t = re.sub(r"\{(code|noformat|panel)[^}]*\}.*?\{\1\}", " ", t or "", flags=re.S)
    t = re.sub(r"\{[a-z]+(:[^}]*)?\}|\[~[^\]]*\]|[*_]{1,2}(?=\S)|(?<=\S)[*_]{1,2}|^h\d\.\s*", " ", t, flags=re.M)
    return re.sub(r"\s+", " ", t).strip()

def build():
    P = tawos.load_projects("lore-generator/data/tawos")
    I, C, M = {}, collections.defaultdict(list), {}
    for l in open("lore-generator/data/tawos-history.jsonl"):
        r = json.loads(l)
        if r["kind"] == "issue": I[r["Issue_Key"]] = r
        elif r["kind"] == "change": C[r["issue_id"]].append(r)
        else: M = {int(k): v for k, v in r["map"].items()}
    CK = collections.defaultdict(list)
    for iid, v in C.items():
        if iid in M: CK[M[iid]].extend(v)
    pool = {"study": [], "replication": []}; identical = collections.Counter()
    for key, its in P.items():
        for i in tawos.eligible(its):
            k = its[i]["key"]; r = I.get(k)
            if not r: continue
            v = sorted(CK.get(k, []), key=lambda c: str(c["date"]))
            sp = [c for c in v if c["field"] == "Story Points"]
            if sp and not sp[0]["from"]: est, first_sp = sp[0]["date"], sp[0]["to"]
            else: est, first_sp = r["Creation_Date"], (sp[0]["from"] if sp else None)
            d = [c for c in v if c["field"] == "description" and str(c["date"]) > str(est)]
            if not (d and d[0]["from"] and d[-1]["to"]): continue
            old_d, new_d = clean(d[0]["from"]), clean(d[-1]["to"])
            if abs(len(new_d) - len(old_d)) / max(len(new_d), 1) < .2: continue
            s = [c for c in v if c["field"] == "summary" and str(c["date"]) > str(est)]
            old_t, new_t = (s[0]["from"], s[-1]["to"]) if s and s[0]["from"] and s[-1]["to"] else (its[i]["title"],) * 2
            pr = [p for p in its[:i] if p["sp"]]
            base = {"real": its[i]["sp"], "scale": sorted({p["sp"] for p in pr})[:12], "examples": pr[-8:]}
            try: first = float(first_sp) if first_sp else its[i]["sp"]
            except ValueError: first = its[i]["sp"]
            t = {"id": k, "real": its[i]["sp"], "first_sp": first if first > 0 else its[i]["sp"],
                 "change": abs(len(new_d) - len(old_d)) / max(len(new_d), 1),
                 "old": tawos.task_prompt({**base, "title": old_t, "description": old_d}),
                 "final": tawos.task_prompt({**base, "title": new_t, "description": new_d})}
            g = "study" if key in STUDY else "replication"
            if t["old"] == t["final"]: identical[g] += 1; continue
            pool[g].append(t)
    rnd = random.Random(7); out = []
    for g, n in (("study", 400), ("replication", 300)):
        for t in rnd.sample(sorted(pool[g], key=lambda t: t["id"]), min(n, len(pool[g]))): out.append({**t, "group": g})
    TASKS.write_text(json.dumps(out, ensure_ascii=False))
    print(f"pool study {len(pool['study'])}, replication {len(pool['replication'])}; identical prompts dropped {dict(identical)}; sampled {len(out)}")

if "--build" in sys.argv: build(); sys.exit()
T = {t["id"]: t for t in json.loads(TASKS.read_text())}

if "--stats" in sys.argv:
    lg = math.log2; E = collections.defaultdict(dict)
    for l in OUT.open():
        r = json.loads(l); E[r["task"]][r["variant"]] = r["estimate"] if r.get("estimate") and r["estimate"] > 0 else None
    err = lambda e, y: abs(lg(e / y)) if e else 2.0
    def boot(xs, rounds=10000, seed=1):
        rnd = random.Random(seed); n = len(xs)
        v = sorted(sum(rnd.choice(xs) for _ in range(n)) / n for _ in range(rounds))
        return st.mean(xs), v[int(.025 * rounds)], v[int(.975 * rounds) - 1]
    res = {}
    for g in ("study", "replication"):
        ts = [t for t in T.values() if t["group"] == g and set(E[t["id"]]) == {"old", "final"}]
        for lab in ("real", "first_sp"):
            o = [err(E[t["id"]]["old"], t[lab]) for t in ts]; f = [err(E[t["id"]]["final"], t[lab]) for t in ts]
            G, lo, hi = boot([b - a for a, b in zip(o, f)]); res[(g, lab)] = (G, lo, hi)
            print(f"## {g}, label {lab}: n {len(ts)}; error old {st.mean(o):.3f}, final {st.mean(f):.3f}; G = {G:+.3f} [{lo:+.3f}, {hi:+.3f}]")
        for name, a, b in (("20-50%", .2, .5), ("over 50%", .5, 9)):
            sub = [t for t in ts if a <= t["change"] < b]
            if sub: print(f"   change {name}: n {len(sub)}, G {st.mean(err(E[t['id']]['final'], t['real']) - err(E[t['id']]['old'], t['real']) for t in sub):+.3f}")
        ch = [abs(lg(t["real"] / t["first_sp"])) for t in ts]
        print(f"   points changed after estimation: {sum(c > 0 for c in ch) / len(ch):.0%}, mean |log2(final/first)| {st.mean(ch):.3f}")
    G, lo, hi = res[("study", "real")]
    go = G >= .03 and lo > 0 and res[("replication", "real")][0] > 0
    print(f"H-B: {'GO' if go else 'NO-GO'}" + (" (final text helps the model)" if G <= -.03 and hi < 0 else ""))
    sys.exit()

jobs = [{"task": t["id"], "variant": v, "prompt": t[v]} for t in T.values() for v in ("old", "final")]
done = set()
if OUT.exists():
    for l in OUT.open():
        r = json.loads(l)
        if r.get("text"): done.add((r["task"], r["variant"]))
todo = [j for j in jobs if (j["task"], j["variant"]) not in done]
print(f"tasks {len(T)}, jobs {len(jobs)}, todo {len(todo)}", flush=True)
if "--dry" in sys.argv: j = jobs[0]; print(j["prompt"][-900:]); sys.exit()
lock = threading.Lock()

def one(j):  # same call as pairs_run.py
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
