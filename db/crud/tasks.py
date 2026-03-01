from __future__ import annotations

from datetime import datetime
from typing import Any, Iterable

from sqlalchemy import select, desc
from sqlalchemy.orm import Session

from db.models.task import Task

PRIORITY_TO_RANK = {"low": 1, "medium": 2, "high": 3}


def normalize_priority(priority: str | None) -> tuple[str, int]:
    p = priority if priority in ("low", "medium", "high") else "medium"
    return p, PRIORITY_TO_RANK[p]


def _parse_dt(value: Any) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    if isinstance(value, str) and value.strip():
        return datetime.fromisoformat(value)
    return None


def create_tasks(
        session: Session,
        user_id: int,
        note_id: int | None,
        tasks_from_llm: Iterable[dict[str, Any]],
) -> list[Task]:
    tasks: list[Task] = []
    for task in tasks_from_llm:
        priority, priority_rank = normalize_priority(task.get("priority"))
        tasks.append(
            Task(
                user_id=user_id,
                note_id=note_id,
                text=task["text"].strip(),
                context=task.get("context"),
                priority=priority,
                priority_rank=priority_rank,
                status="open",
                time_start=_parse_dt(task.get("time_start")),
                time_end=_parse_dt(task.get("time_end")),
                time_precision=task.get("time_precision"),
                time_hint=task.get("time_hint"),
            )
        )

    if tasks:
        session.add_all(tasks)
        session.flush()
    return tasks


def get_task_by_id(session: Session, user_id: int, task_id: int) -> Task | None:
    return session.execute(
        select(Task).where(Task.id == task_id, Task.user_id == user_id)
    ).scalar_one_or_none()


def delete_task(session: Session, user_id: int, task_id: int) -> bool:
    task = get_task_by_id(session, user_id=user_id, task_id=task_id)
    if task is None:
        return False
    session.delete(task)
    return True


def update_task_fields(session: Session, task: Task, **fields: Any) -> Task:
    if "priority" in fields:
        priority, priority_rank = normalize_priority(fields.pop("priority"))
        task.priority = priority
        task.priority_rank = priority_rank

    if "context" in fields:
        context = fields.pop("context")
        task.context = context if context else None

    if "time_start" in fields:
        task.time_start = _parse_dt(fields.pop("time_start"))

    if "time_end" in fields:
        task.time_end = _parse_dt(fields.pop("time_end"))

    if "time_precision" in fields:
        tp = fields.pop("time_precision")
        task.time_precision = tp if tp else None
        if tp is None:
            task.time_start = None
            task.time_end = None
            task.time_hint = None

    if "time_hint" in fields:
        hint = fields.pop("time_hint")
        task.time_hint = hint if hint else None

    if "text" in fields:
        text = fields.pop("text")
        task.text = text.strip() if text else task.text

    if "status" in fields:
        task.status = fields.pop("status")

    for key, value in fields.items():
        setattr(task, key, value)

    session.add(task)
    session.flush()
    return task


def list_tasks_by_priority(session: Session, user_id: int) -> list[Task]:
    return list(
        session.execute(
            select(Task)
            .where(Task.user_id == user_id)
            .order_by(desc(Task.priority_rank), desc(Task.created_at))
        ).scalars()
    )
