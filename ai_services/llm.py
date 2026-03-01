import os
import time
import hashlib
import logging
from abc import abstractmethod, ABC
from collections import deque
from typing import List, Dict, Optional, Any
import requests
from datetime import datetime, timezone
from cachetools import TTLCache
from ai_services.utils.parsing import parse_tasks_json, validate_task_schema, normalize_task

logger = logging.getLogger(__name__)

# Settings from environment
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b-instruct-q4_K_M")
OLLAMA_TIMEOUT_SECONDS = int(os.getenv("OLLAMA_TIMEOUT_SECONDS", 120))
LLM_MAX_CHARS = int(os.getenv("LLM_MAX_CHARS", 2000))
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", 300))
MAX_CACHE_ITEMS = int(os.getenv("MAX_CACHE_ITEMS", 200))
REQUESTS_PER_MINUTE = int(os.getenv("REQUESTS_PER_MINUTE", 30))


class BaseLLM(ABC):
    @abstractmethod
    def extract_tasks(self, text: str, language: str = "ru") -> List[Dict[str, Any]]:
        """Extract tasks from raw text."""
        pass


class RateLimitError(RuntimeError):
    pass


class GuardedLLM(BaseLLM):
    def __init__(self, base: BaseLLM):
        self.base = base
        self._calls = deque(maxlen=REQUESTS_PER_MINUTE * 2)
        self._cache: TTLCache = TTLCache(maxsize=MAX_CACHE_ITEMS, ttl=CACHE_TTL_SECONDS)

    def _check_rate_limit(self) -> None:
        now = time.time()
        # drop entries older than 60s
        while self._calls and now - self._calls[0] > 60:
            self._calls.popleft()
        # check len of the remainder
        if len(self._calls) >= REQUESTS_PER_MINUTE:
            raise RateLimitError("Too many requests. Slow down.")
        self._calls.append(now)

    @staticmethod
    def _trim(text: str) -> str:
        """Rough text trimming according to limits"""
        if LLM_MAX_CHARS and len(text) > LLM_MAX_CHARS:
            logger.warning(f"Input trimmed from {len(text)} to {LLM_MAX_CHARS} chars")
            return text[:LLM_MAX_CHARS]
        return text

    def _cache_set(self, method: str, text: str, language: str, value: Any) -> None:
        key = (method, language, hashlib.sha256(text.encode("utf-8")).hexdigest())
        self._cache[key] = value

    def _cache_get(self, method: str, text: str, language: str):
        key = (method, language, hashlib.sha256(text.encode("utf-8")).hexdigest())
        return self._cache.get(key)

    def extract_tasks(self, text: str, language: str = "ru") -> List[Dict[str, Any]]:
        """Protective wrapper for task extraction """
        self._check_rate_limit()
        text = self._trim(text)
        language = _normalize_language(language)
        cached = self._cache_get("extract_tasks", text, language)
        if cached is not None:
            return cached
        result = self.base.extract_tasks(text, language=language)
        self._cache_set("extract_tasks", text, language, result)
        return result


TASKS_SCHEMA = {
    "type": "object",
    "properties": {
        "tasks": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "text": {"type": "string"},
                    "priority": {"type": ["string", "null"], "enum": ["high", "low", None]},
                    "context": {"type": ["string", "null"],
                                "enum": ["home", "work", "personal", "finance", "health", "shopping", "study", "other",
                                         None]},
                    "time_start": {"type": ["string", "null"]},
                    "time_end": {"type": ["string", "null"]},
                    "time_precision": {"type": ["string", "null"], "enum": ["exact", "range", "fuzzy", None]},
                    "time_hint": {"type": ["string", "null"]}
                },
                "required": ["text", "priority", "context", "time_start", "time_end", "time_precision", "time_hint"],
                "additionalProperties": False
            }
        }
    },
    "required": ["tasks"],
    "additionalProperties": False
}


