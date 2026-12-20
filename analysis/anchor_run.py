# Anchor placement vs free number. Prereg: prereg-anchor-2026-12-07.md. Usage: python3 analysis/anchor_run.py [--dry|--stats]
import json, math, random, re, statistics as st, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "lore-generator")
from lore import tawos
from lore.tawos import _cut, _num
lg = math.log2; R = "lore-generator/runs/"
P = tawos.load_projects("lore-generator/data/tawos")
OUT = Path(R + "anchor-20261207.jsonl")
NEUTRAL = "Ты опытный разработчик и оцениваешь задачи."
PROMPT = """Ты сравниваешь задачу разработки с задачами этого же проекта, которые команда уже оценила.

Вот {n} недавних задач проекта, упорядоченных от меньшей к большей по оценке команды (в story points):

{examples}

Новая задача:
Заголовок: {title}
Описание: {description}

Сколько из этих {n} задач меньше новой задачи по объёму работы? Ответь строго в таком виде:
МЕСТО: <одно целое число от 0 до {n}>
ПОЧЕМУ: <не больше двух предложений>"""
est = lambda r: r["estimate"] if r.get("estimate") and r["estimate"] > 0 else None
S2, S3 = {}, {}
for l in open(R + "confirm-20261205.jsonl"):
    r = json.loads(l)
    if r["kind"] == "task": S2.setdefault(r["id"], None)
    elif r.get("no") == 1: S2[r["task"]] = est(r)
used = {t["id"] for t in tawos.build_tasks(P, 6, 75, 1)} | set(S2)
keys = sorted({i.split(":")[0] for i in used}, key=lambda k: (-len(tawos.eligible(P[k])), k))
rnd = random.Random(3)
for key in keys:
    idx = [i for i in tawos.eligible(P[key]) if f"{key}:{i}" not in used]
    for i in sorted(rnd.sample(idx, 75)): S3[f"{key}:{i}"] = None
for l in open(R + "r4confirm-20261205.jsonl"):
    r = json.loads(l)
    if r.get("variant") == "c1" and r.get("task") in S3: S3[r["task"]] = est(r)

def build(tid):
    k, i = tid.split(":"); i = int(i); it = P[k][i]
    ex = sorted(enumerate([p for p in P[k][:i] if p["sp"]][-8:]), key=lambda e: (e[1]["sp"], e[0]))
    ex = [e for _, e in ex]
    txt = "\n".join(f"{j}. {_cut(e['title'], 40)}\n   {_cut(e['description'], 120)}\n   Оценка команды: {_num(e['sp'])}" for j, e in enumerate(ex, 1))
    return PROMPT.format(n=len(ex), examples=txt, title=_cut(it["title"], 40), description=_cut(it["description"], 300)), [e["sp"] for e in ex]

def from_place(text, L):
    m = re.search(r"МЕСТО:\s*(\d+)", text or "")
    if not m: return None, None
    k = min(int(m.group(1)), len(L))
    return (L[0] if k == 0 else L[-1] if k == len(L) else math.sqrt(L[k - 1] * L[k])), k

T = {**{t: ("seed 2", e) for t, e in S2.items()}, **{t: ("seed 3", e) for t, e in S3.items()}}
if "--stats" in sys.argv:
    A = {json.loads(l)["task"]: json.loads(l) for l in OUT.open()}
    def boot(xs, rounds=10000, seed=1):
        r = random.Random(seed); n = len(xs)
        v = sorted(sum(r.choice(xs) for _ in range(n)) / n for _ in range(rounds))
        return st.mean(xs), v[int(.025 * rounds)], v[int(.975 * rounds) - 1]
    def concord(rows, f, minstep):
        out, by = [], {}
        for t in rows: by.setdefault(t["key"], []).append(t)
        for g in by.values():
            for a in range(len(g)):
                for b in range(a + 1, len(g)):
                    x, y = g[a], g[b]; sc = x["scale"] if x["i"] > y["i"] else y["scale"]
                    step = lambda v: min(range(len(sc)), key=lambda k: abs(lg(sc[k]) - lg(v)))
                    if abs(step(x["real"]) - step(y["real"])) < minstep or x["real"] == y["real"]: continue
                    d = (f(y) - f(x)) * (1 if y["real"] > x["real"] else -1)
                    out.append(1 if d > 0 else .5 if d == 0 else 0)
        return st.mean(out)
    res = {}
    for name in ("seed 3", "seed 2"):
        rows = []; fail = 0; ks = []
        for tid, (g, e) in T.items():
            if g != name: continue
            k, i = tid.split(":"); i = int(i); real = P[k][i]["sp"]; pr = [p for p in P[k][:i] if p["sp"]]; t1 = st.median(p["sp"] for p in pr[-8:])
            _, L = build(tid); a, kk = from_place(A.get(tid, {}).get("text"), L)
            if a is None: fail += 1; a = t1
            else: ks.append(kk)
            rows.append(dict(key=k, i=i, real=real, scale=sorted({p["sp"] for p in pr}), c=e or t1, a=a,
                             ec=abs(lg(e / real)) if e else 2.0, ea=abs(lg(a / real)), et=abs(lg(t1 / real))))
        D, lo, hi = boot([r["ec"] - r["ea"] for r in rows]); res[name] = (D, lo, hi)
        print(f"## {name}: error c1 {st.mean(r['ec'] for r in rows):.3f}, anchor {st.mean(r['ea'] for r in rows):.3f}, T1 {st.mean(r['et'] for r in rows):.3f}; "
              f"D = {D:+.3f} [{lo:+.3f}, {hi:+.3f}]; parse failures {fail}; k=0 {ks.count(0)}, k=8 {ks.count(8)}")
        print(f"   ordering 2+ steps: c1 {concord(rows, lambda t: t['c'], 2):.3f}, anchor {concord(rows, lambda t: t['a'], 2):.3f}; "
              f"any difference: c1 {concord(rows, lambda t: t['c'], 1):.3f}, anchor {concord(rows, lambda t: t['a'], 1):.3f}")
    print(f"H-A: {'GO' if res['seed 3'][0] >= .03 and res['seed 3'][1] > 0 and res['seed 2'][0] > 0 else 'NO-GO'}")
    sys.exit()

done = set()
if OUT.exists():
    for l in OUT.open():
        r = json.loads(l)
        if r.get("text"): done.add(r["task"])
todo = [t for t in T if t not in done]
print(f"tasks {len(T)}, todo {len(todo)}", flush=True)
if "--dry" in sys.argv: print(build(todo[0])[0]); sys.exit()
lock = threading.Lock()
def one(tid):
    d, r = {}, None
    for _ in range(3):
        r = subprocess.run(["claude", "-p", "--system-prompt", NEUTRAL, "--tools", "", "--strict-mcp-config",
                            "--setting-sources", "", "--no-session-persistence", "--model", "sonnet",
                            "--output-format", "json"], input=build(tid)[0], capture_output=True, text=True, timeout=600, cwd="/tmp")
        try:
            d = json.loads(r.stdout)
            if d.get("result"): break
        except Exception:
            d = {}
    with lock, OUT.open("a") as f:
        f.write(json.dumps({"task": tid, "text": d.get("result")}, ensure_ascii=False) + "\n")
    return bool(d.get("result"))
with ThreadPoolExecutor(8) as pool:
    ok = 0
    for i, good in enumerate(pool.map(one, todo), 1):
        ok += good
        if i % 100 == 0: print(f"{i}/{len(todo)} ok {ok}", flush=True)
print(f"DONE ok {ok}/{len(todo)}", flush=True)
