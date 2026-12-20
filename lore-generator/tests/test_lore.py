"""Тесты без сети. Запуск: python -m unittest discover -s tests -v"""

import pathlib
import sys
import tempfile
import unittest
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from lore import ask, check, gen
from lore.client import BudgetExceeded, Client, EmptyAnswer
from lore.traits import TRAIT_KEYS, TRAITS


class FakeTransport:
    def __init__(self, text="ОТВЕТ: 5\nПОЧЕМУ: так.", cost=0.01):
        self.text, self.cost, self.n = text, cost, 0

    def __call__(self, payload):
        self.n += 1
        return {"id": f"gen-{self.n}", "choices": [{"message": {"content": self.text}}], "usage": {"cost": self.cost}}


class TestAssign(unittest.TestCase):
    def test_balanced(self):
        for n in (5, 12, 50, 200):
            rows = gen.assign_traits(n, seed=3)
            self.assertEqual(len(rows), n)
            for k in TRAIT_KEYS:
                c = Counter(r[k] for r in rows)
                counts = [c.get(v, 0) for v in TRAITS[k]["values"]]
                self.assertLessEqual(max(counts) - min(counts), 1, (n, k, counts))

    def test_seeded(self):
        self.assertEqual(gen.assign_traits(30, 7), gen.assign_traits(30, 7))
        self.assertNotEqual(gen.assign_traits(30, 7), gen.assign_traits(30, 8))


class TestOffline(unittest.TestCase):
    def test_make_and_check(self):
        with tempfile.TemporaryDirectory() as d:
            rows = gen.make(12, "программист", 1, d, client=None, log=lambda *_: None)
            self.assertEqual(len(rows), 12)
            self.assertTrue((pathlib.Path(d) / "lore_001.md").exists())
            self.assertTrue((pathlib.Path(d) / "placebo_012.md").exists())
            meta, text = gen.read_lore(pathlib.Path(d) / "lore_001.md")
            self.assertEqual(meta["experience"], rows[0]["experience"])
            self.assertGreater(len(text.split()), 80)
            results = check.run_checks(d, client=None)
            for name, ok, note in results:
                self.assertTrue(ok, f"{name}: {note}")

    def test_same_seed_same_files(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            gen.make(8, "программист", 5, a, log=lambda *_: None)
            gen.make(8, "программист", 5, b, log=lambda *_: None)
            for f in sorted(pathlib.Path(a).iterdir()):
                self.assertEqual(f.read_bytes(), (pathlib.Path(b) / f.name).read_bytes(), f.name)


class TestClient(unittest.TestCase):
    def test_cache_repeat_is_free(self):
        with tempfile.TemporaryDirectory() as d:
            t = FakeTransport()
            c = Client(cache_dir=d, transport=t)
            c.ask("вопрос")
            spent = c.spent
            c.ask("вопрос")
            self.assertEqual(t.n, 1)
            self.assertEqual(c.spent, spent)

    def test_answer_numbers_are_distinct_calls(self):
        with tempfile.TemporaryDirectory() as d:
            t = FakeTransport()
            c = Client(cache_dir=d, transport=t)
            for i in range(1, 6):
                c.ask("вопрос", answer_no=i)
            self.assertEqual(t.n, 5)

    def test_budget_cap_stops_run(self):
        with tempfile.TemporaryDirectory() as d:
            c = Client(cache_dir=d, budget=0.015, transport=FakeTransport(cost=0.01))
            c.ask("a")
            c.ask("b")
            with self.assertRaises(BudgetExceeded):
                c.ask("c")


    def test_empty_answer_is_not_cached(self):
        with tempfile.TemporaryDirectory() as d:
            t = FakeTransport(text="")
            c = Client(cache_dir=d, transport=t)
            with self.assertRaises(EmptyAnswer):
                c.ask("вопрос")
            self.assertEqual(t.n, 2)  # один повтор
            self.assertEqual(list(pathlib.Path(d).iterdir()), [])


class TestAsk(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(ask.parse_answer("ОТВЕТ: 8\nПОЧЕМУ: потому"), "8")
        self.assertEqual(ask.parse_number("примерно 3,5 дня"), 3.5)
        self.assertIsNone(ask.parse_number("не знаю"))

    def test_group_with_fake_model(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as cache:
            gen.make(6, "программист", 1, d, log=lambda *_: None)
            c = Client(cache_dir=cache, transport=FakeTransport())
            answers = ask.ask_group(d, "Сколько дней?", 5, 1, c, log=lambda *_: None)
            self.assertEqual(len(answers), 5)
            self.assertEqual(ask.numeric_stats(answers)["median"], 5)


class TestCommandLine(unittest.TestCase):
    def test_all_commands_parse(self):
        from lore.cli import build_parser

        p = build_parser()
        for argv in (["make", "--offline"], ["check", "--offline"], ["ask", "--question", "x"],
                     ["data"], ["eval", "--offline"], ["models"]):
            self.assertTrue(callable(p.parse_args(argv).func))
        self.assertEqual(p.parse_args(["eval"]).budget, 2.0)


if __name__ == "__main__":
    unittest.main()
