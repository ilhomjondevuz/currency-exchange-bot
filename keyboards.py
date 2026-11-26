from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder


def makeReplyKeyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()

    builder.add(
        KeyboardButton(text="💵 Dollar"),
        KeyboardButton(text="💶 Euro"),
        KeyboardButton(text="₽ Ruble")
    )

    builder.adjust(2, 1)

    return builder.as_markup(
        resize_keyboard=True,
        input_field_placeholder="💱 Valyutani tanlang..."
    )


def backKeyboard(currency: str) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()

    builder.add(
        KeyboardButton(text="⬅️ Ortga")
    )

    return builder.as_markup(
        resize_keyboard=True,
        input_field_placeholder=f"Necha {currency} hisoblamoqchisiz?"
    )