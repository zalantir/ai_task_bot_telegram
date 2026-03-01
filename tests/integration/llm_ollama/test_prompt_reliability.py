import os
import re
import requests
import pytest

from ai_services.llm import OllamaLLM


pytestmark = [pytest.mark.integration, pytest.mark.slow]

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")

ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\+\d{2}:\d{2})?$")
ALLOWED_PRIORITY = {"high", "low", None}
ALLOWED_CONTEXT = {
    "home",
    "work",
    "personal",
    "finance",
    "health",
    "shopping",
    "study",
    "other",
    None,
}
ALLOWED_TIME_PRECISION = {"exact", "range", "fuzzy", None}
REQUIRED_KEYS = {
    "text",
    "priority",
    "context",
    "time_start",
    "time_end",
    "time_precision",
    "time_hint",
}


def is_ollama_up() -> bool:
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=1)
        return r.status_code == 200
    except requests.exceptions.RequestException:
        return False


def _assert_iso_or_none(value):
    if value is None:
        return
    assert isinstance(value, str)
    assert ISO_RE.match(value)


def _assert_task_schema(task):
    assert REQUIRED_KEYS.issubset(task.keys())

    assert isinstance(task["text"], str)
    assert task["text"].strip()

    assert task["priority"] in ALLOWED_PRIORITY
    assert task["context"] in ALLOWED_CONTEXT
    assert task["time_precision"] in ALLOWED_TIME_PRECISION

    assert task["time_hint"] is None or isinstance(task["time_hint"], str)

    _assert_iso_or_none(task["time_start"])
    _assert_iso_or_none(task["time_end"])

    if task["time_precision"] == "exact":
        assert task["time_start"] is not None
        assert task["time_end"] is None
    elif task["time_precision"] == "range":
        assert task["time_start"] is not None
        assert task["time_end"] is not None
    elif task["time_precision"] == "fuzzy":
        assert task["time_start"] is None
        assert task["time_end"] is None
        assert isinstance(task["time_hint"], str)
        assert task["time_hint"].strip()


def _assert_any_task_matches(tasks, **conditions):
    assert any(
        all(task.get(key) == value for key, value in conditions.items())
        for task in tasks
    )


@pytest.mark.parametrize(
    "text,min_tasks",
    [
        ("Купить молоко. Завтра в 12:00 сходить в кино.", 2),
        ("В понедельник с 10 до 12 созвон с клиентом. Вечером тренировка.", 2),
        ("Срочно оплатить счет за интернет.", 1),
        ("Заказать продукты домой.", 1),
    ],
)
def test_prompt_reliability_schema_and_min_tasks(text, min_tasks):
    if not is_ollama_up():
        pytest.skip("Ollama is not running")

    llm = OllamaLLM()
    tasks = llm.extract_tasks(text)

    assert isinstance(tasks, list)
    assert len(tasks) >= min_tasks

    for task in tasks:
        _assert_task_schema(task)


def test_prompt_reliability_expected_signals():
    if not is_ollama_up():
        pytest.skip("Ollama is not running")

    llm = OllamaLLM()

    tasks = llm.extract_tasks("Срочно оплатить налог. потом купить хлеб.")
    _assert_any_task_matches(tasks, priority="high")
    _assert_any_task_matches(tasks, priority="low")

    tasks = llm.extract_tasks("В понедельник с 10 до 12 встреча с командой. Вечером спортзал.")
    _assert_any_task_matches(tasks, time_precision="range")
    _assert_any_task_matches(tasks, time_precision="fuzzy")

    tasks = llm.extract_tasks("Заказать продукты и купить молоко.")
    _assert_any_task_matches(tasks, context="shopping")
