import asyncio
import logging
import re
import time

from os import getenv
from decimal import Decimal, InvalidOperation
from datetime import timedelta

from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, CommandObject, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.types import Message

from checkCurrency import getCurrencyData
from keyboards import makeReplyKeyboard, backKeyboard
from states import CurrencyStatesGroup


load_dotenv()

TOKEN = getenv("BOT_TOKEN")
REDIS_URL = getenv("REDIS_URL", "redis://localhost:6379/0")


# LOGGING
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# REDIS STORAGE
storage = RedisStorage.from_url(
    REDIS_URL,
    state_ttl=timedelta(days=7),
    data_ttl=timedelta(days=7)
)

dp = Dispatcher(storage=storage)


# CURRENCIES
CURRENCIES = {
    "💵 Dollar": {
        "code": "usd",
        "name": "Dollar",
        "symbol": "$",
        "state": CurrencyStatesGroup.dollar
    },

    "💶 Euro": {
        "code": "eur",
        "name": "Euro",
        "symbol": "€",
        "state": CurrencyStatesGroup.euro
    },

    "₽ Ruble": {
        "code": "rub",
        "name": "Ruble",
        "symbol": "₽",
        "state": CurrencyStatesGroup.ruble
    }
}


# FORMAT NUMBER
def format_number(number: Decimal) -> str:
    return f"{number:,.2f}".rstrip("0").rstrip(".")


# AMOUNT PARSER
def parse_amount(text: str, symbol: str) -> Decimal:

    text = text.strip().replace(" ", "")

    # Boshqa valyuta belgilarini tekshirish
    other_symbols = ["$", "€", "₽"]

    for other_symbol in other_symbols:
        if other_symbol != symbol and other_symbol in text:
            raise ValueError("Wrong currency symbol")

    # Valyuta belgisi boshida yoki oxirida bo'lishi mumkin
    escaped_symbol = re.escape(symbol)

    pattern = (
        rf"^(?:{escaped_symbol})?"
        rf"(\d+(?:[.,]\d+)?)"
        rf"(?:{escaped_symbol})?$"
    )

    match = re.fullmatch(pattern, text)

    if not match:
        raise ValueError("Invalid amount")

    amount = Decimal(match.group(1).replace(",", "."))

    if not amount.is_finite() or amount <= 0:
        raise ValueError("Amount must be positive")

    return amount


# START
@dp.message(CommandStart(deep_link=True))
async def start_with_link(
    message: Message,
    command: CommandObject,
    state: FSMContext
):
    # FSM ma'lumotlarini saqlab qolamiz
    await state.set_state(None)

    await message.answer(
        f"👋 Xush kelibsiz!\n"
        f"Sizni {command.args} taklif qildi!\n\n"
        f"💱 Valyutani tanlang:",
        reply_markup=makeReplyKeyboard()
    )


@dp.message(CommandStart())
async def start(
    message: Message,
    state: FSMContext
):
    # Cache o'chirilmaydi
    await state.set_state(None)

    name = message.from_user.first_name or "Foydalanuvchi"

    await message.answer(
        f"👋 Salom, {name}!\n\n"
        f"💱 Valyuta kursini bilish uchun tanlang:",
        reply_markup=makeReplyKeyboard()
    )


# BACK TO MENU
@dp.message(F.text == "⬅️ Ortga")
async def back_to_menu(
    message: Message,
    state: FSMContext
):
    # Faqat State o'chadi, cache saqlanadi
    await state.set_state(None)

    await message.answer(
        "🏠 Asosiy menyu!\n\n"
        "💱 Kerakli valyutani tanlang:",
        reply_markup=makeReplyKeyboard()
    )


