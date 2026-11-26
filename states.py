from aiogram.fsm.state import State, StatesGroup


class CurrencyStatesGroup(StatesGroup):
    dollar = State()
    euro = State()
    ruble = State()