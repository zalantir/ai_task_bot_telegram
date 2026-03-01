import pytest
import json

from ai_services.utils.parsing import parse_tasks_json, validate_task_schema


pytestmark = pytest.mark.unit


def test_parse_tasks_json_ok_single():
    raw = """
    {
      "tasks": [
        {"text": "купить молоко"}
      ]
    }
    """
    tasks = parse_tasks_json(raw)
    assert isinstance(tasks, list)
    assert tasks == [{"text": "купить молоко"}]


def test_parse_tasks_json_ok_multiple():
    raw = """
    {
      "tasks": [
        {"text": "купить молоко"},
        {"text": "сходить в кино"}
      ]
    }
    """
    tasks = parse_tasks_json(raw)
    assert len(tasks) == 2
    assert tasks[0]["text"] == "купить молоко"
    assert tasks[1]["text"] == "сходить в кино"


def test_parse_tasks_json_invalid_json_raises():
    raw = '{"tasks": ['  # broken JSON
    with pytest.raises(json.JSONDecodeError):
        parse_tasks_json(raw)


def test_parse_tasks_json_root_not_object():
    raw = '["not a dict"]'
    with pytest.raises(ValueError, match="Invalid JSON schema"):
        parse_tasks_json(raw)


def test_parse_tasks_json_missing_tasks_key():
    raw = '{"foo": 1}'
    with pytest.raises(ValueError, match="Invalid JSON schema"):
        parse_tasks_json(raw)


def test_parse_tasks_json_tasks_not_list():
    raw = '{"tasks": {"text": "купить молоко"}}'
    with pytest.raises(ValueError, match="tasks must be a list"):
        parse_tasks_json(raw)


def test_validate_task_schema_ok_minimal():
    validate_task_schema({"text": "купить молоко"})  # should not raise


def test_validate_task_schema_not_object():
    with pytest.raises(ValueError, match="Task must be an object"):
        validate_task_schema("oops")  # type: ignore[arg-type]


def test_validate_task_schema_missing_text():
    with pytest.raises(ValueError, match="Task missing text"):
        validate_task_schema({"priority": "high"})


def test_validate_task_schema_text_not_string():
    with pytest.raises(ValueError, match="Task.text must be non-empty"):
        validate_task_schema({"text": 123})  # type: ignore[arg-type]


def test_validate_task_schema_text_empty():
    with pytest.raises(ValueError, match="Task.text must be non-empty"):
        validate_task_schema({"text": ""})


def test_validate_task_schema_text_spaces_only():
    with pytest.raises(ValueError, match="Task.text must be non-empty"):
        validate_task_schema({"text": "   "})


def test_parse_then_validate_all_tasks():
    raw = """
    {
      "tasks": [
        {"text": "купить молоко"},
        {"text": "сходить в кино"}
      ]
    }
    """
    tasks = parse_tasks_json(raw)
    for t in tasks:
        validate_task_schema(t)
