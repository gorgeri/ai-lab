# Model story points for David's own agent tasks vs measured agent cost. Prereg: prereg-sp-vs-agentcost-2026-12-07.md
# Usage: python3 analysis/sp_agentcost.py [--stats]   (resumable). Reads data-raw/agent-runs.jsonl, sp-sheet.md, sp-sheet-key.json
import json, math, random, re, statistics as st, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "lore-generator")
from lore import evalrun
OUT = Path("data-raw/agentcost-sp-20261207.jsonl")
NEUTRAL = "Ты опытный разработчик и оцениваешь задачи."
PROMPT = ("Оцени объём задачи для команды ИИ-агентов, которые пишут код и ищут информацию сами.\n"
          "Шкала story points: 1, 2, 3, 5, 8, 13, 21.\n\nЗадача:\n{t}\n\nОтветь строго в таком виде:\nОЦЕНКА: <одно число>")

def body(p):
    ls = [l.strip() for l in p.split("\n") if "Workflow harness" not in l and "carries no user authority" not in l]
    b = re.sub(r"\n{2,}", "\n", "\n".join(ls)).strip()
    return b[:900] + (" …" if len(b) > 900 else "")

R = [json.loads(l) for l in open("data-raw/agent-runs.jsonl")]
real = [r for r in R if not (r["prompt_chars"] < 400 and re.search(r"Read .*(follow|brief)", r["prompt"]))]
seen, U = set(), []
for r in real:
    if r["prompt_hash"] not in seen: seen.add(r["prompt_hash"]); U.append(r)
U = [r for r in U if len(body(r["prompt"])) >= 150 and r["turns"] >= 2]
assert len(U) == 794, len(U)

def spearman(a, b):
    def avg(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0] * len(v); i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
            for k in range(i, j + 1): r[o[k]] = (i + j) / 2
            i = j + 1
        return r
    return st.correlation(avg(a), avg(b))

if "--stats" in sys.argv:
    E = {}
    for l in OUT.open():
        r = json.loads(l)
        if r.get("estimate") and r["estimate"] > 0: E[r["hash"]] = r["estimate"]
    rows = [r for r in U if r["prompt_hash"] in E]
    print(f"model answers {len(rows)}/{len(U)}")
    def boot(xs, ys, rounds=10000, seed=1):
        rnd = random.Random(seed); n = len(xs); v = []
        for _ in range(rounds):
            idx = [rnd.randrange(n) for _ in range(n)]
            v.append(spearman([xs[i] for i in idx], [ys[i] for i in idx]))
        v.sort(); return spearman(xs, ys), v[int(.025 * rounds)], v[int(.975 * rounds) - 1]
    for k in ("output_tokens", "turns", "wall_s"):
        rho, lo, hi = boot([E[r["prompt_hash"]] for r in rows], [math.log2(max(r[k], 1)) for r in rows], 2000)
        print(f"- model points vs log2({k}): Spearman {rho:+.3f} [{lo:+.3f}, {hi:+.3f}] (bootstrap 2,000)")
    rho = spearman([math.log2(r["prompt_chars"]) for r in rows], [math.log2(max(r["output_tokens"], 1)) for r in rows])
    print(f"- no-model baseline, task text length vs log2(output tokens): Spearman {rho:+.3f}")
    key = json.load(open("data-raw/sp-sheet-key.json")); sheet = open("data-raw/sp-sheet.md").read()
    dav = {int(n): float(v) for n, v in re.findall(r"^## (\d+)\n.*?^SP:[ \t]*([\d.]+)", sheet, flags=re.M | re.S)}
    byh = {r["prompt_hash"]: r for r in U}
    if dav:
        pts = [(dav[k["no"]], E.get(k["prompt_hash"]), byh[k["prompt_hash"]]) for k in key if k["no"] in dav]
        rho, lo, hi = boot([p for p, _, _ in pts], [math.log2(max(r["output_tokens"], 1)) for _, _, r in pts])
        m = [(e, r) for _, e, r in pts if e]
        rm = spearman([e for e, _ in m], [math.log2(max(r["output_tokens"], 1)) for _, r in m])
        print(f"## David's points (n {len(pts)}, blank {50 - len(pts)}): Spearman {rho:+.3f} [{lo:+.3f}, {hi:+.3f}]; model on same tasks {rm:+.3f}")
        print(f"H (human points predict agent cost): {'GO' if rho >= .30 and lo > 0 else 'NO-GO'}")
    else:
        print("David's sheet not filled yet")
    sys.exit()

done = set()
if OUT.exists():
    for l in OUT.open():
        r = json.loads(l)
        if r.get("text"): done.add(r["hash"])
todo = [r for r in U if r["prompt_hash"] not in done]
print(f"tasks {len(U)}, todo {len(todo)}", flush=True)
lock = threading.Lock()

def one(r):
    d, p = {}, None
    for _ in range(3):
        p = subprocess.run(["claude", "-p", "--system-prompt", NEUTRAL, "--tools", "", "--strict-mcp-config",
                            "--setting-sources", "", "--no-session-persistence", "--model", "sonnet",
                            "--output-format", "json"], input=PROMPT.format(t=body(r["prompt"])), capture_output=True,
                           text=True, timeout=600, cwd="/tmp")
        try:
            d = json.loads(p.stdout)
            if d.get("result"): break
        except Exception:
            d = {}
    text = d.get("result")
    with lock, OUT.open("a") as f:
        f.write(json.dumps({"hash": r["prompt_hash"], "text": text, "estimate": evalrun.parse_estimate(text or "")}, ensure_ascii=False) + "\n")
    return bool(text)

with ThreadPoolExecutor(8) as pool:
    ok = 0
    for i, good in enumerate(pool.map(one, todo), 1):
        ok += good
        if i % 100 == 0: print(f"{i}/{len(todo)} ok {ok}", flush=True)
print(f"DONE ok {ok}/{len(todo)}", flush=True)
