"""Весь опыт одной командой: ключ, данные, лоры, проверка на TAWOS, короткий ответ по гипотезе."""

import json
import os
import pathlib
import sys
import time
import urllib.request

from . import check as check_mod
from . import evalrun, gen, stats, tawos
from .client import Client, NoKey, fetch_models, load_env

COST_PER_CALL = 0.00023  # измерено на deepseek/deepseek-v4.1-flash: 789 вызовов проверки стоили 0,18 $
HYPOTHESIS = "пять агентов с разными лорами оценивают задачи точнее, чем та же модель, спрошенная пять раз без лора."


def ensure_key(env_path=".env", ask=input):
    """Берёт ключ из .env или спрашивает его один раз и сохраняет."""
    load_env(env_path)
    if os.environ.get("OPENROUTER_API_KEY", "").strip():
        return
    if not sys.stdin.isatty():
        raise NoKey("Нет ключа OpenRouter. Скопируйте .env.example в .env и впишите ключ.")
    print("Нужен ключ OpenRouter (https://openrouter.ai/keys). Он сохранится только в файле .env в этой папке.")
    try:
        key = ask("Вставьте ключ и нажмите Enter: ").strip()
    except EOFError:
        key = ""
    if not key:
        raise NoKey("Ключ не введён.")
    pathlib.Path(env_path).write_text(f"OPENROUTER_API_KEY={key}\n", encoding="utf-8")
    os.environ["OPENROUTER_API_KEY"] = key


def balance():
    """Остаток на счёте OpenRouter в долларах или None, если узнать не удалось."""
    try:
        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/credits",
            headers={"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"]},
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.loads(r.read().decode("utf-8"))["data"]
        return float(d["total_credits"]) - float(d["total_usage"])
    except Exception:
        return None


def _pct(x):
    return f"{x:+.0%}".replace("-", "−")


def _cmp_line(c):
    return f"{_pct(c['gain'])} (от {_pct(c['low'])} до {_pct(c['high'])})"


def short_answer(info, model, spent=None, rounds=10000):
    """Короткий ответ по гипотезе: одна строка вывода, главные числа и насколько им можно верить."""
    tasks, answers, seed = info["tasks"], info["answers"], info["seed"]
    errs = evalrun.score(tasks, answers)
    m = {v: evalrun.mean(e) for v, e in errs.items() if e}
    l_b = stats.compare(errs["Л"], errs["B"], seed, rounds)
    l_p = stats.compare(errs["Л"], errs["П"], seed, rounds)
    l_a = stats.compare(errs["Л"], errs["A"], seed, rounds)
    need = max(
        (n for n in (stats.needed_tasks(errs["Л"], errs["B"]), stats.needed_tasks(errs["Л"], errs["П"])) if n),
        default=None,
    )
    phrase = stats.phrase_lore(l_b, l_p, m["Л"], m["Т0"], m["Т1"], need)
    if phrase.startswith("Лор работает"):
        verdict = "ДА"
    elif phrase.startswith("Не хватило данных"):
        verdict = "НЕЯСНО"
    else:
        verdict = "НЕТ"

    trust = [f"задач {len(tasks)}" + (f" из {info['planned']} (прогон оборвался)" if len(tasks) < info["planned"] else "")]
    if need and need > len(tasks):
        trust.append(f"чтобы уверенно заметить выигрыш в 10%, нужно около {need} задач")
    bad = [v for v, s in evalrun.parsed_share(answers).items() if s < 0.97]
    if bad:
        trust.append("часть ответов без числа (" + ", ".join(bad) + ") — вывод ненадёжен")
    if m["B"] > m["Т1"]:
        trust.append("модель без лора не точнее простой медианы примеров, поэтому вопрос про лор здесь мало что значит")
    sp = evalrun.spread(answers)

    bar = "=" * 62
    lines = [
        bar,
        "ИТОГ",
        f"Гипотеза: {HYPOTHESIS}",
        f"Ответ: {verdict}. {phrase}",
        "",
        "Средняя ошибка (0 — как у команды, 1 — расхождение вдвое; меньше — лучше):",
        f"  с лором {m['Л']:.2f} | 5 повторов без лора {m['B']:.2f} | пустышка {m['П']:.2f} | "
        f"один агент {m['A']:.2f} | без модели {min(m['Т0'], m['Т1']):.2f}",
        "Выигрыш лора (плюс — лор точнее; в скобках диапазон с уверенностью 95%):",
        f"  против 5 повторов  {_cmp_line(l_b)}",
        f"  против пустышки    {_cmp_line(l_p)}",
        f"  против одного агента {_cmp_line(l_a)}",
        f"Разных оценок в группе из пяти: с лором {sp.get('Л', 0):.1f}, без лора {sp.get('B', 0):.1f}",
        "Насколько этому можно верить: " + "; ".join(trust) + ".",
        f"Модель: {model}." + (f" Потрачено: {spent:.2f} $." if spent is not None else ""),
        bar,
    ]
    return "\n".join(lines)


