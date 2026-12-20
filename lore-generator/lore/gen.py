"""Генератор лоров: признаки назначает генератор случайных чисел, текст пишет модель (или шаблон без сети)."""

import csv
import pathlib
import random

from .traits import PLACEBO_CITIES, PLACEBO_EXTRA, PLACEBO_HOBBIES, TRAIT_KEYS, TRAITS

NAMES = [
    "Алексей", "Марина", "Тимур", "Ольга", "Сергей", "Дарья", "Ильдар", "Анна", "Павел", "Ксения",
    "Роман", "Елена", "Артём", "Наталья", "Глеб", "Вера", "Денис", "Полина", "Игорь", "Софья",
]


def assign_traits(n, seed):
    """Для каждого признака раздаёт значения поровну (с точностью ±1), независимо от других признаков."""
    rng = random.Random(seed)
    columns = {}
    for key in TRAIT_KEYS:
        values = list(TRAITS[key]["values"].keys())
        rng.shuffle(values)  # кому достанется «лишний» при неровном делении — тоже случайно
        col = [values[i % len(values)] for i in range(n)]
        rng.shuffle(col)
        columns[key] = col
    rows = []
    for i in range(n):
        row = {"id": f"{i + 1:03d}", "name": rng.choice(NAMES)}
        for key in TRAIT_KEYS:
            row[key] = columns[key][i]
        rows.append(row)
    return rows


def offline_bio(row, role, rng):
    parts = [f"Тебя зовут {row['name']}, ты {role}."]
    body = [TRAITS[k]["values"][row[k]][1] for k in TRAIT_KEYS]
    head, tail = body[:2], body[2:]
    rng.shuffle(tail)
    return " ".join(parts + head + tail)


def offline_placebo(row, rng, target_words):
    city = rng.choice(PLACEBO_CITIES)
    hobby = rng.choice(PLACEBO_HOBBIES)[1]
    extra = PLACEBO_EXTRA[:]
    rng.shuffle(extra)
    text = f"Тебя зовут {row['name']}, ты живёшь в городе {city}. {hobby}"
    for sentence in extra:
        if len(text.split()) >= target_words:
            break
        text += " " + sentence
    return text


BIO_PROMPT = """Напиши биографию вымышленного человека для ролевой подсказки. Весь текст — во втором лице: каждое предложение обращено к этому человеку на «ты» («ты работаешь», «у тебя»), никаких «он» или «она». Начни со слов «Ты — {name},».

Имя: {name}. Профессия: {role}.

В биографии должны быть ясно видны все семь черт:
{traits}

Требования:
- от 170 до 190 слов (не короче 160), связный текст без списков и заголовков;
- каждую черту покажи через конкретную деталь жизни или привычку, а не через ярлык;
- не давай советов, как отвечать на вопросы, и не упоминай, что это подсказка;
- только текст биографии, без вступлений и пояснений."""

PLACEBO_PROMPT = """Напиши описание вымышленного человека. Весь текст — во втором лице, на «ты», никаких «он» или «она». Начни со слов «Ты — {name},».

Имя: {name}. Город: {city}. Увлечение: {hobby}.

Требования:
- от 170 до 190 слов (не короче 160), связный текст без списков и заголовков;
- только про город, дом, увлечение, привычки и быт;
- ни слова о работе, профессии, учёбе, планах и оценках чего-либо;
- только текст, без вступлений и пояснений."""


def _fit(client, prompt, base_no, low=150, high=200, tries=3):
    """Модели считают слова неточно: если текст вне рамки, просим ещё раз и берём самый близкий к ней."""
    best, best_gap = "", None
    for t in range(tries):
        text = client.ask(prompt, answer_no=base_no + 1000 * t)
        n = len(text.split())
        gap = max(low - n, n - high, 0)
        if best_gap is None or gap < best_gap:
            best, best_gap = text, gap
        if gap == 0:
            break
    return best


def llm_bio(row, role, client):
    traits = "\n".join(f"- {TRAITS[k]['title']}: {TRAITS[k]['values'][row[k]][0]}" for k in TRAIT_KEYS)
    return _fit(client, BIO_PROMPT.format(name=row["name"], role=role, traits=traits), int(row["id"]))


def llm_placebo(row, rng, client):
    city = rng.choice(PLACEBO_CITIES)
    hobby = rng.choice(PLACEBO_HOBBIES)[0]
    return _fit(client, PLACEBO_PROMPT.format(name=row["name"], city=city, hobby=hobby), int(row["id"]))


LORE_FILE = """---
id: {id}
role: {role}
kind: {kind}
{trait_lines}
---

{text}
"""


def write_lore(path, row, role, kind, text):
    if kind == "lore":
        trait_lines = "\n".join(f"{k}: {row[k]}" for k in TRAIT_KEYS)
    else:
        trait_lines = "note: пустышка, признаки не использованы"
    path.write_text(
        LORE_FILE.format(id=row["id"], role=role, kind=kind, trait_lines=trait_lines, text=text.strip()),
        encoding="utf-8",
    )


def read_lore(path):
    """Возвращает (метаданные, текст) из файла лора."""
    raw = pathlib.Path(path).read_text(encoding="utf-8")
    meta, text = {}, raw
    if raw.startswith("---"):
        _, head, text = raw.split("---", 2)
        for line in head.strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
    return meta, text.strip()


def make(n, role, seed, out_dir, client=None, placebo=True, log=print):
    """Создаёт n лоров (и n пустышек) в out_dir. client=None — режим без сети."""
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rows = assign_traits(n, seed)
    rng = random.Random(seed * 1000003 + 7)
    mode = "llm" if client else "offline"
    for row in rows:
        bio = llm_bio(row, role, client) if client else offline_bio(row, role, rng)
        write_lore(out / f"lore_{row['id']}.md", row, role, "lore", bio)
        row["words"] = len(bio.split())
        if placebo:
            ptext = llm_placebo(row, rng, client) if client else offline_placebo(row, rng, row["words"])
            write_lore(out / f"placebo_{row['id']}.md", row, role, "placebo", ptext)
            row["placebo_words"] = len(ptext.split())
        log(f"  лор {row['id']} готов ({row['words']} слов)")
    fields = ["id", "name"] + TRAIT_KEYS + ["words"] + (["placebo_words"] if placebo else [])
    with open(out / "index.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    (out / "meta.txt").write_text(
        f"n={n}\nrole={role}\nseed={seed}\nmode={mode}\nmodel={client.model if client else '-'}\n", encoding="utf-8"
    )
    return rows
