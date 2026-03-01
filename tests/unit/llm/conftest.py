import json
import pytest

@pytest.fixture
def valid_response_text():
    return json.dumps({
        "tasks": [
            {
                "text": "купить молоко",
                "priority": None,
                "context": "shopping",
                "status": "in_progress",
                "time_start": None,
                "time_end": None,
                "time_precision": None,
                "time_hint": None
            }
        ]
    }, ensure_ascii=False)
