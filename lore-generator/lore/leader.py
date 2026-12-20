"""Лидер против медианы: один агент читает пять ответов группы и даёт итоговую оценку.

Агентов заново не спрашиваем: ответы берутся из сохранённого прогона (eval-*.jsonl).
Запуск: python -m lore.leader runs/eval-XXXX.jsonl [--budget 2.0]
Предрегистрация: ../analysis/prereg-leader-2026-12-02.md
"""

import argparse
import json
import pathlib
import time
from concurrent.futures import ThreadPoolExecutor

from . import evalrun, stats, tawos
from .client import DEFAULT_MODEL, Client

GROUPS = {"LB": "B", "LL": "Л"}  # лидер -> чью пятёрку читает

LEAD = """{prompt}

Пять коллег уже оценили эту задачу:
{answers}

Ты ведущий команды. Учти их доводы, но реши сам. Последней строкой напиши «ОЦЕНКА: <число>»."""


def lead_prompt(task_prompt, group):
    lines = []
    for i, a in enumerate(sorted(group, key=lambda a: a["no"]), 1):
        est = a["estimate"] if a["estimate"] is not None else "нет числа"
        lines.append(f"{i}. оценка {est}: {' '.join((a['text'] or '').split())[:200]}")
    return LEAD.format(prompt=task_prompt, answers="\n".join(lines))


def plan(tasks, answers):
    by = {}
    for a in answers:
        by.setdefault((a["task"], a["variant"]), []).append(a)
    jobs = []
    for t in tasks:
        p = tawos.task_prompt(t)
        for lead, src in GROUPS.items():
            group = by.get((t["id"], src))
            if group:
                jobs.append({"task": t["id"], "variant": lead, "prompt": lead_prompt(p, group)})
    return jobs


def run(jobs, client, workers=8, log=print):
    def one(job):
        try:
            return job, client.ask(job["prompt"], answer_no=1, max_tokens=300), None
        except Exception as e:
            return job, None, e

    out, failure = [], None
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for n, (job, text, err) in enumerate(pool.map(one, jobs), 1):
            if err:
                failure = failure or err
                continue
            out.append({"task": job["task"], "variant": job["variant"], "text": text, "estimate": evalrun.parse_estimate(text)})
            if n % 100 == 0 or n == len(jobs):
                log(f"  {n}/{len(jobs)}; {client.summary()}")
    return out, failure


def errors(tasks, answers, leads):
    """Ошибки по задачам: медиана B, медиана Л, LB, LL — только по задачам, где есть оба лидера."""
    base = evalrun.score(tasks, answers)
    lead = {(l["task"], l["variant"]): l["estimate"] for l in leads}
    keep = [i for i, t in enumerate(tasks) if all((t["id"], v) in lead for v in GROUPS)]
    e = {"B": [base["B"][i] for i in keep], "Л": [base["Л"][i] for i in keep]}
    for v in GROUPS:
        e[v] = [stats.error(lead[(tasks[i]["id"], v)], tasks[i]["real"]) for i in keep]
    return e


def corr(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sx = sum((a - mx) ** 2 for a in x) ** 0.5
    sy = sum((b - my) ** 2 for b in y) ** 0.5
    return sxy / (sx * sy) if sx and sy else 0.0


def report(e, leads, spent):
    m = {k: sum(v) / len(v) for k, v in e.items()}
    c = {
        "LB против медианы B (главное)": stats.compare(e["LB"], e["B"]),
        "LL против медианы Л": stats.compare(e["LL"], e["Л"]),
        "LL против LB": stats.compare(e["LL"], e["LB"]),
    }
    parsed = sum(l["estimate"] is not None for l in leads) / len(leads)
    main = c["LB против медианы B (главное)"]
    verdict = "GO: лидер надёжно лучше медианы" if main["low"] > 0 else "NO-GO: лидер не лучше медианы надёжно"
    lines = [
        "# Лидер против медианы: результат", "",
        f"Задач: {len(e['B'])}. Потрачено: {spent:.4f} $. Ответы лидера разобраны: {parsed:.1%}"
        + (" (ниже 97%, вывод ненадёжен)" if parsed < 0.97 else ""), "",
        "| Вариант | Средняя ошибка |", "|---|---|",
    ]
    names = {"B": "медиана 5 повторов (B)", "Л": "медиана 5 лоров (Л)", "LB": "лидер над B", "LL": "лидер над Л"}
    lines += [f"| {names[k]} | {m[k]:.3f} |" for k in ("B", "LB", "Л", "LL")]
    lines += ["", "## Сравнения (выигрыш, вилка 95%, бутстрэп по задачам)", ""]
    lines += [f"- {k}: {stats.fmt(v)}" for k, v in c.items()]
    lines += ["", f"**Вердикт по предрегистрации:** {verdict}.", "",
              "## Разведочно", "",
              f"- Корреляция ошибок лидера и медианы: B {corr(e['LB'], e['B']):.2f}, Л {corr(e['LL'], e['Л']):.2f}."]
    return "\n".join(lines)


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("jsonl")
    p.add_argument("--budget", type=float, default=2.0)
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--out", default="../analysis/leader-result.md")
    a = p.parse_args(argv)
    rows = [json.loads(l) for l in open(a.jsonl, encoding="utf-8")]
    answers = [r for r in rows if r["kind"] == "answer"]
    ids = [r["id"] for r in rows if r["kind"] == "task"]
    built = {t["id"]: t for t in tawos.build_tasks(tawos.load_projects(tawos.DATA_DIR), 6, 75, 1)}
    missing = [i for i in ids if i not in built]
    if missing:
        raise SystemExit(f"задачи не совпали с прогоном: {missing[:5]}")
    tasks = [built[i] for i in ids]
    client = Client(model=DEFAULT_MODEL, budget=a.budget)
    log = pathlib.Path("runs") / f"leader-{time.strftime('%Y%m%d-%H%M%S')}.jsonl"
    print(f"старт {time.strftime('%Y-%m-%d %H:%M:%S')}, лог {log}")
    leads, failure = run(plan(tasks, answers), client, a.workers)
    with open(log, "w", encoding="utf-8") as f:
        for l in leads:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")
    if failure:
        print(f"остановлено: {failure}")
    text = report(errors(tasks, answers, leads), leads, client.spent)
    pathlib.Path(a.out).write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
