"""Задачи с настоящими оценками из выборки TAWOS (набор Tawosi, 23 проекта, CSV).

Источник: https://github.com/SOLAR-group/LHC-SE, папка «Tawosi dataset».
В каждом проекте задачи отсортированы по времени создания, поэтому «более ранние
задачи» — это просто предыдущие строки.
"""

import csv
import io
import pathlib
import random
import statistics
import urllib.request
import zipfile

DATA_URL = "https://raw.githubusercontent.com/SOLAR-group/LHC-SE/main/Tawosi%20dataset/Tawosi_Dataset.zip"
DATA_DIR = "data/tawos"
N_EXAMPLES = 8
MIN_HISTORY = 40

csv.field_size_limit(10**9)


def download(data_dir=DATA_DIR, log=print):
    out = pathlib.Path(data_dir)
    out.mkdir(parents=True, exist_ok=True)
    log(f"Скачиваю {DATA_URL} (около 6 МБ)")
    req = urllib.request.Request(DATA_URL, headers={"User-Agent": "lore-generator"})
    with urllib.request.urlopen(req, timeout=300) as r:
        blob = r.read()
    n = 0
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        for name in z.namelist():
            base = pathlib.PurePosixPath(name).name
            # нужны только файлы задач; имя не может увести за пределы папки
            if base.endswith((".csv",)) and "_features" not in base and "-" in base:
                (out / base).write_bytes(z.read(name))
                n += 1
    log(f"Готово: {n} файлов в {out} ({len(blob) / 1e6:.1f} МБ скачано)")
    return n


def _col(row, *names):
    low = {k.lower().strip(): v for k, v in row.items() if k}
    for n in names:
        if n in low and low[n] is not None:
            return low[n]
    return ""


def _sp(value):
    try:
        v = float(str(value).strip())
        return v if v > 0 else None
    except ValueError:
        return None


def load_projects(data_dir=DATA_DIR):
    """Возвращает {ключ проекта: [задачи по порядку создания]}."""
    d = pathlib.Path(data_dir)
    keys = sorted({f.name[: -len("-train.csv")] for f in d.glob("*-train.csv")})
    if not keys:
        raise FileNotFoundError(str(d / "*-train.csv"))
    projects = {}
    for key in keys:
        issues = []
        for split in ("train", "valid", "test"):  # авторы резали по времени именно в этом порядке
            f = d / f"{key}-{split}.csv"
            if not f.exists():
                continue
            with open(f, encoding="utf-8", errors="replace", newline="") as fh:
                for row in csv.DictReader(fh):
                    issues.append(
                        {
                            "key": _col(row, "issuekey", "issue_key", "key"),
                            "title": _col(row, "title").strip(),
                            "description": _col(row, "description_text", "description").strip().strip('"').strip(),  # в наборе текст обёрнут в лишние кавычки
                            "sp": _sp(_col(row, "storypoint", "story_point")),
                        }
                    )
        projects[key] = issues
    return projects


def eligible(issues):
    """Номера задач, которые можно оценивать: есть оценка, описание и достаточно истории."""
    out, with_sp = [], 0
    for i, it in enumerate(issues):
        if it["sp"] and it["description"] and i >= MIN_HISTORY and with_sp >= N_EXAMPLES:
            out.append(i)
        if it["sp"]:
            with_sp += 1
    return out


def build_tasks(projects, n_projects, per_project, seed):
    """Отбирает задачи: n_projects самых больших проектов, по per_project задач из каждого."""
    rng = random.Random(seed)
    ranked = sorted(projects, key=lambda k: (-len(eligible(projects[k])), k))
    tasks = []
    for key in ranked[:n_projects]:
        issues = projects[key]
        idx = eligible(issues)
        if len(idx) < per_project:
            continue
        for i in sorted(rng.sample(idx, per_project)):
            prior = [p for p in issues[:i] if p["sp"]]
            examples = prior[-N_EXAMPLES:]
            tasks.append(
                {
                    "id": f"{key}:{i}",
                    "project": key,
                    "title": issues[i]["title"],
                    "description": issues[i]["description"],
                    "real": issues[i]["sp"],
                    "examples": examples,
                    "t0": statistics.median(p["sp"] for p in prior),
                    "t1": statistics.median(p["sp"] for p in examples),
                    "scale": sorted({p["sp"] for p in prior})[:12],
                }
            )
    return tasks


def _cut(text, words):
    parts = text.split()
    return " ".join(parts[:words]) + (" …" if len(parts) > words else "")


def _num(x):
    return f"{x:g}"


PROMPT = """Ты оцениваешь задачу разработки в story points — так, как это делает команда этого проекта.

Шкала, которой пользуется команда: {scale}.

Вот {n} недавних задач этого же проекта с оценками команды:

{examples}

Задача, которую нужно оценить:
Заголовок: {title}
Описание: {description}

Ответь строго в таком виде:
ОЦЕНКА: <одно число>
ДИАПАЗОН: <от>-<до>
ПОЧЕМУ: <не больше двух предложений>"""


def task_prompt(task):
    """Подсказка одинакова для всех вариантов. Ключ задачи и имя проекта в неё не попадают."""
    ex = []
    for j, e in enumerate(task["examples"], 1):
        ex.append(f"{j}. {_cut(e['title'], 40)}\n   {_cut(e['description'], 120)}\n   Оценка команды: {_num(e['sp'])}")
    return PROMPT.format(
        scale=", ".join(_num(s) for s in task["scale"]),
        n=len(task["examples"]),
        examples="\n".join(ex),
        title=_cut(task["title"], 40),
        description=_cut(task["description"], 300),
    )
