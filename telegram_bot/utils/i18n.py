from __future__ import annotations

from typing import Dict

SUPPORTED_LANGUAGES = {"ru", "en"}


def normalize_language(language: str | None) -> str:
    if language in SUPPORTED_LANGUAGES:
        return language
    return "ru"


STRINGS: Dict[str, Dict[str, str]] = {
    "ru": {
        "greeting": "Привет, {name}!",
        "main_menu": "Главное меню",
        "menu_tasks": "Список задач",
        "menu_settings": "Настройки",
        "help_title": "Справка",
        "tasks_empty": "Пока нет задач.",
        "tasks_list_error": "Ошибка при получении задач.",
        "settings_title": "⚙️ Настройки",
        "settings_language": "🌐 Язык: {language_name}",
        "settings_timezone": "🕒 Часовой пояс: {tz}",
        "settings_load_error": "Ошибка при загрузке настроек.",
        "settings_update_error": "Ошибка при изменении настроек",
        "settings_timezone_prompt": "Введите таймзону (например, Europe/Moscow) или 'нет'",
        "parse_save_error": "Ошибка: не смог разобрать/сохранить.",
        "no_tasks_found": "Я не нашёл задач в тексте. Сохранил как заметку ✅",
        "created_tasks_count": "Готово ✅ Создано задач: {count}",
        "voice_transcription_failed": "Ошибка: не смог распознать голосовое сообщение.",
        "voice_empty": "Не удалось распознать речь. Попробуйте ещё раз.",
        "task_not_found": "Задача не найдена",
        "delete_error": "Ошибка при удалении",
        "status_change_error": "Ошибка при смене статуса",
        "status_label": "Статус",
        "priority_label": "Приоритет",
        "context_label": "Контекст",
        "when_label": "Когда",
        "range_label": "Диапазон",
        "time_label": "Время",
    },
    "en": {
        "greeting": "Hi, {name}!",
        "main_menu": "Main menu",
        "menu_tasks": "Task list",
        "menu_settings": "Settings",
        "help_title": "Help",
        "tasks_empty": "No tasks yet.",
        "tasks_list_error": "Failed to load tasks.",
        "settings_title": "⚙️ Settings",
        "settings_language": "🌐 Language: {language_name}",
        "settings_timezone": "🕒 Timezone: {tz}",
        "settings_load_error": "Failed to load settings.",
        "settings_update_error": "Failed to update settings",
        "settings_timezone_prompt": "Enter timezone (e.g., Europe/London) or 'none'",
        "parse_save_error": "Error: failed to parse/save.",
        "no_tasks_found": "No tasks found in the text. Saved as a note ✅",
        "created_tasks_count": "Done ✅ Created tasks: {count}",
        "voice_transcription_failed": "Error: failed to transcribe the voice message.",
        "voice_empty": "Couldn't recognize speech. Please try again.",
        "task_not_found": "Task not found",
        "delete_error": "Failed to delete task",
        "status_change_error": "Failed to change status",
        "status_label": "Status",
        "priority_label": "Priority",
        "context_label": "Context",
        "when_label": "When",
        "range_label": "Range",
        "time_label": "Time",
    },
}

LANGUAGE_NAMES = {
    "ru": {"ru": "Русский", "en": "English"},
    "en": {"ru": "Russian", "en": "English"},
}

STATUS_LABELS = {
    "ru": {
        "open": "Открыта",
        "in_progress": "В процессе",
        "done": "Готово",
        "canceled": "Отменена",
    },
    "en": {
        "open": "Open",
        "in_progress": "In progress",
        "done": "Done",
        "canceled": "Canceled",
    },
}

PRIORITY_LABELS = {
    "ru": {"high": "Высокий", "medium": "Средний", "low": "Низкий"},
    "en": {"high": "High", "medium": "Medium", "low": "Low"},
}

CONTEXT_LABELS = {
    "ru": {
        "home": "Дом",
        "work": "Работа",
        "personal": "Личное",
        "finance": "Финансы",
        "health": "Здоровье",
        "shopping": "Покупки",
        "study": "Учёба",
        "other": "Другое",
    },
    "en": {
        "home": "Home",
        "work": "Work",
        "personal": "Personal",
        "finance": "Finance",
        "health": "Health",
        "shopping": "Shopping",
        "study": "Study",
        "other": "Other",
    },
}

BUTTON_LABELS = {
    "ru": {
        "delete": "Удалить",
        "status": "Статус",
        "back": "⬅️ Назад",
        "language": "Язык",
        "timezone": "Часовой пояс",
    },
    "en": {
        "delete": "Delete",
        "status": "Status",
        "back": "⬅️ Back",
        "language": "Language",
        "timezone": "Timezone",
    },
}

MENU_LABELS = {
    "ru": {"tasks": "Список задач", "settings": "Настройки"},
    "en": {"tasks": "Task list", "settings": "Settings"},
}


def t(language: str, key: str, **kwargs: str) -> str:
    lang = normalize_language(language)
    template = STRINGS[lang][key]
    return template.format(**kwargs)


def language_label(ui_language: str, target_language: str) -> str:
    ui_lang = normalize_language(ui_language)
    target_lang = normalize_language(target_language)
    return LANGUAGE_NAMES[ui_lang][target_lang]


def status_label(language: str, status: str | None) -> str | None:
    if status is None:
        return None
    lang = normalize_language(language)
    return STATUS_LABELS[lang].get(status, status)


def priority_label(language: str, priority: str | None) -> str | None:
    if priority is None:
        return None
    lang = normalize_language(language)
    return PRIORITY_LABELS[lang].get(priority, priority)


def context_label(language: str, context: str | None) -> str | None:
    if context is None:
        return None
    lang = normalize_language(language)
    return CONTEXT_LABELS[lang].get(context, context)


def menu_label(language: str, key: str) -> str:
    lang = normalize_language(language)
    return MENU_LABELS[lang][key]


def button_label(language: str, key: str) -> str:
    lang = normalize_language(language)
    return BUTTON_LABELS[lang][key]


def all_menu_labels() -> set[str]:
    return {value for items in MENU_LABELS.values() for value in items.values()}
