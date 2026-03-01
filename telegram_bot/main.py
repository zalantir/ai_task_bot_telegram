from telegram_bot.loader import bot
from telegram_bot import handlers  # noqa
from telegram_bot.utils.set_bot_commands import set_default_commands

if __name__ == "__main__":
    set_default_commands(bot)
    bot.infinity_polling()