def run_all(model, quick, n_lores, tasks, projects, budget, workers, seed, yes, check_balance=True, lore_dir="lores",
            data_dir=tawos.DATA_DIR,
            out_dir="runs", client=None, log=print, ask=input):
    per_project, n_projects = (10, 6) if quick else (tasks, projects)
    n_tasks = per_project * n_projects
    calls = n_tasks * 3 * evalrun.GROUP
    cost = calls * COST_PER_CALL + 0.05

    log("Шаг 1 из 5. Ключ и счёт OpenRouter")
    if client is None:
        ensure_key(ask=ask)
        if model not in {m["id"] for m in fetch_models()}:
            raise ValueError(f"Модели {model} нет в каталоге OpenRouter. Укажите другую: --model.")
        left = balance()
        if left is not None:
            log(f"  на счёте {left:.2f} $, прогон стоит около {cost:.2f} $")
            if left < cost and check_balance:
                hint = "" if quick else " или запустите короткий вариант: python -m lore run --quick"
                raise ValueError(
                    f"На счёте {left:.2f} $, а нужно около {cost:.2f} $. Пополните счёт "
                    f"(https://openrouter.ai/settings/credits){hint}."
                )
        client = Client(model=model, budget=budget)
    minutes = max(2, round(calls * 4 / workers / 60))
    log(f"  план: {n_tasks} задач, {calls} вызовов модели {client.model}, около {cost:.2f} $ и {minutes} мин; потолок расходов {budget:.2f} $")
    if not yes and sys.stdin.isatty():
        ask("  Нажмите Enter, чтобы начать (Ctrl+C — отмена): ")

    log("Шаг 2 из 5. Задачи TAWOS")
    if not list(pathlib.Path(data_dir).glob("*-train.csv")):
        tawos.download(data_dir, log=lambda s: log("  " + s))
    else:
        log("  уже скачаны")

    log("Шаг 3 из 5. Лоры")
    d = pathlib.Path(lore_dir)
    have = len(check_mod.load_index(d)) if (d / "index.csv").exists() else 0
    if have >= evalrun.GROUP and check_mod.load_meta(d).get("mode") == "llm":
        log(f"  в папке {lore_dir} уже есть {have} лоров, беру их")
    else:
        log(f"  создаю {n_lores} лоров и {n_lores} пустышек (несколько минут)")
        gen.make(n_lores, "программист", seed, lore_dir, client=client, log=lambda *_: None)
    results = check_mod.run_checks(lore_dir, client=client, limit=10, log=lambda *_: None)
    for name, ok, note in results:
        log(f"  [{'ДА ' if ok else 'НЕТ'}] {name} — {note}")

    log("Шаг 4 из 5. Проверка на задачах (самый долгий шаг; если прервётся, повторный запуск продолжит с того же места)")
    info = evalrun.execute(data_dir, lore_dir, n_projects, per_project, seed, client=client, workers=workers,
                           out_dir=out_dir, log=log)

    log("Шаг 5 из 5. Ответ")
    text = short_answer(info, client.model, client.spent)
    if client.spent == 0 and client.cache_hits:
        text = text.replace("Потрачено: 0.00 $.", "Все ответы взяты из сохранённых, новых расходов нет.")
    out = pathlib.Path(out_dir)
    result = out / "result.txt"
    lore_checks = "\n".join(f"[{'ДА' if ok else 'НЕТ'}] {name} — {note}" for name, ok, note in results)
    result.write_text(
        text + "\n\nПроверка лоров:\n" + lore_checks + "\n\nПодробный отчёт:\n\n" + info["text"] + "\n"
        + f"\nЗапуск: {time.strftime('%Y-%m-%d %H:%M')}, зерно {seed}.\n",
        encoding="utf-8",
    )
    log("")
    log(text)
    log(f"Пришлите автору файл {result} — в нём этот ответ и подробный отчёт.")
    return text, result
