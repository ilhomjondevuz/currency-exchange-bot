from aiogram.fsm.state import State, StatesGroup


class CurrencyStatesGroup(StatesGroup):
    waiting_for_amount = State()