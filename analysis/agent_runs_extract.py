# Build the agent-cost dataset from David's own Claude Code subagent runs (one run = one task prompt + measured cost).
# Reads ~/.claude/projects/*/*/subagents/*.jsonl, writes data-raw/agent-runs.jsonl (local only: prompts are private).
# Usage: python3 -I analysis/agent_runs_extract.py
import glob, json, os, hashlib
from datetime import datetime

def ts(s): return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()

def text_of(content):
    if isinstance(content, str): return content
    return "\n".join(c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text")

out, skipped = [], 0
for f in glob.glob(os.path.expanduser("~/.claude/projects/*/*/subagents/**/*.jsonl"), recursive=True):
    prompt, model, t0, t1 = None, None, None, None
    turns = tools = tool_err = out_tok = in_tok = 0
    try:
        for line in open(f, encoding="utf-8", errors="replace"):
            try: d = json.loads(line)
            except ValueError: continue
            t = d.get("timestamp")
            if t: t0 = t0 or ts(t); t1 = ts(t)
            m = d.get("message") or {}
            if d.get("type") == "user":
                c = m.get("content")
                if not turns: prompt = ((prompt or "") + "\n" + text_of(c)).strip()  # workflow runs: wrapper, then the task
                if isinstance(c, list):
                    tool_err += sum(1 for x in c if isinstance(x, dict) and x.get("type") == "tool_result" and x.get("is_error"))
            elif d.get("type") == "assistant":
                turns += 1; model = model or m.get("model")
                u = m.get("usage") or {}
                out_tok += u.get("output_tokens", 0)
                in_tok += u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
                tools += sum(1 for x in m.get("content") or [] if isinstance(x, dict) and x.get("type") == "tool_use")
    except OSError:
        skipped += 1; continue
    if not prompt or not turns: skipped += 1; continue
    meta = f.replace(".jsonl", ".meta.json")
    agent_type = json.load(open(meta)).get("agentType") if os.path.exists(meta) else None
    out.append({"file": f, "project": f.split("/projects/")[1].split("/")[0], "agent_type": agent_type, "model": model,
                "prompt": prompt, "prompt_chars": len(prompt), "prompt_hash": hashlib.sha1(prompt.encode()).hexdigest()[:12],
                "turns": turns, "tool_calls": tools, "tool_errors": tool_err, "output_tokens": out_tok,
                "input_tokens_total": in_tok, "wall_s": round((t1 or 0) - (t0 or 0), 1), "start": t0})
os.makedirs("data-raw", exist_ok=True)
with open("data-raw/agent-runs.jsonl", "w") as fo:
    for r in sorted(out, key=lambda r: r["start"] or 0): fo.write(json.dumps(r, ensure_ascii=False) + "\n")
print(f"runs {len(out)}, skipped {skipped}")
