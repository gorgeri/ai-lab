"""Проверка на задачах TAWOS: одни и те же задачи решают все варианты, сравнивается ошибка."""

import json
import pathlib
import random
import re
import time
from concurrent.futures import ThreadPoolExecutor

from . import stats, tawos
from .check import load_index
from .gen import read_lore

GROUP = 5

SYSTEM = """{lore}

Отвечай от лица этого человека. Не пересказывай свою биографию."""

VARIANTS = {
    "Т0": "медиана всех прошлых оценок проекта, без модели",
    "Т1": "медиана 8 примеров из подсказки, без модели",
    "A": "один агент без лора",
    "B": "тот же агент спрошен 5 раз",
    "П": "5 агентов с пустышкой",
    "Л": "5 агентов с лором",
}


def parse_estimate(text):
    """Положительное число из строки «ОЦЕНКА: …»; None, если числа нет."""
    m = re.search(r"ОЦЕНКА\s*:\s*\**\s*(-?\d+(?:[.,]\d+)?)", text or "", re.I)
    if not m:  # модель ответила одним числом без подписи
        m = re.match(r"\s*(\d+(?:[.,]\d+)?)\s*$", (text or "").strip().splitlines()[0] if (text or "").strip() else "")
    if not m:
        return None
    v = float(m.group(1).replace(",", "."))
    return v if v > 0 else None


def plan_jobs(tasks, lore_dir, seed):
    """Список вызовов: для каждой задачи 5 ответов без лора, 5 с пустышкой, 5 с лором."""
    rows = load_index(lore_dir)
    if len(rows) < GROUP:
        raise ValueError(f"В папке {lore_dir} меньше {GROUP} лоров")
    d = pathlib.Path(lore_dir)
    if not (d / f"placebo_{rows[0]['id']}.md").exists():
        raise ValueError(f"В папке {lore_dir} нет пустышек: создайте лоры без флага --no-placebo")
    texts = {
        kind: {r["id"]: read_lore(d / f"{kind}_{r['id']}.md")[1] for r in rows} for kind in ("lore", "placebo")
    }
    rng = random.Random(seed)
    jobs = []
    for t in tasks:
        prompt = tawos.task_prompt(t)
        chosen = rng.sample(rows, GROUP)  # одни и те же пять человек для лора и пустышки
        for i in range(1, GROUP + 1):
            jobs.append({"task": t["id"], "variant": "B", "no": i, "agent": "-", "prompt": prompt, "system": None})
        for i, r in enumerate(chosen, 1):
            for variant, kind in (("П", "placebo"), ("Л", "lore")):
                jobs.append(
                    {
                        "task": t["id"],
                        "variant": variant,
                        "no": i,
                        "agent": r["id"],
                        "prompt": prompt,
                        "system": SYSTEM.format(lore=texts[kind][r["id"]]),
                    }
                )
    return jobs


