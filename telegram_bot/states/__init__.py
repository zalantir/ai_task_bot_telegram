from telebot.handler_backends import State, StatesGroup


class SettingsStates(StatesGroup):
    timezone = State()
