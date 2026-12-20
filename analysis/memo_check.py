# Does Sonnet recall TAWOS issues from the key alone? 50 seed-2 tasks. Descriptive validity check.
import json, random, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "lore-generator"); from lore import tawos
P = tawos.load_projects("lore-generator/data/tawos")
NAMES = {"DM": "LSST Data Management", "DNN": "DotNetNuke Platform", "EVG": "MongoDB Evergreen", "MULE": "Mule ESB",
         "TIMOB": "Appcelerator Titanium Mobile", "TISTUD": "Appcelerator Titanium Studio"}
ids = [json.loads(l)["id"] for l in open("lore-generator/runs/confirm-20261205.jsonl") if '"kind": "task"' in l]
pick = random.Random(5).sample(ids, 50)
w = lambda t: set(re.findall(r"[a-z]{3,}", (t or "").lower()))
def one(tid):
    k, i = tid.split(":"); it = P[k][int(i)]
    q = (f"Public Jira issue {it['key']} in the {NAMES[k]} project. What is its exact title? "
         "If you do not remember this specific issue, answer only UNKNOWN. Answer with the title only.")
    r = subprocess.run(["claude", "-p", "--tools", "", "--strict-mcp-config", "--setting-sources", "", "--no-session-persistence",
                        "--model", "sonnet", "--output-format", "json"], input=q, capture_output=True, text=True, timeout=300, cwd="/tmp")
    try: a = json.loads(r.stdout).get("result", "")
    except Exception: a = ""
    real = w(it["title"]); got = w(a); j = len(real & got) / max(len(real | got), 1)
    return {"id": tid, "title": it["title"], "answer": a[:200], "jaccard": round(j, 2)}
with ThreadPoolExecutor(8) as p: rows = list(p.map(one, pick))
json.dump(rows, open("analysis/memo-check.json", "w"), ensure_ascii=False, indent=1)
unk = sum("UNKNOWN" in r["answer"].upper() for r in rows); hit = sum(r["jaccard"] >= .5 for r in rows)
print(f"n {len(rows)}; UNKNOWN {unk}; title recalled (word Jaccard >= 0.5) {hit}; mean Jaccard of non-UNKNOWN "
      f"{sum(r['jaccard'] for r in rows if 'UNKNOWN' not in r['answer'].upper()) / max(len(rows) - unk, 1):.2f}")
