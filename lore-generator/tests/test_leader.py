"""Лидер против медианы, без сети. Запуск: python -m unittest discover -s tests -v"""

import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from lore import leader  # noqa: E402
from lore.client import Client  # noqa: E402


def fake(payload):
    return {"choices": [{"message": {"content": "думаю так\nОЦЕНКА: 3"}}], "usage": {"cost": 0.001}}


class LeaderTest(unittest.TestCase):
    def test_plan_run_errors(self):
        task = {"id": "X:1", "real": 3.0, "t0": 2.0, "t1": 2.0, "scale": [1, 2, 3, 5],
                "examples": [{"title": "a", "description": "b", "sp": 2}], "title": "t", "description": "d"}
        answers = [{"task": "X:1", "variant": v, "no": i, "agent": "-", "text": f"{v} ОЦЕНКА: {i}", "estimate": float(i)}  # разные тексты: иначе LB и LL делят один файл кэша
                   for v in ("B", "Л", "П") for i in range(1, 6)]
        jobs = leader.plan([task], answers)
        self.assertEqual({j["variant"] for j in jobs}, {"LB", "LL"})
        self.assertIn("1. оценка 1.0", jobs[0]["prompt"])
        with tempfile.TemporaryDirectory() as d:
            leads, failure = leader.run(jobs, Client(cache_dir=d, transport=fake), log=lambda *_: None)
        self.assertIsNone(failure)
        e = leader.errors([task], answers, leads)
        self.assertEqual(e["LB"], [0.0])  # лидер сказал 3, правда 3
        self.assertEqual(e["B"], [0.0])  # медиана 1..5 = 3


if __name__ == "__main__":
    unittest.main()
