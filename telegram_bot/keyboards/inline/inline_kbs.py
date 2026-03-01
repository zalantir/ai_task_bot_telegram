from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

from telegram_bot.utils.i18n import button_label, status_label


def kb_task_actions(task_id: int, language: str = "ru") -> InlineKeyboardMarkup:
    """Inline keyboard with task actions."""
    kb = InlineKeyboardMarkup(row_width=3)
    kb.add(
        InlineKeyboardButton(button_label(language, "delete"), callback_data=f"task:delete:{task_id}"),
        InlineKeyboardButton(button_label(language, "status"), callback_data=f"task:status:{task_id}"),
    )
    return kb


def kb_task_status_menu(task_id: int, language: str = "ru") -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton(status_label(language, "open"), callback_data=f"task:status:set:open:{task_id}"),
        InlineKeyboardButton(status_label(language, "in_progress"), callback_data=f"task:status:set:in_progress:{task_id}"),
        InlineKeyboardButton(status_label(language, "done"), callback_data=f"task:status:set:done:{task_id}"),
        InlineKeyboardButton(status_label(language, "canceled"), callback_data=f"task:status:set:canceled:{task_id}"),
        InlineKeyboardButton(button_label(language, "back"), callback_data=f"task:status:back:{task_id}"),
    )
    return kb


def kb_settings_menu(language: str = "ru") -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton(button_label(language, "language"), callback_data="settings:language"),
        InlineKeyboardButton(button_label(language, "timezone"), callback_data="settings:timezone"),
    )
    return kb


def kb_settings_language(language: str = "ru") -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup(row_width=3)
    kb.add(
        InlineKeyboardButton("Русский", callback_data="settings:language:set:ru"),
        InlineKeyboardButton("English", callback_data="settings:language:set:en"),
        InlineKeyboardButton(button_label(language, "back"), callback_data="settings:back"),
    )
    return kb