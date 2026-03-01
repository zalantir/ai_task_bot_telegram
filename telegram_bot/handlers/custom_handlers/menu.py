import logging
import telebot

from telegram_bot.loader import bot
from db.session import SessionLocal
from db.crud.users import get_or_create_user, get_user_settings, update_user_settings
from db.crud.tasks import list_tasks_by_priority
from telegram_bot.keyboards.reply import kb_main_menu
from telegram_bot.keyboards.inline.inline_kbs import (
    kb_task_actions,
    kb_settings_menu,
    kb_settings_language,
)
from telegram_bot.states import SettingsStates
from telegram_bot.utils.render import render_task
from telegram_bot.utils.i18n import language_label, menu_label, normalize_language, t

logger = logging.getLogger(__name__)


def _render_settings_text(settings, language: str) -> str:
    tz = settings.timezone or "—"
    return "\n".join([
        t(language, "settings_title"),
        t(language, "settings_language", language_name=language_label(language, settings.language)),
        t(language, "settings_timezone", tz=tz),
    ])


def _task_to_dict(task) -> dict:
    return {
        "text": task.text,
        "priority": task.priority,
        "context": task.context,
        "time_precision": task.time_precision,
        "time_start": task.time_start,
        "time_end": task.time_end,
        "time_hint": task.time_hint,
    }


@bot.message_handler(commands=["menu"])
def bot_menu(message: telebot.types.Message):
    session = SessionLocal()
    try:
        user = get_or_create_user(session, telegram_id=message.from_user.id)
        settings = get_user_settings(session, user_id=user.id)
        language = normalize_language(settings.language if settings else None)
        bot.send_message(message.chat.id, t(language, "main_menu"), reply_markup=kb_main_menu(language))
    finally:
        session.close()


@bot.message_handler(func=lambda m: m.text in {menu_label("ru", "tasks"), menu_label("en", "tasks")})
def bot_list_tasks(message: telebot.types.Message):
    language = "ru"
    session = SessionLocal()
    try:
        user = get_or_create_user(session, telegram_id=message.from_user.id)
        settings = get_user_settings(session, user_id=user.id)
        language = normalize_language(settings.language if settings else None)
        tasks = list_tasks_by_priority(session, user_id=user.id)
        if not tasks:
            bot.send_message(message.chat.id, t(language, "tasks_empty"))
            return

        for task in tasks:
            text = render_task(_task_to_dict(task), task_id=task.id, status=task.status, language=language)
            bot.send_message(
                message.chat.id,
                text,
                reply_markup=kb_task_actions(task.id, language=language),
                disable_web_page_preview=True,
            )
    except Exception as e:
        logger.exception("Failed to list tasks: %s", e)
        bot.send_message(message.chat.id, t(language, "tasks_list_error"))
    finally:
        session.close()


@bot.message_handler(func=lambda m: m.text in {menu_label("ru", "settings"), menu_label("en", "settings")})
def bot_settings(message: telebot.types.Message):
    language = "ru"
    session = SessionLocal()
    try:
        user = get_or_create_user(session, telegram_id=message.from_user.id)
        settings = get_user_settings(session, user_id=user.id)
        if settings is None:
            settings = update_user_settings(session, user_id=user.id)
            session.commit()
        language = normalize_language(settings.language)
        text = _render_settings_text(settings, language)
        bot.send_message(message.chat.id, text, reply_markup=kb_settings_menu(language))
    except Exception as e:
        session.rollback()
        logger.exception("Failed to show settings: %s", e)
        bot.send_message(message.chat.id, t(language, "settings_load_error"))
    finally:
        session.close()


@bot.callback_query_handler(func=lambda c: c.data.startswith("settings:"))
def on_settings_callback(call: telebot.types.CallbackQuery):
    parts = call.data.split(":")
    language = "ru"
    session = SessionLocal()
    try:
        action = parts[1]
        user = get_or_create_user(session, telegram_id=call.from_user.id)

        if action == "back":
            settings = get_user_settings(session, user_id=user.id)
            if settings is None:
                settings = update_user_settings(session, user_id=user.id)
                session.commit()
            language = normalize_language(settings.language)
            text = _render_settings_text(settings, language)
            bot.edit_message_text(
                text,
                call.message.chat.id,
                call.message.message_id,
                reply_markup=kb_settings_menu(language),
            )
            return

        if action == "language":
            if len(parts) >= 3 and parts[2] == "set":
                lang = parts[3]
                settings = update_user_settings(session, user_id=user.id, language=lang)
                session.commit()
                language = normalize_language(settings.language)
                text = _render_settings_text(settings, language)
                bot.edit_message_text(
                    text,
                    call.message.chat.id,
                    call.message.message_id,
                    reply_markup=kb_settings_menu(language),
                )
                return

            settings = get_user_settings(session, user_id=user.id)
            language = normalize_language(settings.language if settings else None)
            bot.edit_message_reply_markup(
                call.message.chat.id,
                call.message.message_id,
                reply_markup=kb_settings_language(language),
            )
            return

        if action == "timezone":
            settings = get_user_settings(session, user_id=user.id)
            language = normalize_language(settings.language if settings else None)
            bot.set_state(call.from_user.id, SettingsStates.timezone, call.message.chat.id)
            bot.add_data(
                call.from_user.id,
                call.message.chat.id,
                settings_message_id=call.message.message_id,
            )
            prompt = bot.send_message(call.message.chat.id, t(language, "settings_timezone_prompt"))
            bot.add_data(
                call.from_user.id,
                call.message.chat.id,
                prompt_message_id=prompt.message_id,
            )
            return

    except Exception as e:
        session.rollback()
        logger.exception("Failed to update settings: %s", e)
        bot.answer_callback_query(call.id, t(language, "settings_update_error"), show_alert=True)
    finally:
        session.close()


@bot.message_handler(state=SettingsStates.timezone)
def on_timezone_input(message: telebot.types.Message):
    session = SessionLocal()
    try:
        data = bot.retrieve_data(message.from_user.id, message.chat.id)
        settings_message_id = data.get("settings_message_id")
        prompt_message_id = data.get("prompt_message_id")

        user = get_or_create_user(session, telegram_id=message.from_user.id)
        value = message.text.strip()
        tz_value = None if value.lower() in ("нет", "none", "null") else value

        settings = update_user_settings(session, user_id=user.id, timezone=tz_value)
        session.commit()

        language = normalize_language(settings.language)
        text = _render_settings_text(settings, language)
        bot.edit_message_text(
            text,
            message.chat.id,
            settings_message_id,
            reply_markup=kb_settings_menu(language),
        )

        if prompt_message_id:
            bot.delete_message(message.chat.id, prompt_message_id)
        bot.delete_message(message.chat.id, message.message_id)
    finally:
        bot.delete_state(message.from_user.id, message.chat.id)
        session.close()
