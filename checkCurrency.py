from os import getenv

import aiohttp
from dotenv import load_dotenv


load_dotenv()

API_KEY = getenv("EXCHANGE_API_KEY")


async def getCurrencyData(
    currency1: str,
    currency2: str
) -> dict:

    url = (
        f"https://v6.exchangerate-api.com/v6/"
        f"{API_KEY}/pair/{currency1}/{currency2}"
    )

    timeout = aiohttp.ClientTimeout(total=15)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(url) as response:
            response.raise_for_status()

            data = await response.json()

            if data.get("result") != "success":
                raise ValueError("Exchange API returned an error")

            return data