from telebot.types import BotCommand

from telegram_bot.config_data.config import COMMANDS


def set_default_commands(bot) -> None:
    bot.set_my_commands([BotCommand(*i) for i in COMMANDS["ru"]], language_code="ru")
    bot.set_my_commands([BotCommand(*i) for i in COMMANDS["en"]], language_code="en")
