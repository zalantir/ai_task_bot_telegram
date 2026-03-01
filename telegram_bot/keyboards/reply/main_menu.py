from telebot.types import ReplyKeyboardMarkup, KeyboardButton

from telegram_bot.utils.i18n import menu_label


def kb_main_menu(language: str = "ru") -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row(KeyboardButton(menu_label(language, "tasks")), KeyboardButton(menu_label(language, "settings")))
    return kb
