from telegram_bot.utils.i18n import (
    context_label,
    priority_label,
    status_label,
    t,
)


def render_task(
    task: dict,
    task_id: int | None = None,
    status: str | None = None,
    language: str = "ru",
) -> str:
    """Render task for the UI."""
    text = task.get("text")
    priority = task.get("priority")
    context = task.get("context")
    tp = task.get("time_precision")
    ts = task.get("time_start")
    te = task.get("time_end")
    hint = task.get("time_hint")

    parts = [f"📝 {text}"]

    if status:
        label = status_label(language, status) or status
        parts.append(f"📍 {t(language, 'status_label')}: {label}")

    if priority:
        label = priority_label(language, priority) or priority
        parts.append(f"⚡ {t(language, 'priority_label')}: {label}")
    if context:
        label = context_label(language, context) or context
        parts.append(f"📌 {t(language, 'context_label')}: {label}")

    if tp == "exact" and ts:
        parts.append(f"⏰ {t(language, 'when_label')}: {ts}")
    elif tp == "range" and ts and te:
        parts.append(f"⏱ {t(language, 'range_label')}: {ts} — {te}")
    elif tp == "fuzzy" and hint:
        parts.append(f"🕒 {t(language, 'time_label')}: {hint}")

    return "\n".join(parts)
