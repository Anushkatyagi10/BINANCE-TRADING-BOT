from __future__ import annotations

import argparse
import os
from pathlib import Path

from dotenv import load_dotenv

from .client import BinanceFuturesTestnetClient, DEFAULT_BASE_URL
from .exceptions import ConfigurationError, TradingBotError
from .logging_config import configure_logging
from .orders import OrderService
from .validators import validate_order_input

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOG_FILE = PROJECT_ROOT / "logs" / "trading_bot.log"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Place MARKET/LIMIT orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair symbol, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="Order side: BUY or SELL")
    parser.add_argument(
        "--order-type",
        dest="order_type",
        required=True,
        help="Order type: MARKET or LIMIT",
    )
    parser.add_argument("--quantity", required=True, help="Order quantity, e.g. 0.001")
    parser.add_argument(
        "--price",
        default=None,
        help="Order price (required for LIMIT orders, omitted for MARKET)",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Binance API key (defaults to BINANCE_API_KEY env var)",
    )
    parser.add_argument(
        "--api-secret",
        default=None,
        help="Binance API secret (defaults to BINANCE_API_SECRET env var)",
    )
    parser.add_argument(
        "--base-url",
        default=os.getenv("BINANCE_BASE_URL", DEFAULT_BASE_URL),
        help=f"Binance API base URL (default: {DEFAULT_BASE_URL})",
    )
    parser.add_argument("--timeout", type=int, default=15, help="Request timeout in seconds")
    parser.add_argument(
        "--simulate",
        action="store_true",
        help="Run without sending real API orders (useful for local verification).",
    )
    parser.add_argument(
        "--log-file",
        default=str(DEFAULT_LOG_FILE),
        help=f"Path to the log file (default: {DEFAULT_LOG_FILE})",
    )
    return parser.parse_args()


def _print_request_summary(args: argparse.Namespace) -> None:
    print("Order Request Summary")
    print(f"- symbol: {args.symbol.upper()}")
    print(f"- side: {args.side.upper()}")
    print(f"- order_type: {args.order_type.upper()}")
    print(f"- quantity: {args.quantity}")
    print(f"- price: {args.price if args.price else 'N/A'}")
    print(f"- mode: {'SIMULATED' if args.simulate else 'LIVE'}")


def _print_response_summary(result) -> None:
    print("\nOrder Response Details")
    print(f"- orderId: {result.order_id}")
    print(f"- status: {result.status}")
    print(f"- executedQty: {result.executed_qty}")
    print(f"- avgPrice: {result.avg_price if result.avg_price is not None else 'N/A'}")


def main() -> int:
    load_dotenv()
    args = parse_args()

    api_key = args.api_key or os.getenv("BINANCE_API_KEY")
    api_secret = args.api_secret or os.getenv("BINANCE_API_SECRET")
    logger = configure_logging(Path(args.log_file))

    try:
        order_request = validate_order_input(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )

        if not args.simulate and (not api_key or not api_secret):
            raise ConfigurationError(
                "Missing API credentials. Set BINANCE_API_KEY and BINANCE_API_SECRET or use --simulate."
            )

        client = BinanceFuturesTestnetClient(
            api_key=api_key,
            api_secret=api_secret,
            base_url=args.base_url,
            timeout=args.timeout,
            logger=logger,
            simulate=args.simulate,
        )
        order_service = OrderService(client=client, logger=logger)

        _print_request_summary(args)
        result = order_service.place_order(order_request)
        _print_response_summary(result)

        print("\nResult: SUCCESS - order placement flow completed.")
        logger.info(
            "CLI success | order_id=%s | status=%s | symbol=%s",
            result.order_id,
            result.status,
            result.symbol,
        )
        return 0

    except TradingBotError as exc:
        logger.exception("Bot execution failed: %s", exc)
        print(f"\nResult: FAILURE - {exc}")
        return 1
    except Exception as exc:  # pragma: no cover
        logger.exception("Unexpected failure: %s", exc)
        print("\nResult: FAILURE - unexpected error. See logs for details.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
