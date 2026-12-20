"""Задать один вопрос группе агентов с разными лорами и свести ответы."""

import pathlib
import random
import re
import statistics

from .check import load_index
from .gen import read_lore

SYSTEM = """{lore}

Отвечай от лица этого человека. Не пересказывай свою биографию."""

QUESTION = """{question}

Ответь коротко, в таком виде:
ОТВЕТ: <одно число без диапазона или одна короткая фраза>
ПОЧЕМУ: <не больше двух предложений>"""

SUMMARY = """Ниже ответы {k} разных людей на один вопрос.

Вопрос: {question}

Ответы:
{answers}

Сведи их в одно короткое summary (до 120 слов): в чём большинство согласно, в чём расходятся и какой итоговый ответ ты бы дал. Не выдумывай того, чего нет в ответах."""


def parse_answer(text):
    m = re.search(r"ОТВЕТ:\s*(.+)", text)
    return m.group(1).strip() if m else text.strip().splitlines()[0] if text.strip() else ""


def parse_number(s):
    m = re.search(r"-?\d+(?:[.,]\d+)?", s)
    return float(m.group(0).replace(",", ".")) if m else None


def ask_group(d, question, k, seed, client, kind="lore", log=print):
    rows = load_index(d)
    rng = random.Random(seed)
    chosen = rng.sample(rows, min(k, len(rows)))
    out = []
    for r in chosen:
        _, lore = read_lore(pathlib.Path(d) / f"{kind}_{r['id']}.md")
        raw = client.ask(QUESTION.format(question=question), system=SYSTEM.format(lore=lore), max_tokens=300)
        ans = parse_answer(raw)
        out.append({"id": r["id"], "name": r["name"], "answer": ans, "raw": raw, "number": parse_number(ans)})
        log(f"  агент {r['id']} ({r['name']}): {ans}")
    return out


def baseline(question, k, client, log=print):
    """Тот же вопрос k раз без лора — для сравнения разброса."""
    out = []
    for i in range(1, k + 1):
        raw = client.ask(QUESTION.format(question=question), answer_no=i, max_tokens=300)
        ans = parse_answer(raw)
        out.append({"id": f"b{i}", "name": "без лора", "answer": ans, "raw": raw, "number": parse_number(ans)})
        log(f"  без лора №{i}: {ans}")
    return out


def numeric_stats(answers):
    nums = [a["number"] for a in answers if a["number"] is not None]
    if len(nums) < max(2, len(answers) // 2 + 1):
        return None
    return {
        "n": len(nums),
        "median": statistics.median(nums),
        "min": min(nums),
        "max": max(nums),
        "distinct": len(set(nums)),
    }


def summarize(question, answers, client):
    body = "\n".join(f"{i + 1}. {a['raw']}" for i, a in enumerate(answers))
    return client.ask(SUMMARY.format(k=len(answers), question=question, answers=body), temperature=0.3, max_tokens=400)
