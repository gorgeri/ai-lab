"""Проверки набора лоров. Каждая возвращает (название, прошла ли, пояснение)."""

import csv
import difflib
import json
import pathlib
import re
from collections import Counter

from .gen import read_lore
from .traits import PLACEBO_BANNED, TRAIT_KEYS, TRAITS


def load_index(d):
    with open(pathlib.Path(d) / "index.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_meta(d):
    meta = {}
    p = pathlib.Path(d) / "meta.txt"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                meta[k] = v
    return meta


def check_balance(rows):
    worst = []
    for key in TRAIT_KEYS:
        counts = Counter(r[key] for r in rows)
        full = [counts.get(v, 0) for v in TRAITS[key]["values"]]
        if max(full) - min(full) > 1:
            worst.append(f"{key}: {dict(counts)}")
    ok = not worst
    return "Значения признаков розданы поровну (±1)", ok, "все 7 признаков" if ok else "; ".join(worst)


def check_lengths(d, rows, strict):
    lore_w, plac_w, out_of_range = [], [], 0
    for r in rows:
        _, t = read_lore(pathlib.Path(d) / f"lore_{r['id']}.md")
        n = len(t.split())
        lore_w.append(n)
        if not 150 <= n <= 200:
            out_of_range += 1
        p = pathlib.Path(d) / f"placebo_{r['id']}.md"
        if p.exists():
            plac_w.append(len(read_lore(p)[1].split()))
    avg_l = sum(lore_w) / len(lore_w)
    note = f"средняя длина лора {avg_l:.0f} слов"
    ok = True
    if plac_w:
        avg_p = sum(plac_w) / len(plac_w)
        gap = abs(avg_l - avg_p) / avg_l
        note += f", пустышки {avg_p:.0f} слов, расхождение {gap:.0%}"
        ok = gap <= 0.15
    if strict:
        note += f"; вне 150–200 слов: {out_of_range} из {len(rows)}"
        ok = ok and out_of_range == 0
    else:
        note += " (режим без сети: рамка 150–200 слов не проверяется)"
    return "Длины лора и пустышки близки", ok, note


def check_similarity(d, rows, strict):
    texts = [(r["id"], read_lore(pathlib.Path(d) / f"lore_{r['id']}.md")[1]) for r in rows]
    best, pair = 0.0, None
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            s = difflib.SequenceMatcher(None, texts[i][1], texts[j][1]).ratio()
            if s > best:
                best, pair = s, (texts[i][0], texts[j][0])
    note = f"самая похожая пара {pair}: {best:.2f}" if pair else "меньше двух лоров"
    if not strict:
        return "Лоры не повторяют друг друга", True, note + " (режим без сети: тексты из шаблонов, порог не применяется)"
    return "Лоры не повторяют друг друга (порог 0,8)", best <= 0.8, note


def check_placebo_clean(d, rows):
    hits = []
    for r in rows:
        p = pathlib.Path(d) / f"placebo_{r['id']}.md"
        if not p.exists():
            continue
        low = read_lore(p)[1].lower()
        found = [w for w in PLACEBO_BANNED if w in low]
        if found:
            hits.append(f"{r['id']}: {', '.join(found)}")
    if not any((pathlib.Path(d) / f"placebo_{r['id']}.md").exists() for r in rows):
        return "Пустышки не касаются работы", True, "пустышек нет"
    return "Пустышки не касаются работы", not hits, "чисто" if not hits else "; ".join(hits[:5])


GUESS_PROMPT = """Ниже биография человека. Определи по тексту значение каждой из семи черт.

Биография:
{text}

Варианты:
{options}

Ответь только JSON-объектом вида {{"experience": "...", ...}} с ключами {keys}. Значения бери строго из вариантов."""


def check_recoverable(d, rows, client, limit=None, log=print):
    """Модель по тексту лора угадывает значение каждого признака. Нужна сеть."""
    options = "\n".join(
        f"- {k}: " + "; ".join(f'"{v}" = {desc[0]}' for v, desc in TRAITS[k]["values"].items()) for k in TRAIT_KEYS
    )
    sample = rows[:limit] if limit else rows
    right = Counter()
    total = 0
    for r in sample:
        _, text = read_lore(pathlib.Path(d) / f"lore_{r['id']}.md")
        ans = client.ask(GUESS_PROMPT.format(text=text, options=options, keys=", ".join(TRAIT_KEYS)), temperature=0.0)
        m = re.search(r"\{.*\}", ans, re.S)
        try:
            guess = json.loads(m.group(0)) if m else {}
        except json.JSONDecodeError:
            guess = {}
        total += 1
        for k in TRAIT_KEYS:
            if str(guess.get(k, "")).strip() == r[k]:
                right[k] += 1
        log(f"  лор {r['id']} проверен")
    shares = {k: right[k] / total for k in TRAIT_KEYS}
    ok = all(s >= 0.8 for s in shares.values())
    note = ", ".join(f"{k} {s:.0%}" for k, s in shares.items())
    return "Признаки читаются из текста (не реже 80%)", ok, note


def run_checks(d, client=None, limit=None, log=print):
    rows = load_index(d)
    strict = load_meta(d).get("mode") == "llm"
    results = [
        check_balance(rows),
        check_lengths(d, rows, strict),
        check_similarity(d, rows, strict),
        check_placebo_clean(d, rows),
    ]
    if client:
        results.append(check_recoverable(d, rows, client, limit, log))
    return results
