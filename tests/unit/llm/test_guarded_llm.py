import pytest

import ai_services.llm as llm_module
from ai_services.llm import GuardedLLM, RateLimitError, BaseLLM


pytestmark = pytest.mark.unit


class DummyLLM(BaseLLM):
    def __init__(self):
        self.calls = []

    def extract_tasks(self, text: str, language: str = "ru"):
        self.calls.append((text, language))
        return [{"text": text}]


def test_guardedllm_cache_prevents_duplicate_calls(monkeypatch):
    monkeypatch.setattr(llm_module, "REQUESTS_PER_MINUTE", 1000)
    base = DummyLLM()
    guarded = GuardedLLM(base)

    out1 = guarded.extract_tasks("купить молоко")
    out2 = guarded.extract_tasks("купить молоко")

    assert base.calls == [("купить молоко", "ru")]
    assert out1 == out2


def test_guardedllm_trims_and_caches_by_trimmed_text(monkeypatch):
    monkeypatch.setattr(llm_module, "REQUESTS_PER_MINUTE", 1000)
    monkeypatch.setattr(llm_module, "LLM_MAX_CHARS", 5)

    base = DummyLLM()
    guarded = GuardedLLM(base)

    text = "123456789"
    out1 = guarded.extract_tasks(text)
    out2 = guarded.extract_tasks(text)

    assert base.calls == [("12345", "ru")]
    assert out1 == out2


def test_guardedllm_rate_limit_blocks_excess(monkeypatch):
    monkeypatch.setattr(llm_module, "REQUESTS_PER_MINUTE", 2)
    monkeypatch.setattr(llm_module.time, "time", lambda: 0.0)

    base = DummyLLM()
    guarded = GuardedLLM(base)

    guarded.extract_tasks("a")
    guarded.extract_tasks("b")

    with pytest.raises(RateLimitError):
        guarded.extract_tasks("c")


def test_guardedllm_rate_limit_resets_after_window(monkeypatch):
    monkeypatch.setattr(llm_module, "REQUESTS_PER_MINUTE", 1)

    base = DummyLLM()
    guarded = GuardedLLM(base)

    monkeypatch.setattr(llm_module.time, "time", lambda: 0.0)
    guarded.extract_tasks("a")

    monkeypatch.setattr(llm_module.time, "time", lambda: 61.0)
    guarded.extract_tasks("b")

    assert base.calls == [("a", "ru"), ("b", "ru")]
