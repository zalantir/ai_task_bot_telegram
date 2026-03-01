import logging
import telebot

from telegram_bot.loader import bot  # noqa
from ai_services.llm import get_llm, OLLAMA_MODEL
from ai_services.whisper import transcribe_voice_bytes
from db.session import SessionLocal
from db.crud.users import get_or_create_user, get_user_settings
from db.crud.notes import create_note
from db.crud.tasks import (
    create_tasks,
    delete_task,
    get_task_by_id,
    update_task_fields,
)
from telegram_bot.keyboards.inline.inline_kbs import (
    kb_task_actions,
    kb_task_status_menu,
)
from telegram_bot.utils.render import render_task
from telegram_bot.utils.i18n import normalize_language, t

logger = logging.getLogger(__name__)


def _get_user_language(telegram_id: int) -> str:
    session = SessionLocal()
    try:
        user = get_or_create_user(session, telegram_id=telegram_id)
        settings = get_user_settings(session, user_id=user.id)
        session.commit()
        return normalize_language(settings.language if settings else None)
    except Exception:
        session.rollback()
        return "ru"
    finally:
        session.close()


def _process_text_to_tasks(
    message: telebot.types.Message,
    raw_text: str,
    source: str,
    language: str | None = None,
) -> None:
    raw_text = raw_text.strip()
    if language is None:
        language = _get_user_language(message.from_user.id)
    if not raw_text:
        bot.send_message(message.chat.id, t(language, "voice_empty"))
        return

    session = SessionLocal()
    try:
        # 1) user
        user = get_or_create_user(session, telegram_id=message.from_user.id)

        # 2) LLM parse (can return 0..N tasks)
        llm = get_llm()
        parsed_tasks: list[dict] = llm.extract_tasks(raw_text, language=language)

        # 3) Always store the note
        note = create_note(
            session=session,
            user_id=user.id,
            source=source,
            raw_text=raw_text,
            llm_model=OLLAMA_MODEL,
            llm_prompt_version="v2",
        )

        if not parsed_tasks:
            session.commit()
            bot.send_message(message.chat.id, t(language, "no_tasks_found"))
            return

        # 4) Bulk insert via create_tasks()
        created_tasks = create_tasks(
            session=session,
            user_id=user.id,
            note_id=note.id,
            tasks_from_llm=parsed_tasks,
        )

        # 5) Send one task per message (same order as parsed_tasks)
        for t_dict, db_task in zip(parsed_tasks, created_tasks):
            text = render_task(t_dict, task_id=db_task.id, status=db_task.status, language=language)
            bot.send_message(
                message.chat.id,
                text,
                reply_markup=kb_task_actions(db_task.id, language=language),
                disable_web_page_preview=True,
            )

        session.commit()

        if len(created_tasks) > 1:
            bot.send_message(message.chat.id, t(language, "created_tasks_count", count=str(len(created_tasks))))

    except Exception as e:
        session.rollback()
        logger.exception("Failed to parse/save tasks: %s", e)
        bot.send_message(message.chat.id, t(language, "parse_save_error"))
    finally:
        session.close()


@bot.message_handler(
    content_types=["text"],
    func=lambda m: not m.text.startswith("/"),
)
def any_text_to_tasks(message: telebot.types.Message):
    _process_text_to_tasks(message, message.text, "text")


@bot.message_handler(content_types=["voice"])
def any_voice_to_tasks(message: telebot.types.Message):
    language = _get_user_language(message.from_user.id)

    try:
        file_info = bot.get_file(message.voice.file_id)
        file_bytes = bot.download_file(file_info.file_path)
        raw_text = transcribe_voice_bytes(file_bytes, language=language)
    except Exception as e:
        logger.exception("Failed to transcribe voice: %s", e)
        bot.send_message(message.chat.id, t(language, "voice_transcription_failed"))
        return

    _process_text_to_tasks(message, raw_text, "voice", language)

@bot.callback_query_handler(func=lambda c: c.data.startswith("task:delete:"))
def on_task_delete(call: telebot.types.CallbackQuery):
    task_id = int(call.data.split(":")[-1])
    language = "ru"
    session = SessionLocal()
    try:
        user = get_or_create_user(session, telegram_id=call.from_user.id)
        settings = get_user_settings(session, user_id=user.id)
        language = normalize_language(settings.language if settings else None)
        if delete_task(session, user_id=user.id, task_id=task_id):
            session.commit()
            bot.delete_message(call.message.chat.id, call.message.message_id)
        else:
            bot.answer_callback_query(call.id, t(language, "task_not_found"), show_alert=False)
    except Exception as e:
        session.rollback()
        logger.exception("Failed to delete task: %s", e)
        bot.answer_callback_query(call.id, t(language, "delete_error"), show_alert=True)
    finally:
        session.close()

@bot.callback_query_handler(func=lambda c: c.data.startswith("task:status:"))
def on_task_status(call: telebot.types.CallbackQuery):
    parts = call.data.split(":")
    language = "ru"
    session = SessionLocal()
    try:
        user = get_or_create_user(session, telegram_id=call.from_user.id)
        settings = get_user_settings(session, user_id=user.id)
        language = normalize_language(settings.language if settings else None)
        action = parts[2]
        if action == "back":
            task_id = int(parts[3])
            bot.edit_message_reply_markup(
                call.message.chat.id,
                call.message.message_id,
                reply_markup=kb_task_actions(task_id, language=language),
            )
            return

        if action == "set":
            status_value = parts[3]
            task_id = int(parts[4])
            task = get_task_by_id(session, user_id=user.id, task_id=task_id)
            if not task:
                bot.answer_callback_query(call.id, t(language, "task_not_found"), show_alert=False)
                return
            update_task_fields(session, task, status=status_value)
            session.commit()
            text = render_task(
                {
                    "text": task.text,
                    "priority": task.priority,
                    "context": task.context,
                    "time_precision": task.time_precision,
                    "time_start": task.time_start,
                    "time_end": task.time_end,
                    "time_hint": task.time_hint,
                },
                task_id=task.id,
                status=task.status,
                language=language,
            )
            bot.edit_message_text(
                text,
                call.message.chat.id,
                call.message.message_id,
                reply_markup=kb_task_status_menu(task.id, language=language),
                disable_web_page_preview=True,
            )
            return

        task_id = int(parts[2])
        bot.edit_message_reply_markup(
            call.message.chat.id,
            call.message.message_id,
            reply_markup=kb_task_status_menu(task_id, language=language),
        )
    except Exception as e:
        session.rollback()
        logger.exception("Failed to change status: %s", e)
        bot.answer_callback_query(call.id, t(language, "status_change_error"), show_alert=True)
    finally:
        session.close()
