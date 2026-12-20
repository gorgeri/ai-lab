"""Командная строка: python -m lore <команда>."""

import argparse
import sys

from . import ask as ask_mod
from . import check as check_mod
from . import evalrun, gen, oneshot, tawos
from .client import DEFAULT_BUDGET, DEFAULT_MODEL, BudgetExceeded, Client, NoKey, fetch_models


def _client(args):
    return None if args.offline else Client(model=args.model, budget=args.budget)


def cmd_make(args):
    client = _client(args)
    mode = "без сети, тексты из шаблонов" if client is None else f"модель {args.model}"
    print(f"Создаю {args.n} лоров для роли «{args.role}» (зерно {args.seed}, {mode})")
    gen.make(args.n, args.role, args.seed, args.out, client=client, placebo=not args.no_placebo)
    print(f"Готово: папка {args.out}, таблица признаков {args.out}/index.csv")
    if client:
        print(client.summary())
    return 0


def cmd_check(args):
    client = _client(args)
    results = check_mod.run_checks(args.dir, client=client, limit=args.limit)
    ok_all = True
    for name, ok, note in results:
        print(f"[{'ДА ' if ok else 'НЕТ'}] {name} — {note}")
        ok_all = ok_all and ok
    if client is None:
        print("[ -- ] Признаки читаются из текста — пропущено: нужна сеть (запустите без --offline)")
    else:
        print(client.summary())
    print("ИТОГ: " + ("ДА" if ok_all else "НЕТ"))
    return 0 if ok_all else 1


def _print_stats(title, answers):
    st = ask_mod.numeric_stats(answers)
    if st:
        print(
            f"{title}: медиана {st['median']:g}, от {st['min']:g} до {st['max']:g}, "
            f"разных значений {st['distinct']} из {st['n']}"
        )
    else:
        distinct = len({a['answer'].lower() for a in answers})
        print(f"{title}: ответы не числовые, разных ответов {distinct} из {len(answers)}")


def cmd_ask(args):
    client = Client(model=args.model, budget=args.budget)
    print(f"Вопрос: {args.question}\n")
    print(f"Агенты с лором ({args.k}):")
    answers = ask_mod.ask_group(args.dir, args.question, args.k, args.seed, client)
    base = None
    if args.baseline:
        print(f"\nТа же модель без лора ({args.k} раз):")
        base = ask_mod.baseline(args.question, args.k, client)
    print()
    _print_stats("С лором", answers)
    if base:
        _print_stats("Без лора", base)
    if not args.no_summary:
        print("\nSummary:")
        print(ask_mod.summarize(args.question, answers, client))
    print("\n" + client.summary())
    return 0


def cmd_data(args):
    tawos.download(args.dir)
    projects = tawos.load_projects(args.dir)
    total = sum(len(v) for v in projects.values())
    usable = sum(len(tawos.eligible(v)) for v in projects.values())
    print(f"Проектов: {len(projects)}, задач: {total}, пригодных для проверки: {usable}")
    return 0


def cmd_eval(args):
    client = _client(args)
    text, path = evalrun.run(
        args.data, args.dir, args.projects, args.tasks, args.seed, client=client, workers=args.workers
    )
    print()
    print(text)
    print()
    print(f"Отчёт сохранён: {path}")
    return 0


def cmd_run(args):
    oneshot.run_all(
        model=args.model, quick=args.quick, n_lores=args.lores, tasks=args.tasks, projects=args.projects,
        budget=args.budget, workers=args.workers, seed=args.seed, yes=args.yes,
        check_balance=not args.no_balance_check,
    )
    return 0


def cmd_models(args):
    data = fetch_models()
    ids = {m["id"]: m for m in data}
    m = ids.get(args.model)
    if not m:
        print(f"Модели {args.model} нет в каталоге OpenRouter. Похожие:")
        stem = args.model.split("/")[0]
        for i in sorted(ids):
            if i.startswith(stem) and ":" not in i:
                print("  " + i)
        return 1
    p = m.get("pricing", {})
    print(
        f"{args.model}: есть в каталоге; цена за миллион токенов — "
        f"вход {float(p.get('prompt', 0)) * 1e6:.3f} $, выход {float(p.get('completion', 0)) * 1e6:.3f} $"
    )
    return 0


