"""Тесты проверки на TAWOS, без сети. Запуск: python -m unittest discover -s tests -v"""

import csv
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from lore import evalrun, gen, oneshot, stats, tawos
from lore.client import Client


def make_fixture(d, projects=("AAA", "BBB"), n=80):
    """Маленький набор в формате Tawosi: три файла на проект, задачи по порядку создания."""
    scale = [1, 2, 3, 5, 8]
    for pn, key in enumerate(projects):
        rows = [
            {
                "issuekey": f"{key}-{i}",
                "storypoint": scale[i % 5],
                "title": f"Fix thing {i} in module {pn}",
                "description_text": f"Long description of thing {i} " * 5,
            }
            for i in range(n)
        ]
        rows[50]["description_text"] = ""  # задача без описания не должна попадать в отбор
        for split, part in (("train", rows[:50]), ("valid", rows[50:65]), ("test", rows[65:])):
            with open(pathlib.Path(d) / f"{key}-{split}.csv", "w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(part)
        (pathlib.Path(d) / f"{key}-train_features.csv").write_text("x\n1\n", encoding="utf-8")


class ByLore:
    """Подставная модель: с лором отвечает точно, без лора и с пустышкой — вдвое больше."""

    def __init__(self, real_by_title):
        self.real, self.n = real_by_title, 0

    def __call__(self, payload):
        self.n += 1
        user = payload["messages"][-1]["content"]
        system = payload["messages"][0]["content"] if len(payload["messages"]) > 1 else ""
        if "Заголовок: " not in user:  # вопрос не про задачу (проверка лоров)
            return {"id": f"g{self.n}", "choices": [{"message": {"content": "{}"}}], "usage": {"cost": 0.0001}}
        title = user.split("Заголовок: ")[1].splitlines()[0]
        real = self.real[title]
        est = real if "ты программист" in system else real * 2
        return {"id": f"g{self.n}", "choices": [{"message": {"content": f"ОЦЕНКА: {est:g}\nДИАПАЗОН: 1-8\nПОЧЕМУ: так."}}], "usage": {"cost": 0.0001}}


class TestStats(unittest.TestCase):
    def test_error_metric(self):
        self.assertEqual(stats.error(8, 2), 2)
        self.assertEqual(stats.error(2, 2), 0)
        self.assertEqual(stats.error(None, 3), stats.MISS)

    def test_group_estimate(self):
        self.assertEqual(stats.group_estimate([1, 2, 3, 5, 8]), 3)
        self.assertEqual(stats.group_estimate([None, 2, 3, None, 8]), 3)
        self.assertIsNone(stats.group_estimate([None, None, None, 5, 8]))

    def test_outcome_rules(self):
        self.assertEqual(stats.outcome(0.01, 0.06), stats.SMALL)
        self.assertEqual(stats.outcome(0.02, 0.15), stats.BETTER)
        self.assertEqual(stats.outcome(-0.03, 0.08), stats.NOT_BETTER)
        self.assertEqual(stats.outcome(-0.03, 0.20), stats.UNCLEAR)

    def test_bootstrap_is_seeded(self):
        x, y = [0.5, 1, 0, 2, 1, 0.5] * 5, [1, 1, 1, 2, 1.5, 1] * 5
        self.assertEqual(stats.bootstrap_gain(x, y, 3, 500), stats.bootstrap_gain(x, y, 3, 500))
        low, high = stats.bootstrap_gain(x, y, 3, 500)
        self.assertLessEqual(low, stats.gain(x, y))
        self.assertGreaterEqual(high, stats.gain(x, y))

    def test_phrases(self):
        better = {"gain": 0.3, "low": 0.2, "high": 0.4, "outcome": stats.BETTER}
        notb = {"gain": 0.0, "low": -0.05, "high": 0.05, "outcome": stats.NOT_BETTER}
        unclear = {"gain": 0.05, "low": -0.1, "high": 0.3, "outcome": stats.UNCLEAR}
        self.assertTrue(stats.phrase_lore(better, better, 0.5, 1, 1, 100).startswith("Лор работает"))
        self.assertTrue(stats.phrase_lore(better, better, 0.5, 0.4, 1, 100).startswith("Лор улучшает агентов, но"))
        self.assertTrue(stats.phrase_lore(better, notb, 0.5, 1, 1, 100).startswith("Выигрыш есть, но дело не в биографии"))
        self.assertEqual(stats.phrase_lore(notb, notb, 0.5, 1, 1, 100), "Лор не помогает.")
        self.assertTrue(stats.phrase_lore(unclear, unclear, 0.5, 1, 1, 100).startswith("Не хватило данных"))


class TestParse(unittest.TestCase):
    def test_parse_estimate(self):
        p = evalrun.parse_estimate
        self.assertEqual(p("ОЦЕНКА: 5\nДИАПАЗОН: 3-8"), 5)
        self.assertEqual(p("Оценка: **3,5**"), 3.5)
        self.assertEqual(p("8"), 8)
        self.assertIsNone(p("ОЦЕНКА: 0"))
        self.assertIsNone(p("Не могу оценить, в задаче 3 неясных места"))
        self.assertIsNone(p(""))


class TestTawos(unittest.TestCase):
    def test_load_and_build(self):
        with tempfile.TemporaryDirectory() as d:
            make_fixture(d)
            projects = tawos.load_projects(d)
            self.assertEqual(sorted(projects), ["AAA", "BBB"])
            self.assertEqual(len(projects["AAA"]), 80)
            idx = tawos.eligible(projects["AAA"])
            self.assertEqual(min(idx), 40)
            self.assertNotIn(50, idx)
            tasks = tawos.build_tasks(projects, 2, 10, seed=1)
            self.assertEqual(len(tasks), 20)
            self.assertEqual(tasks, tawos.build_tasks(projects, 2, 10, seed=1))
            for t in tasks:
                i = int(t["id"].split(":")[1])
                self.assertEqual(len(t["examples"]), 8)
                # примеры — только задачи, созданные раньше целевой
                self.assertTrue(all(int(e["key"].split("-")[1]) < i for e in t["examples"]))
                prompt = tawos.task_prompt(t)
                self.assertNotIn(t["project"], prompt)  # ключ проекта и задачи в подсказку не попадают
                self.assertIn(t["title"], prompt)


class TestEval(unittest.TestCase):
    def test_offline_baselines_only(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as out:
            make_fixture(d)
            text, path = evalrun.run(d, "нет-такой-папки", 2, 5, 1, client=None, out_dir=out)
            self.assertIn("| Т0 |", text)
            self.assertNotIn("| Л |", text)
            self.assertTrue(path.exists())

    def test_full_run_with_fake_model(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as lores, \
                tempfile.TemporaryDirectory() as cache, tempfile.TemporaryDirectory() as out:
            make_fixture(d)
            gen.make(6, "программист", 1, lores, log=lambda *_: None)
            projects = tawos.load_projects(d)
            real = {t["title"]: t["real"] for t in tawos.build_tasks(projects, 2, 10, 1)}
            fake = ByLore(real)
            c = Client(cache_dir=cache, transport=fake, budget=5)
            text, _ = evalrun.run(d, lores, 2, 10, 1, client=c, workers=4, out_dir=out, log=lambda *_: None)
            self.assertEqual(fake.n, 20 * 15)  # 5 без лора, 5 с пустышкой, 5 с лором на задачу
            self.assertIn("Лор работает", text)
            self.assertIn("| Л | 5 агентов с лором | 0.000 |", text)
            self.assertIn("| B | тот же агент спрошен 5 раз | 1.000 |", text)
            # повторный прогон берёт всё из кэша
            evalrun.run(d, lores, 2, 10, 1, client=c, workers=4, out_dir=out, log=lambda *_: None)
            self.assertEqual(fake.n, 20 * 15)


    def test_interrupted_run_reports_complete_tasks(self):
        class Dies(ByLore):
            def __call__(self, payload):
                if self.n >= 200:
                    raise RuntimeError("кредиты кончились.")
                return super().__call__(payload)

        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as lores,                 tempfile.TemporaryDirectory() as cache, tempfile.TemporaryDirectory() as out:
            make_fixture(d)
            gen.make(6, "программист", 1, lores, log=lambda *_: None)
            real = {t["title"]: t["real"] for t in tawos.build_tasks(tawos.load_projects(d), 2, 10, 1)}
            c = Client(cache_dir=cache, transport=Dies(real), budget=5)
            text, _ = evalrun.run(d, lores, 2, 10, 1, client=c, workers=1, out_dir=out, log=lambda *_: None)
            self.assertIn("ВНИМАНИЕ: прогон оборвался, отчёт посчитан по 13 задачам из 20", text)
            self.assertIn("кредиты кончились", text)


class TestOneCommand(unittest.TestCase):
    def test_run_all_gives_short_answer(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as lores, \
                tempfile.TemporaryDirectory() as cache, tempfile.TemporaryDirectory() as out:
            make_fixture(d)
            gen.make(6, "программист", 1, lores, log=lambda *_: None)
            pathlib.Path(lores, "meta.txt").write_text("mode=llm" + chr(10), encoding="utf-8")
            real = {t["title"]: t["real"] for t in tawos.build_tasks(tawos.load_projects(d), 2, 10, 1)}
            c = Client(cache_dir=cache, transport=ByLore(real), budget=5)
            text, result = oneshot.run_all(
                model="test", quick=False, n_lores=6, tasks=10, projects=2, budget=5, workers=4, seed=1, yes=True,
                lore_dir=lores, data_dir=d, out_dir=out, client=c, log=lambda *_: None,
            )
            self.assertIn("Ответ: ДА. Лор работает", text)
            self.assertIn("против 5 повторов  +100%", text)
            self.assertLess(len(text.splitlines()), 20)
            saved = result.read_text(encoding="utf-8")
            self.assertIn("ИТОГ", saved)
            self.assertIn("Подробный отчёт", saved)


if __name__ == "__main__":
    unittest.main()