# SELECT CURRENCY
@dp.message(F.text.in_(CURRENCIES.keys()))
async def select_currency(
    message: Message,
    state: FSMContext
):

    currency = CURRENCIES[message.text]

    code = currency["code"]
    name = currency["name"]
    symbol = currency["symbol"]

    # FSM'dagi mavjud ma'lumotlarni olish
    data = await state.get_data()

    # Barcha valyutalar uchun cache
    rates = data.get("rates", {})

    # Tanlangan valyuta cache'da bormi?
    cached_data = rates.get(code)

    current_time = time.time()

    if (
        cached_data
        and cached_data.get("expires_at", 0) > current_time
    ):

        # Cache'dan foydalanamiz
        rate = Decimal(cached_data["rate"])

        logger.info("%s rate loaded from cache", code)

    else:

        # API'dan yangi kurs olish
        await message.answer(
            "⏳ Valyuta kursi olinmoqda...\n"
            "Noqulaylik uchun uzr so'raymiz!",
            reply_markup=backKeyboard(name)
        )

        try:
            currency_data = await getCurrencyData(
                code,
                "uzs"
            )

            rate = Decimal(
                str(currency_data["conversion_rate"])
            )

            if not rate.is_finite() or rate <= 0:
                raise ValueError("Invalid exchange rate")

        except Exception:
            logger.exception("Currency API error: %s", code)

            await message.answer(
                "❌ Valyuta kursini olishda xatolik yuz berdi.\n"
                "Iltimos, birozdan so'ng qayta urinib ko'ring."
            )
            return

        # Yangi kursni 7 kunlik muddat bilan saqlash
        rates[code] = {
            "rate": str(rate),
            "expires_at": current_time + (7 * 24 * 60 * 60)
        }

        await state.update_data(rates=rates)

        logger.info("%s rate saved to FSM cache", code)

    # Tanlangan valyuta ma'lumotlari
    await state.update_data(
        currency=name,
        symbol=symbol,
        rate=str(rate)
    )

    await state.set_state(
        CurrencyStatesGroup.waiting_for_amount
    )

    await message.answer(
        f"📊 Joriy valyuta kursi:\n\n"
        f"{symbol}1 = {format_number(rate)} so'm\n\n"
        f"💰 Qancha {name}ni so'mga aylantirmoqchisiz?\n\n"
        f"Misollar:\n"
        f"{symbol}500 yoki 500{symbol}",
        reply_markup=backKeyboard(name)
    )


# CALCULATE CURRENCY
@dp.message(
    StateFilter(CurrencyStatesGroup.waiting_for_amount),
    F.text
)
async def calculate_currency(
    message: Message,
    state: FSMContext
):

    data = await state.get_data()

    symbol = data["symbol"]
    currency = data["currency"]
    rate = Decimal(data["rate"])

    # Kiritilgan miqdorni tekshirish
    try:
        amount = parse_amount(
            message.text,
            symbol
        )

    except (ValueError, InvalidOperation):

        await message.answer(
            "⚠️ Noto'g'ri qiymat kiritildi!\n\n"
            "Iltimos, quyidagi formatlardan foydalaning:\n"
            f"{symbol}500 yoki 500{symbol}"
        )
        return

    # Hisoblash
    result = amount * rate

    await message.answer(
        f"💱 VALYUTA HISOB-KITOBI\n\n"
        f"💰 Miqdor: {symbol}{format_number(amount)}\n"
        f"📊 Kurs: {symbol}1 = {format_number(rate)} so'm\n\n"
        f"✅ Natija: {format_number(result)} so'm",
        reply_markup=backKeyboard(currency)
    )


# UNKNOWN MESSAGE
@dp.message()
async def unknown_message(message: Message):

    await message.answer(
        "⚠️ Iltimos, menyudagi tugmalardan foydalaning "
        "yoki to'g'ri qiymat kiriting."
    )


# MAIN
async def main():

    if not TOKEN:
        raise ValueError("BOT_TOKEN topilmadi!")

    bot = Bot(token=TOKEN)

    try:
        await dp.start_polling(bot)

    finally:
        await bot.session.close()
        await storage.close()


if __name__ == "__main__":
    asyncio.run(main())