import json
from typing import Any, Dict, List

REQUIRED_KEYS = {
    "text",
    "priority",
    "context",
    "time_start",
    "time_end",
    "time_precision",
    "time_hint",
}

NULL_STRINGS = {"null", "None", ""}

def _nullify(v: Any) -> Any:
    # Convert string "null" values to None
    if isinstance(v, str) and v.strip() in NULL_STRINGS:
        return None
    return v

def normalize_task(task: Dict[str, Any]) -> Dict[str, Any]:
    # Add missing keys
    for key in REQUIRED_KEYS:
        task.setdefault(key, None)

    # Normalize "null" -> None
    for key in REQUIRED_KEYS:
        task[key] = _nullify(task.get(key))

    # Keep time_precision consistent
    ts = task.get("time_start")
    te = task.get("time_end")
    th = task.get("time_hint")

    if te is not None:
        task["time_precision"] = "range"
    elif ts is not None:
        task["time_precision"] = "exact"
    elif th is not None:
        task["time_precision"] = "fuzzy"
    else:
        task["time_precision"] = None

    return task

def parse_tasks_json(raw: str) -> List[Dict[str, Any]]:
    data = json.loads(raw)
    if not isinstance(data, dict) or "tasks" not in data:
        raise ValueError("Invalid JSON schema")
    tasks = data["tasks"]
    if not isinstance(tasks, list):
        raise ValueError("tasks must be a list")
    return tasks

def validate_task_schema(task: Dict[str, Any]) -> None:
    if not isinstance(task, dict):
        raise ValueError("Task must be an object")

    if "text" not in task:
        raise ValueError("Task missing text")

    if not isinstance(task["text"], str) or not task["text"].strip():
        raise ValueError("Task.text must be non-empty")
