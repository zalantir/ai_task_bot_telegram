import os
import requests
import pytest

from ai_services.llm import OllamaLLM
from ai_services.utils.parsing import validate_task_schema

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")


def is_ollama_up() -> bool:
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=1)
        return r.status_code == 200
    except requests.exceptions.RequestException:
        return False


@pytest.mark.integration
@pytest.mark.slow
def test_ollama_real_returns_valid_json_object():
    if not is_ollama_up():
        pytest.skip("Ollama is not running")

    llm = OllamaLLM()

    tasks = llm.extract_tasks("Купить молоко. Завтра в 12:00 сходить в кино.")

    assert isinstance(tasks, list)
    assert len(tasks) >= 1

    for task in tasks:
        validate_task_schema(task)
        assert isinstance(task["text"], str)