class OllamaLLM(BaseLLM):
    # not static for the future
    def _call(self, prompt: str) -> Dict[str, Any]:
        """Request to LLM"""
        logger.warning("OLLAMA_URL=%r OLLAMA_MODEL=%r", OLLAMA_URL, OLLAMA_MODEL)

        url = f"{OLLAMA_URL}/api/generate"
        logger.warning("POST %s", url)
        payload = {
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "format": TASKS_SCHEMA,
            "options": {"temperature": 0},
        }
        r = requests.post(url, json=payload, timeout=OLLAMA_TIMEOUT_SECONDS)
        r.raise_for_status()
        out = r.json()
        return out

    def extract_tasks(self, text: str, language: str = "ru") -> List[Dict[str, Optional[str]]]:
        """Extract tasks from text using a language-specific prompt."""
        now = datetime.now().astimezone().isoformat(timespec="seconds")
        prompt = _build_prompt(text=text, now=now, language=language)
        out = self._call(prompt)
        raw = out["response"].strip()
        tasks = parse_tasks_json(raw)
        normalized = []
        for task in tasks:
            task = normalize_task(task)
            validate_task_schema(task)
            normalized.append(task)
        return normalized


_LLM: Optional[BaseLLM] = None


def get_llm() -> BaseLLM:
    global _LLM
    if _LLM is None:
        _LLM = GuardedLLM(OllamaLLM())
    return _LLM


def _normalize_language(language: str | None) -> str:
    return "en" if language == "en" else "ru"


def _build_prompt(text: str, now: str, language: str) -> str:
    language = _normalize_language(language)
    if language == "en":
        return f"""
You are a task parser. Extract tasks from English text.

Rules:
- All values except "text" and "time_hint" must be in English.
- If data is missing, use null. Do NOT invent dates/times.

EXTRACTION RULES:
1) One meaningful phrase = one task.

2) Priority:
- high: contains words like "urgent", "important", "critical", "ASAP"
- low: contains words like "later", "someday", "not urgent"
- otherwise null (do NOT set medium automatically)

3) Context:
- shopping: buy/order/groceries
- work: work/project/call/meeting/client
- home: home/cleaning/repair
- study: study/course/homework/read
- finance: pay/bill/bank/taxes
- health: doctor/tests/pharmacy/workout
- personal: movie/meeting/family/friends
- otherwise other

4) Time:
- Exact date/time ("tomorrow at 12:00", "Feb 15", "Monday at 18")
  → time_start = ISO 8601, time_precision="exact"
- Range ("from 10 to 12", "between 5 and 7")
  → time_start and time_end, time_precision="range"
- Fuzzy time ("this week", "by the weekend", "in the evening")
  → do NOT set ISO dates; set only time_hint and time_precision="fuzzy"
- No time → all time_* = null

Current date and time: {now}

Text:
<<<
{text}
>>>
"""

    return f"""
Ты — парсер задач. Извлеки задачи из русского текста.

Правила:
- Все значения, кроме "text" и "time_hint", должны быть на английском.
- Если данных нет — ставь null. НЕ выдумывай даты/время.

ПРАВИЛА ИЗВЛЕЧЕНИЯ:
1) Одна смысловая фраза = одна задача.

2) Priority:
- high: если есть слова "срочно", "важно", "критично", "ASAP"
- low: если есть слова "потом", "когда-нибудь", "не срочно"
- иначе null (НЕ ставь medium автоматически)

3) Context:
- shopping: купить/заказать/продукты
- work: работа/проект/созвон/митинг/клиент
- home: дом/уборка/ремонт
- study: учёба/курс/дз/прочитать
- finance: оплатить/счёт/банк/налоги
- health: врач/анализы/аптека/тренировка
- personal: кино/встреча/семья/друзья
- иначе other

4) Время:
- Если есть точная дата/время ("завтра в 12:00", "15 февраля", "в понедельник в 18")
    → time_start = ISO 8601, time_precision="exact"
- Если есть диапазон ("с 10 до 12", "между 5 и 7")
    → time_start и time_end, time_precision="range"
- Если время расплывчатое ("на неделе", "к выходным", "вечером")
    → НЕ ставь ISO даты, заполни только time_hint и time_precision="fuzzy"
- Если времени нет → все time_* = null

Текущая дата и время: {now}

Текст:
<<<
{text}
>>>
"""
