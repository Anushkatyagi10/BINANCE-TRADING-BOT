from __future__ import annotations

import logging
from decimal import Decimal, InvalidOperation
from typing import Any, Optional

from .client import BinanceFuturesTestnetClient
from .models import OrderRequest, OrderResult


def _decimal_to_str(value: Decimal) -> str:
    rendered = format(value, "f")
    if "." in rendered:
        rendered = rendered.rstrip("0").rstrip(".")
    return rendered or "0"


def _to_decimal(value: Any) -> Decimal:
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError):
        return Decimal("0")


class OrderService:
    def __init__(
        self,
        client: BinanceFuturesTestnetClient,
        logger: Optional[logging.Logger] = None,
    ) -> None:
        self.client = client
        self.logger = logger or logging.getLogger("trading_bot")

    def place_order(self, order_request: OrderRequest) -> OrderResult:
        params: dict[str, Any] = {
            "symbol": order_request.symbol,
            "side": order_request.side,
            "type": order_request.order_type,
            "quantity": _decimal_to_str(order_request.quantity),
            "newOrderRespType": "RESULT",
        }

        if order_request.order_type == "LIMIT" and order_request.price is not None:
            params["price"] = _decimal_to_str(order_request.price)
            params["timeInForce"] = "GTC"

        self.logger.info(
            "Order request summary | symbol=%s | side=%s | type=%s | quantity=%s | price=%s",
            order_request.symbol,
            order_request.side,
            order_request.order_type,
            order_request.quantity,
            order_request.price if order_request.price is not None else "N/A",
        )

        response = self.client.create_order(params)

        avg_price_raw = response.get("avgPrice")
        avg_price = _to_decimal(avg_price_raw) if avg_price_raw not in (None, "") else None

        return OrderResult(
            order_id=response.get("orderId", "N/A"),
            symbol=response.get("symbol", order_request.symbol),
            side=order_request.side,
            order_type=order_request.order_type,
            status=response.get("status", "UNKNOWN"),
            executed_qty=_to_decimal(response.get("executedQty", "0")),
            avg_price=avg_price,
            raw_response=response,
        )
