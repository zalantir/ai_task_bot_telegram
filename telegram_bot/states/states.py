from telebot.handler_backends import State, StatesGroup


class MenuStates(StatesGroup):
    default = State()  # Default menu state
