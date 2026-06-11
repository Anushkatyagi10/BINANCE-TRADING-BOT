# Simplified Trading Bot (Binance Futures Testnet)
This project is a small Python 3 application that places `MARKET` and `LIMIT` orders on Binance Futures Testnet (USDT-M) with reusable structure, logging, and error handling.

## Features
- Places `MARKET` and `LIMIT` orders
- Supports both `BUY` and `SELL`
- CLI inputs for `symbol`, `side`, `order type`, `quantity`, and `price` (for LIMIT)
- Clear console output:
  - order request summary
  - order response details (`orderId`, `status`, `executedQty`, `avgPrice`)
  - success/failure message
- Structured codebase:
  - API client layer
  - order service layer
  - validation layer
  - CLI layer
- Logs requests/responses/errors to file
- Handles invalid input, API errors, and network failures

## Project Structure
```text
nushproject/
├── trading_bot/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── client.py
│   ├── exceptions.py
│   ├── logging_config.py
│   ├── models.py
│   ├── orders.py
│   └── validators.py
├── logs/
├── .env.example
├── README.md
└── requirements.txt
```

## Setup
1. Register and activate a Binance Futures Testnet account.
2. Generate API credentials.
3. Use Python 3.10+ (or any Python 3.x compatible with dependencies).

Create virtual environment and install dependencies:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create env file from template:
```bash
cp .env.example .env
```
Then update `.env` with your testnet keys.

## Run Examples
From project root (`nushproject`):

MARKET order:
```bash
python3 -m trading_bot.cli \
  --symbol BTCUSDT \
  --side BUY \
  --order-type MARKET \
  --quantity 0.001
```

LIMIT order:
```bash
python3 -m trading_bot.cli \
  --symbol BTCUSDT \
  --side SELL \
  --order-type LIMIT \
  --quantity 0.001 \
  --price 80000
```

### Simulation mode (no API call)
Useful for local verification when API keys are unavailable:
```bash
python3 -m trading_bot.cli \
  --symbol BTCUSDT \
  --side BUY \
  --order-type MARKET \
  --quantity 0.001 \
  --simulate
```

## Running Tests
To verify the application logic, you can run the test suite with `pytest`:
```bash
pytest
```
This runs all 18 unit tests covering input validation, API client mock behaviors, and order service coordination.

## Assumptions
- Testnet API keys are valid and have futures trading permissions.
- Symbol precision, quantity step size, and min-notional checks are handled by Binance exchange rules.
- Internet access is available for live mode.

## Logging
- Default log file: `logs/trading_bot.log`
- You can provide a custom path:
```bash
python3 -m trading_bot.cli ... --log-file logs/market_order.log
```
AUTHOR - ANUSHKA TYAGI
