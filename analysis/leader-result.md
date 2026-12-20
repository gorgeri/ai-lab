# Лидер против медианы: результат

Задач: 450. Потрачено: 0.2795 $. Ответы лидера разобраны: 100.0%

| Вариант | Средняя ошибка |
|---|---|
| медиана 5 повторов (B) | 0.627 |
| лидер над B | 0.637 |
| медиана 5 лоров (Л) | 0.673 |
| лидер над Л | 0.687 |

## Сравнения (выигрыш, вилка 95%, бутстрэп по задачам)

- LB против медианы B (главное): не лучше, -2% (от -5% до +1%)
- LL против медианы Л: не лучше, -2% (от -5% до +0%)
- LL против LB: не лучше, -8% (от -13% до -3%)

**Вердикт по предрегистрации:** NO-GO: лидер не лучше медианы надёжно.

## Разведочно

- Корреляция ошибок лидера и медианы: B 0.95, Л 0.96.

## Notes

- Preregistration: `analysis/prereg-leader-2026-12-02.md`, written at 21:28:54. The run started at 21:29:43; the log is `lore-generator/runs/leader-20261202-212943.jsonl`.
- In plain words: the leader repeats the median. The Pearson correlation of its per-task errors with the median is 0.95. There is no gain: the point estimate is worse, but the interval includes zero.
- On these same 450 tasks the B agents' errors correlate at 0.87 (n_eff about 1.1 of 5). The leader sees the same mistakes and cannot fix them.
- Limitations: one model, one leader prompt, a leader without lore. Not declared in the prereg: max_tokens=300, and the parser takes the first «ОЦЕНКА:». Fable checked that neither changes the result.
