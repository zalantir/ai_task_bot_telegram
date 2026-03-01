from telebot.types import Message

from telegram_bot.loader import bot
from telegram_bot.keyboards.reply import kb_main_menu
from db.session import SessionLocal
from db.crud.users import get_or_create_user, get_user_settings
from telegram_bot.utils.i18n import normalize_language, t


@bot.message_handler(commands=["start"])
def bot_start(message: Message):
    session = SessionLocal()
    try:
        user = get_or_create_user(session, telegram_id=message.from_user.id)
        settings = get_user_settings(session, user_id=user.id)
        language = normalize_language(settings.language if settings else None)
        bot.reply_to(
            message,
            t(language, "greeting", name=message.from_user.full_name),
            reply_markup=kb_main_menu(language),
        )
    finally:
        session.close()
