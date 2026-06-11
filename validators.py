from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from typing import Optional

from .exceptions import ValidationError
from .models import OrderRequest

_SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,20}$")
_VALID_SIDES = {"BUY", "SELL"}
_VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


def _parse_positive_decimal(raw_value: Optional[str], field_name: str) -> Decimal:
    if raw_value is None or raw_value.strip() == "":
        raise ValidationError(f"{field_name} is required.")

    try:
        parsed = Decimal(raw_value)
    except InvalidOperation as exc:
        raise ValidationError(f"{field_name} must be a valid number.") from exc

    if parsed <= 0:
        raise ValidationError(f"{field_name} must be greater than 0.")

    return parsed


def validate_order_input(
    *,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str],
) -> OrderRequest:
    normalized_symbol = symbol.strip().upper()
    normalized_side = side.strip().upper()
    normalized_order_type = order_type.strip().upper()

    if not normalized_symbol or not _SYMBOL_PATTERN.match(normalized_symbol):
        raise ValidationError(
            "symbol is invalid. Example valid symbol: BTCUSDT."
        )

    if normalized_side not in _VALID_SIDES:
        raise ValidationError("side must be BUY or SELL.")

    if normalized_order_type not in _VALID_ORDER_TYPES:
        raise ValidationError("order_type must be MARKET or LIMIT.")

    parsed_quantity = _parse_positive_decimal(quantity, "quantity")

    parsed_price: Optional[Decimal] = None
    if normalized_order_type == "LIMIT":
        parsed_price = _parse_positive_decimal(price, "price")
    elif price is not None and price.strip():
        raise ValidationError("price should only be provided for LIMIT orders.")

    return OrderRequest(
        symbol=normalized_symbol,
        side=normalized_side,
        order_type=normalized_order_type,
        quantity=parsed_quantity,
        price=parsed_price,
    )