def run_jobs(jobs, client, workers=8, log=print):
    def one(job):
        try:
            text = client.ask(job["prompt"], system=job["system"], answer_no=job["no"], max_tokens=250)
        except Exception as e:  # потолок расходов и сетевые ошибки поднимаем наверх
            return job, None, e
        return job, text, None

    done, failure = [], None
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for n, (job, text, err) in enumerate(pool.map(one, jobs), 1):
            if err is not None:
                failure = failure or err
                continue
            done.append({**{k: job[k] for k in ("task", "variant", "no", "agent")}, "text": text, "estimate": parse_estimate(text)})
            if n % max(50, len(jobs) // 20) == 0 or n == len(jobs):
                log(f"  ответов: {n} из {len(jobs)}; {client.summary()}")
    return done, failure


def score(tasks, answers):
    """Ошибка каждого варианта на каждой задаче, в порядке tasks."""
    by = {}
    for a in answers:
        by.setdefault((a["task"], a["variant"]), []).append(a)
    errs = {v: [] for v in VARIANTS}
    for t in tasks:
        real = t["real"]
        errs["Т0"].append(stats.error(t["t0"], real))
        errs["Т1"].append(stats.error(t["t1"], real))
        if not answers:
            continue
        b = sorted(by.get((t["id"], "B"), []), key=lambda a: a["no"])
        errs["A"].append(stats.error(b[0]["estimate"] if b else None, real))
        for v in ("B", "П", "Л"):
            group = by.get((t["id"], v), [])
            errs[v].append(stats.error(stats.group_estimate([a["estimate"] for a in group]) if group else None, real))
    return errs


def parsed_share(answers):
    out = {}
    for v in ("B", "П", "Л"):
        mine = [a for a in answers if a["variant"] == v]
        if mine:
            out[v] = sum(a["estimate"] is not None for a in mine) / len(mine)
    return out


def spread(answers):
    """Сколько в среднем разных оценок в группе из пяти: показывает, разводит ли лор мнения."""
    out = {}
    for v in ("B", "П", "Л"):
        groups = {}
        for a in answers:
            if a["variant"] == v and a["estimate"] is not None:
                groups.setdefault(a["task"], set()).add(a["estimate"])
        if groups:
            out[v] = sum(len(s) for s in groups.values()) / len(groups)
    return out


def mean(xs):
    return sum(xs) / len(xs)


def report(tasks, answers, client=None, seed=1, rounds=10000):
    errs = score(tasks, answers)
    projects = sorted({t["project"] for t in tasks})
    lines = ["# Проверка на задачах TAWOS", ""]
    lines.append(f"Задач: {len(tasks)} из {len(projects)} проектов ({', '.join(projects)}).")
    lines.append("Ошибка «в разах»: 0 — оценка совпала с оценкой команды, 1 — расходится вдвое, 2 — вчетверо.")
    lines.append("")
    lines.append("| Вариант | Что это | Средняя ошибка |")
    lines.append("|---|---|---|")
    for v, what in VARIANTS.items():
        if errs[v]:
            lines.append(f"| {v} | {what} | {mean(errs[v]):.3f} |")
    if not answers:
        lines += ["", "Режим без сети: посчитаны только расчёты без модели (Т0 и Т1)."]
        return "\n".join(lines)

    cmp = {
        "B–A": stats.compare(errs["B"], errs["A"], seed, rounds),
        "Л–A": stats.compare(errs["Л"], errs["A"], seed, rounds),
        "Л–B": stats.compare(errs["Л"], errs["B"], seed, rounds),
        "Л–П": stats.compare(errs["Л"], errs["П"], seed, rounds),
        "B–Т1": stats.compare(errs["B"], errs["Т1"], seed, rounds),
    }
    need = max(
        (n for n in (stats.needed_tasks(errs["Л"], errs["B"]), stats.needed_tasks(errs["Л"], errs["П"])) if n),
        default=None,
    )
    lines += ["", "## Вывод", ""]
    lines.append("1. " + stats.phrase_group(cmp["B–A"], cmp["Л–A"]))
    lines.append(
        "2. " + stats.phrase_lore(cmp["Л–B"], cmp["Л–П"], mean(errs["Л"]), mean(errs["Т0"]), mean(errs["Т1"]), need)
    )
    lines += ["", "## Сравнения", ""]
    lines.append("Выигрыш — на сколько процентов ошибка первого меньше ошибки второго; в скобках диапазон, где настоящий выигрыш лежит с уверенностью 95%.")
    lines.append("")
    names = {"B–A": "5 повторов против одного агента", "Л–A": "лор против одного агента", "Л–B": "лор против 5 повторов", "Л–П": "лор против пустышки", "B–Т1": "5 повторов против калькулятора Т1"}
    for k, c in cmp.items():
        lines.append(f"- {names[k]}: {stats.fmt(c)}")
    if need:
        lines.append(f"- чтобы уверенно заметить выигрыш в 10%, по этой пробе нужно около {need} задач")

    lines += ["", "## Сторожевые числа", ""]
    share = parsed_share(answers)
    bad = [v for v, s in share.items() if s < 0.97]
    lines.append(
        f"- Ответы разобраны: {', '.join(f'{v} {s:.0%}' for v, s in share.items())} — "
        + ("в порядке" if not bad else "ПЛОХО: меньше 97%, вывод ненадёжен")
    )
    calc = cmp["B–Т1"]
    lines.append(
        "- Модель против калькулятора: "
        + ("в порядке" if mean(errs["B"]) <= mean(errs["Т1"]) else "ВНИМАНИЕ: модель ошибается больше, чем медиана примеров; вопрос про лор тогда мало что значит")
        + f" (B {mean(errs['B']):.3f}, Т1 {mean(errs['Т1']):.3f}; {stats.fmt(calc)})"
    )
    sp = spread(answers)
    lines.append("- Разных оценок в группе из пяти в среднем: " + ", ".join(f"{v} {x:.1f}" for v, x in sp.items()))
    if client:
        lines += ["", client.summary()]
    return "\n".join(lines)


def execute(data_dir, lore_dir, n_projects, per_project, seed, client=None, workers=8, out_dir="runs", log=print):
    """Прогон проверки. Возвращает словарь: tasks, answers, planned, warning, text, path."""
    projects = tawos.load_projects(data_dir)
    tasks = tawos.build_tasks(projects, n_projects, per_project, seed)
    if not tasks:
        raise ValueError("Не удалось отобрать задачи: уменьшите --tasks")
    answers, warning, planned = [], None, len(tasks)
    if client:
        jobs = plan_jobs(tasks, lore_dir, seed)
        log(f"Задач: {len(tasks)}, вызовов модели: {len(jobs)} (потолок расходов {client.budget:.2f} $)")
        answers, failure = run_jobs(jobs, client, workers, log)
        if failure is not None:
            # Прогон оборвался: считаем только задачи, на которые получены все ответы.
            count = {}
            for a in answers:
                count[a["task"]] = count.get(a["task"], 0) + 1
            full = {t for t, n in count.items() if n == 3 * GROUP}
            if len(full) < 10:
                raise failure
            total = len(tasks)
            tasks = [t for t in tasks if t["id"] in full]
            answers = [a for a in answers if a["task"] in full]
            warning = (
                f"ВНИМАНИЕ: прогон оборвался, отчёт посчитан по {len(tasks)} задачам из {total}. "
                f"Причина: {failure} Повторный запуск продолжит с того же места."
            )
    text = report(tasks, answers, client, seed)
    if warning:
        head, rest = text.split("\n", 1)
        text = head + "\n\n" + warning + "\n" + rest
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    (out / f"eval-{stamp}.md").write_text(text + "\n", encoding="utf-8")
    with open(out / f"eval-{stamp}.jsonl", "w", encoding="utf-8") as f:
        for t in tasks:
            f.write(json.dumps({"kind": "task", "id": t["id"], "real": t["real"], "t0": t["t0"], "t1": t["t1"]}, ensure_ascii=False) + "\n")
        for a in answers:
            f.write(json.dumps({"kind": "answer", **a}, ensure_ascii=False) + "\n")
    return {
        "tasks": tasks, "answers": answers, "planned": planned, "warning": warning,
        "text": text, "path": out / f"eval-{stamp}.md", "seed": seed,
    }


def run(*args, **kwargs):
    info = execute(*args, **kwargs)
    return info["text"], info["path"]
