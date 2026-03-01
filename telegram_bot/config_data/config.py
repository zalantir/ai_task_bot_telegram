import os
from dotenv import load_dotenv, find_dotenv

if not find_dotenv():
    exit("Environment variables were not loaded because the .env file is missing")
else:
    load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
RAPID_API_KEY = os.getenv("RAPID_API_KEY")
COMMANDS = {
    "ru": (
        ("start", "Запустить бота"),
        ("menu", "Открыть меню"),
        ("help", "Вывести справку"),
    ),
    "en": (
        ("start", "Start the bot"),
        ("menu", "Open menu"),
        ("help", "Show help"),
    ),
}
