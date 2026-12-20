"""Числа проверки: ошибка «в разах», выигрыш, вилка 95%, исход сравнения, фразы отчёта."""

import math
import random
import statistics

THRESHOLD = 0.10  # минимальная полезная разница
MISS = 2.0  # ошибка за ответ без числа: как промах вчетверо

BETTER, SMALL, NOT_BETTER, UNCLEAR = "лучше", "лучше, но мало", "не лучше", "неясно"


def error(estimate, real):
    """0 — попал точно, 1 — ошибся вдвое, 2 — вчетверо."""
    if estimate is None or estimate <= 0:
        return MISS
    return abs(math.log2(estimate) - math.log2(real))


def group_estimate(numbers):
    """Оценка группы — медиана разобранных ответов; None, если разобрано меньше половины."""
    parsed = [x for x in numbers if x is not None and x > 0]
    if len(parsed) * 2 < len(numbers) or not parsed:
        return None
    return statistics.median(parsed)


def gain(err_x, err_y):
    """На какую долю средняя ошибка X меньше средней ошибки Y."""
    my = sum(err_y) / len(err_y)
    if my == 0:
        return 0.0
    return (my - sum(err_x) / len(err_x)) / my


def bootstrap_gain(err_x, err_y, seed=1, rounds=10000):
    """Вилка 95% для выигрыша: перевыборка задач с возвращением."""
    rng = random.Random(seed)
    n = len(err_x)
    vals = []
    for _ in range(rounds):
        idx = [rng.randrange(n) for _ in range(n)]
        vals.append(gain([err_x[i] for i in idx], [err_y[i] for i in idx]))
    vals.sort()
    return vals[int(0.025 * rounds)], vals[int(0.975 * rounds) - 1]


def outcome(low, high, threshold=THRESHOLD):
    if low > 0 and high >= threshold:
        return BETTER
    if low > 0:
        return SMALL
    if high < threshold:
        return NOT_BETTER
    return UNCLEAR


def compare(err_x, err_y, seed=1, rounds=10000):
    low, high = bootstrap_gain(err_x, err_y, seed, rounds)
    return {"gain": gain(err_x, err_y), "low": low, "high": high, "outcome": outcome(low, high)}


def needed_tasks(err_x, err_y):
    """Сколько задач нужно, чтобы настоящий выигрыш в 10% был замечен в 9 случаях из 10."""
    diffs = [y - x for x, y in zip(err_x, err_y)]
    if len(diffs) < 2:
        return None
    s = statistics.stdev(diffs)
    e = sum(err_y) / len(err_y)
    if e == 0:
        return None
    return math.ceil((3.3 * s / (THRESHOLD * e)) ** 2)


def fmt(c):
    return f"{c['outcome']}, {c['gain']:+.0%} (от {c['low']:+.0%} до {c['high']:+.0%})"


def phrase_group(b_vs_a, l_vs_a):
    return f"Пять повторов против одного агента: {fmt(b_vs_a)}. Пять агентов с лором против одного агента: {fmt(l_vs_a)}."


def phrase_lore(l_vs_b, l_vs_p, mean_l, mean_t0, mean_t1, need):
    """Вторая фраза отчёта. Строки проверяются сверху вниз, берётся первая подходящая."""
    ob, op = l_vs_b["outcome"], l_vs_p["outcome"]
    if ob == BETTER and op in (BETTER, SMALL):
        if mean_l < mean_t0 and mean_l < mean_t1:
            return f"Лор работает: выигрыш над простым повторением {l_vs_b['gain']:.0%}, над пустышкой {l_vs_p['gain']:.0%}."
        return "Лор улучшает агентов, но расчёт без моделей не хуже: практической пользы нет."
    if ob == SMALL and op != NOT_BETTER:
        return f"Лор помогает, но слишком мало: {l_vs_b['gain']:.0%} при пороге {THRESHOLD:.0%}."
    if ob in (BETTER, SMALL) and op == NOT_BETTER:
        return "Выигрыш есть, но дело не в биографии: то же даёт любой текст той же длины."
    if ob == NOT_BETTER:
        return "Лор не помогает."
    tail = f" По этой пробе для уверенного ответа нужно около {need} задач." if need else ""
    return "Не хватило данных." + tail
