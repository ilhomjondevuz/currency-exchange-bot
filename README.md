# 💱 Currency Exchange Bot

Telegram bot for converting foreign currencies into Uzbek Som (UZS) using real-time exchange rates.

Built with **Python, Aiogram 3, Redis and ExchangeRate-API**.

## 🚀 Features

- 💵 USD to UZS conversion
- 💶 EUR to UZS conversion
- ₽ RUB to UZS conversion
- Real-time exchange rates from ExchangeRate-API
- Redis-based currency rate caching
- 7-day cache expiration
- FSM (Finite State Machine) for conversation management
- Support for multiple input formats:
  - `$500`
  - `500$`
  - `€800`
  - `800€`
  - `₽1000`
  - `1000₽`
- Decimal-based calculations for accurate results
- Interactive Reply Keyboards
- Docker and Docker Compose support

## 🛠 Technologies

- Python 3.12+
- Aiogram 3
- Redis
- aiohttp
- ExchangeRate-API
- python-dotenv
- Docker
- Docker Compose

## 📂 Project Structure

```text
currencyBot/
│
├── main.py
├── states.py
├── keyboards.py
├── checkCurrency.py
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .dockerignore
├── .gitignore
├── .env
├── .env.example
└── README.md
```

## ⚙️ Environment Variables

Create a `.env` file in the project root:

```env
BOT_TOKEN=your_telegram_bot_token
EXCHANGE_API_KEY=your_exchangerate_api_key
REDIS_URL=redis://redis:6379/0
```

Get your Telegram bot token from [@BotFather](https://t.me/BotFather).

Get your API key from [ExchangeRate-API](https://www.exchangerate-api.com/).

**Important:** Never commit your `.env` file or expose your API keys.

## 💻 Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/USERNAME/currencyBot.git

cd currencyBot
```

### 2. Create virtual environment

```bash
python3 -m venv .venv

source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start Redis

Make sure Redis is installed and running:

```bash
sudo systemctl start redis-server
```

For local execution, set:

```env
REDIS_URL=redis://localhost:6379/0
```

### 5. Run the bot

```bash
python main.py
```

## 🐳 Docker Installation

Make sure Docker and Docker Compose are installed.

### 1. Configure environment variables

Create your `.env` file and add your credentials.

For Docker Compose, use:

```env
BOT_TOKEN=your_telegram_bot_token
EXCHANGE_API_KEY=your_exchangerate_api_key
REDIS_URL=redis://redis:6379/0
```

### 2. Build and start services

```bash
docker compose up -d --build
```

### 3. View logs

```bash
docker compose logs -f bot
```

### 4. Stop services

```bash
docker compose down
```

### 5. Stop and remove Redis data

```bash
docker compose down -v
```

**Warning:** The last command also removes the Redis data volume.

## 📊 Currency Caching

The bot uses Redis to store exchange rates.

| Currency | Base | Target |
|---|---|---|
| Dollar | USD | UZS |
| Euro | EUR | UZS |
| Ruble | RUB | UZS |

- The first request fetches the exchange rate from the API.
- The retrieved rate is stored in Redis through Aiogram FSM storage.
- Subsequent requests use the cached rate.
- Each cached rate has a 7-day expiration timestamp.
- Redis persists data using a Docker volume.

## 🔄 How It Works

```text
User
  |
  v
Telegram Bot
  |
  v
Select Currency
  |
  v
Check Redis Cache
  |
  +---- Cache Found ----> Use Cached Rate
  |
  +---- Cache Missing --> ExchangeRate-API
                              |
                              v
                         Save Rate
                              |
                              v
                         Redis Cache
  |
  v
User Enters Amount
  |
  v
Calculate Conversion
  |
  v
Return Result in UZS
```

## 👨‍💻 Author

**Ilhomjon**

Python Backend Developer

GitHub: [ilhomjondevuz](https://github.com/ilhomjondevuz)

---

⭐ If you find this project useful, consider giving it a star!
