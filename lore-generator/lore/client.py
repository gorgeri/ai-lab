"""Клиент OpenRouter без внешних зависимостей: кэш на диске, счётчик денег, потолок расходов."""

import hashlib
import json
import os
import pathlib
import threading
import time
import urllib.error
import urllib.request

API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODELS_URL = "https://openrouter.ai/api/v1/models"
DEFAULT_MODEL = "deepseek/deepseek-v4.1-flash"
DEFAULT_BUDGET = 1.0  # долларов на один запуск команды


class BudgetExceeded(RuntimeError):
    pass


class NoKey(RuntimeError):
    pass


class EmptyAnswer(RuntimeError):
    pass


def load_env(path=".env"):
    """Читает KEY=VALUE из .env, не перезаписывая уже заданные переменные."""
    p = pathlib.Path(path)
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


class Client:
    def __init__(self, model=DEFAULT_MODEL, budget=DEFAULT_BUDGET, cache_dir=".cache", transport=None):
        load_env()
        self.model = model
        self.budget = float(budget)
        self.spent = 0.0
        self.calls = 0
        self.cache_hits = 0
        self.cache_dir = pathlib.Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._transport = transport or self._http  # подменяется в тестах
        self._lock = threading.Lock()  # проверка на TAWOS шлёт вызовы в несколько потоков
        self._fatal = None  # причина, по которой дальнейшие вызовы бессмысленны

    def _key(self, prompt, system, answer_no, temperature, top_p=None):
        parts = [self.model, system, prompt, answer_no, temperature] + ([top_p] if top_p is not None else [])  # old keys unchanged
        raw = json.dumps(parts, ensure_ascii=False)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def _http(self, payload):
        key = os.environ.get("OPENROUTER_API_KEY", "").strip()
        if not key:
            raise NoKey(
                "Нет ключа OpenRouter. Скопируйте .env.example в .env и впишите ключ, "
                "или запустите команду с флагом --offline."
            )
        req = urllib.request.Request(
            API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        )
        # Временные отказы (перегрузка, лимит частоты, слишком много одновременных запросов) повторяем с паузой.
        for pause in (5, 20, 60, None):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    return json.loads(r.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                body = e.read().decode("utf-8", "replace")[:500]
                temporary = e.code in (429, 500, 502, 503, 504) or (e.code == 402 and "in_flight" in body)
                if not temporary or pause is None:
                    if e.code == 402:
                        # Денег на счёте нет: остальные вызовы этого запуска тоже не пройдут, не ждём их.
                        self._fatal = (
                            "OpenRouter отказал: на счёте не хватает кредитов (ошибка 402). Пополните счёт: "
                            "https://openrouter.ai/settings/credits."
                        )
                        raise RuntimeError(self._fatal) from None
                    raise RuntimeError(f"OpenRouter ответил ошибкой {e.code}: {body}") from None
            except (urllib.error.URLError, TimeoutError):
                if pause is None:
                    raise RuntimeError("Нет связи с OpenRouter. Повторный запуск продолжит с того же места.") from None
            time.sleep(pause)

    def ask(self, prompt, system=None, answer_no=1, temperature=1.0, max_tokens=700, top_p=None):
        """Возвращает текст ответа. answer_no различает независимые ответы на одну и ту же подсказку."""
        k = self._key(prompt, system, answer_no, temperature, top_p)
        f = self.cache_dir / f"{k}.json"
        if f.exists():
            with self._lock:
                self.cache_hits += 1
            return json.loads(f.read_text(encoding="utf-8"))["text"]
        if self._fatal:
            raise RuntimeError(self._fatal)
        if self.spent >= self.budget:
            raise BudgetExceeded(
                f"Потолок расходов {self.budget:.2f} $ достигнут (потрачено {self.spent:.4f} $). "
                "Поднять его можно флагом --budget."
            )
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "usage": {"include": True},
            # Без этого «думающие» модели тратят весь лимит ответа на скрытые размышления
            # и возвращают пустой текст.
            "reasoning": getattr(self, "reasoning", None) or {"enabled": False},
        }
        if top_p is not None:
            payload["top_p"] = top_p
        text, cost, data = "", 0.0, {}
        for _ in range(2):  # пустой ответ — один повтор
            data = self._transport(payload)
            if "choices" not in data:
                raise RuntimeError(f"Неожиданный ответ OpenRouter: {json.dumps(data, ensure_ascii=False)[:500]}")
            text = (data["choices"][0]["message"].get("content") or "").strip()
            cost += float((data.get("usage") or {}).get("cost") or 0.0)
            if text:
                break
        if not text:
            with self._lock:
                self.spent += cost
            raise EmptyAnswer(f"Модель {self.model} дважды вернула пустой ответ. Попробуйте другую модель: --model.")
        with self._lock:
            self.spent += cost
            self.calls += 1
        f.write_text(
            json.dumps({"text": text, "cost": cost, "id": data.get("id")}, ensure_ascii=False),
            encoding="utf-8",
        )
        return text

    def summary(self):
        return f"вызовов: {self.calls}, из кэша: {self.cache_hits}, потрачено: {self.spent:.4f} $ (потолок {self.budget:.2f} $)"


def fetch_models():
    """Публичный каталог моделей OpenRouter (ключ не нужен)."""
    req = urllib.request.Request(MODELS_URL, headers={"User-Agent": "lore-generator"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))["data"]