def build_parser():
    p = argparse.ArgumentParser(prog="lore", description="Генератор лоров для LLM-агентов")
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp, net_only=False):
        sp.add_argument("--model", default=DEFAULT_MODEL, help=f"модель OpenRouter (по умолчанию {DEFAULT_MODEL})")
        sp.add_argument("--budget", type=float, default=DEFAULT_BUDGET, help="потолок расходов на запуск, $")
        if not net_only:
            sp.add_argument("--offline", action="store_true", help="без сети и ключа: тексты из шаблонов")

    m = sub.add_parser("make", help="создать N лоров")
    m.add_argument("--n", type=int, default=10)
    m.add_argument("--role", default="программист")
    m.add_argument("--seed", type=int, default=1)
    m.add_argument("--out", default="lores")
    m.add_argument("--no-placebo", action="store_true", help="не создавать пустышки")
    common(m)
    m.set_defaults(func=cmd_make)

    c = sub.add_parser("check", help="проверить набор лоров")
    c.add_argument("--dir", default="lores")
    c.add_argument("--limit", type=int, default=None, help="проверять читаемость только на первых N лорах")
    common(c)
    c.set_defaults(func=cmd_check)

    a = sub.add_parser("ask", help="задать вопрос группе агентов с лором")
    a.add_argument("--question", required=True)
    a.add_argument("--dir", default="lores")
    a.add_argument("--k", type=int, default=5)
    a.add_argument("--seed", type=int, default=1)
    a.add_argument("--baseline", action="store_true", help="для сравнения спросить ту же модель без лора")
    a.add_argument("--no-summary", action="store_true")
    common(a, net_only=True)
    a.set_defaults(func=cmd_ask)

    da = sub.add_parser("data", help="скачать задачи TAWOS (около 6 МБ)")
    da.add_argument("--dir", default=tawos.DATA_DIR)
    da.set_defaults(func=cmd_data)

    e = sub.add_parser("eval", help="проверить лоры на задачах TAWOS с настоящими оценками")
    e.add_argument("--dir", default="lores", help="папка с лорами")
    e.add_argument("--data", default=tawos.DATA_DIR, help="папка с задачами TAWOS")
    e.add_argument("--projects", type=int, default=6, help="сколько проектов взять")
    e.add_argument("--tasks", type=int, default=10, help="сколько задач из каждого проекта")
    e.add_argument("--seed", type=int, default=1)
    e.add_argument("--workers", type=int, default=8, help="сколько вызовов идёт одновременно")
    common(e)
    e.set_defaults(func=cmd_eval, budget=2.0)

    r = sub.add_parser("run", help="весь опыт одной командой: лоры, проверка на TAWOS, короткий ответ")
    r.add_argument("--quick", action="store_true", help="короткий вариант: 60 задач, около 20 центов")
    r.add_argument("--lores", type=int, default=30, help="сколько лоров создать")
    r.add_argument("--tasks", type=int, default=75, help="задач из каждого проекта")
    r.add_argument("--projects", type=int, default=6)
    r.add_argument("--seed", type=int, default=1)
    r.add_argument("--workers", type=int, default=12)
    r.add_argument("--yes", action="store_true", help="не спрашивать подтверждение перед стартом")
    r.add_argument("--no-balance-check", action="store_true", help="не останавливаться, если на счёте мало денег")
    common(r, net_only=True)
    r.set_defaults(func=cmd_run, budget=3.0)

    mo = sub.add_parser("models", help="проверить, что модель есть в каталоге OpenRouter")
    mo.add_argument("--model", default=DEFAULT_MODEL)
    mo.set_defaults(func=cmd_models)
    return p


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):  # русский текст в консоли Windows
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (NoKey, BudgetExceeded) as e:
        print(f"Остановлено: {e}", file=sys.stderr)
        return 2
    except FileNotFoundError as e:
        print(
            f"Не найден файл: {e.filename or e}. Лоры создаёт команда make, задачи TAWOS скачивает команда data.",
            file=sys.stderr,
        )
        return 2
    except ValueError as e:
        print(f"Остановлено: {e}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("Прервано. Готовые ответы сохранены: повторный запуск продолжит с того же места.", file=sys.stderr)
        return 130
    except Exception as e:  # сеть, ошибка OpenRouter
        print(f"Ошибка: {e}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
