import logging
from os import getenv

import aiohttp
from dotenv import load_dotenv


load_dotenv()

API_URL = getenv("API_URL")

logger = logging.getLogger(__name__)


async def getCurrencyData(
    currency1: str,
    currency2: str
) -> dict:

    if not API_URL:
        raise ValueError("API_URL .env faylida topilmadi!")

    url = API_URL.format(
        currency1=currency1.lower(),
        currency2=currency2.lower()
    )

    timeout = aiohttp.ClientTimeout(total=15)

    try:
        async with aiohttp.ClientSession(
            timeout=timeout
        ) as session:

            async with session.get(url) as response:

                response.raise_for_status()

                data = await response.json()

                if data.get("result") != "success":
                    raise ValueError(
                        f"Exchange API error: {data.get('error-type')}"
                    )

                return data

    except aiohttp.ClientError:
        logger.exception("Currency API request failed")
        raise

    except TimeoutError:
        logger.exception("Currency API request timed out")
        raise