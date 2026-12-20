# Prompt language, temperature and top-p check. Preregs: analysis/prereg-lang-temp-2026-12-08.md, prereg-topp-2026-12-08.md
# Usage: python3 analysis/langtemp_run.py [--dry|--stats]
import json, math, os, random, re, statistics as st, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
os.chdir("lore-generator"); sys.path.insert(0, ".")
from lore import tawos
from lore.client import Client
from lore.evalrun import parse_estimate
lg = math.log2
OUT = Path("runs/langtemp-20261208.jsonl")
P = tawos.load_projects("data/tawos")
ALL = tawos.build_tasks(P, 6, 75, 1)
TASKS = [t for p in sorted({t["id"].split(":")[0] for t in ALL}) for t in [x for x in ALL if x["id"].startswith(p + ":")][:25]]
EN = """You are estimating a software development task in story points, the way the team of this project does it.

The scale the team uses: {scale}.

Here are {n} recent tasks of the same project with the team's estimates:

{examples}

Task to estimate:
Title: {title}
Description: {description}

Answer strictly in this form:
ESTIMATE: <one number>
RANGE: <from>-<to>
WHY: <at most two sentences>"""

def en_prompt(t):
    c, n = tawos._cut, tawos._num
    ex = [f"{j}. {c(e['title'], 40)}\n   {c(e['description'], 120)}\n   Team estimate: {n(e['sp'])}" for j, e in enumerate(t["examples"], 1)]
    return EN.format(scale=", ".join(n(s) for s in t["scale"]), n=len(t["examples"]), examples="\n".join(ex),
                     title=c(t["title"], 40), description=c(t["description"], 300))

def parse_en(text):
    m = re.search(r"ESTIMATE\s*:\s*\**\s*(\d+(?:[.,]\d+)?)", text or "", re.I)
    v = float(m.group(1).replace(",", ".")) if m else parse_estimate(text)
    return v if v and v > 0 else None

ARMS = {"RU-T1.0": (tawos.task_prompt, 1.0, parse_estimate), "EN-T1.0": (en_prompt, 1.0, parse_en),
        "RU-T0.3": (tawos.task_prompt, 0.3, parse_estimate), "RU-T1.5": (tawos.task_prompt, 1.5, parse_estimate),
        "RU-T1.0-P0.5": (tawos.task_prompt, 1.0, parse_estimate, 0.5), "RU-T1.0-P0.9": (tawos.task_prompt, 1.0, parse_estimate, 0.9)}

if "--stats" in sys.argv:
    real = {t["id"]: t["real"] for t in TASKS}; ids = list(real); z = [lg(real[i]) for i in ids]
    A = {}
    for l in OUT.open():
        r = json.loads(l)
        if r["estimate"]: A.setdefault(r["arm"], {}).setdefault(r["task"], {})[r["no"]] = r["estimate"]
    def pearson(x, y):
        mx, my = st.mean(x), st.mean(y)
        return sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
    def resid(x, zz):
        mx, mz = st.mean(x), st.mean(zz); b = sum((a - mx) * (c - mz) for a, c in zip(x, zz)) / sum((c - mz) ** 2 for c in zz)
        return [a - mx - b * (c - mz) for a, c in zip(x, zz)]
    def medE(arm, i):
        v = list(A.get(arm, {}).get(i, {}).values())
        return abs(lg(st.median(v) / real[i])) if v else 2.0
    res = {}
    print("| arm | answered | mean rho | partial rho | diversity share | median-of-5 abs err |"); print("|---|---|---|---|---|---|")
    for arm in ARMS:
        full = [i for i in ids if len(A.get(arm, {}).get(i, {})) == 5]; zz = [lg(real[i]) for i in full]
        E = {i: [lg(A[arm][i][k] / real[i]) for k in range(1, 6)] for i in full}
        rs, ps = [], []
        for a in range(5):
            for b in range(a + 1, 5):
                x = [E[i][a] for i in full]; y = [E[i][b] for i in full]
                rs.append(pearson(x, y)); ps.append(pearson(resid(x, zz), resid(y, zz)))
        ind = st.mean(e * e for i in full for e in E[i]); div = st.mean(st.pvariance(E[i]) for i in full)
        res[arm] = (st.mean(ps), st.mean(medE(arm, i) for i in ids))
        print(f"| {arm} | {sum(len(A.get(arm, {}).get(i, {})) for i in ids)}/750 | {st.mean(rs):.3f} | {st.mean(ps):.3f} | {div / ind:.1%} | {res[arm][1]:.3f} |")
    def boot(a, b):
        d = [medE(a, i) - medE(b, i) for i in ids]; rnd = random.Random(1)
        bs = sorted(st.mean(rnd.choice(d) for _ in d) for _ in range(10000)); return st.mean(d), bs[250], bs[9749]
    D, lo, hi = boot("EN-T1.0", "RU-T1.0"); dp = res["EN-T1.0"][0] - res["RU-T1.0"][0]
    print(f"EN - RU error {D:+.3f} [{lo:+.3f}, {hi:+.3f}]; partial rho diff {dp:+.3f}")
    print("H-L:", "prompt language matters" if abs(dp) >= .10 or (abs(D) >= .03 and (lo > 0 or hi < 0)) else "no material language effect")
    D2, lo2, hi2 = boot("RU-T1.5", "RU-T1.0")
    print(f"T1.5 - T1.0 error {D2:+.3f} [{lo2:+.3f}, {hi2:+.3f}]; partial rho T1.5 {res['RU-T1.5'][0]:.3f}")
    print("H-T:", "GO" if res["RU-T1.5"][0] < .661 and not (D2 >= .03 and lo2 > 0) else "NO-GO")
    hp = False
    for arm in ("RU-T1.0-P0.5", "RU-T1.0-P0.9"):
        D3, lo3, hi3 = boot(arm, "RU-T1.0"); print(f"{arm} - RU-T1.0 error {D3:+.3f} [{lo3:+.3f}, {hi3:+.3f}]; partial rho {res[arm][0]:.3f}")
        hp |= res[arm][0] < .661 and not (D3 >= .03 and lo3 > 0)
    print("H-P:", "GO" if hp else "NO-GO")
    sys.exit()

done = set()
if OUT.exists():
    for l in OUT.open():
        r = json.loads(l); done.add((r["arm"], r["task"], r["no"]))
jobs = [(a, t, k) for a in ARMS for t in TASKS for k in range(1, 6) if (a, t["id"], k) not in done]
print(f"tasks {len(TASKS)}, jobs {len(jobs)}", flush=True)
if "--dry" in sys.argv: print(en_prompt(TASKS[0])[-500:]); sys.exit()
C = Client(budget=1.0, cache_dir=".cache"); lock = threading.Lock()
def one(job):
    a, t, k = job; mk, temp, parse, *tp = ARMS[a]
    try: text = C.ask(mk(t), system=None, answer_no=k, temperature=temp, max_tokens=250, top_p=tp[0] if tp else None)
    except Exception as e: text = None; print(f"ERR {a} {t['id']} {k}: {type(e).__name__} {str(e)[:100]}", flush=True)
    with lock, OUT.open("a") as f:
        f.write(json.dumps({"arm": a, "task": t["id"], "no": k, "text": text, "estimate": parse(text) if text else None}, ensure_ascii=False) + "\n")
with ThreadPoolExecutor(16) as ex: list(ex.map(one, jobs))
print(f"done; cache hits {C.cache_hits}", flush=True)
