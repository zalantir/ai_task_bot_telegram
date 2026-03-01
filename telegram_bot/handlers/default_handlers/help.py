from telebot.types import Message

from telegram_bot.config_data.config import COMMANDS
from telegram_bot.loader import bot
from db.session import SessionLocal
from db.crud.users import get_or_create_user, get_user_settings
from telegram_bot.utils.i18n import normalize_language, t


@bot.message_handler(commands=["help"])
def bot_help(message: Message):
    session = SessionLocal()
    try:
        user = get_or_create_user(session, telegram_id=message.from_user.id)
        settings = get_user_settings(session, user_id=user.id)
        language = normalize_language(settings.language if settings else None)
        lines = [t(language, "help_title"), ""]
        lines.extend([f"/{command} - {desc}" for command, desc in COMMANDS[language]])
        bot.reply_to(message, "\n".join(lines))
    finally:
        session.close()
