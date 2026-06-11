import pytest
from decimal import Decimal
from trading_bot.validators import validate_order_input
from trading_bot.exceptions import ValidationError

def test_validate_order_input_valid_market():
    request = validate_order_input(
        symbol="BTCUSDT",
        side="BUY",
        order_type="MARKET",
        quantity="0.001",
        price=None
    )
    assert request.symbol == "BTCUSDT"
    assert request.side == "BUY"
    assert request.order_type == "MARKET"
    assert request.quantity == Decimal("0.001")
    assert request.price is None

def test_validate_order_input_valid_limit():
    request = validate_order_input(
        symbol="ETHUSDT",
        side="SELL",
        order_type="LIMIT",
        quantity="0.05",
        price="3500.50"
    )
    assert request.symbol == "ETHUSDT"
    assert request.side == "SELL"
    assert request.order_type == "LIMIT"
    assert request.quantity == Decimal("0.05")
    assert request.price == Decimal("3500.50")

def test_validate_order_input_invalid_symbol():
    with pytest.raises(ValidationError, match="symbol is invalid"):
        validate_order_input(
            symbol="BTC",  # Too short
            side="BUY",
            order_type="MARKET",
            quantity="0.001",
            price=None
        )
    with pytest.raises(ValidationError, match="symbol is invalid"):
        validate_order_input(
            symbol="BTC-USDT",  # Special characters
            side="BUY",
            order_type="MARKET",
            quantity="0.001",
            price=None
        )

def test_validate_order_input_invalid_side():
    with pytest.raises(ValidationError, match="side must be BUY or SELL"):
        validate_order_input(
            symbol="BTCUSDT",
            side="HOLD",
            order_type="MARKET",
            quantity="0.001",
            price=None
        )

def test_validate_order_input_invalid_order_type():
    with pytest.raises(ValidationError, match="order_type must be MARKET or LIMIT"):
        validate_order_input(
            symbol="BTCUSDT",
            side="BUY",
            order_type="STOP",
            quantity="0.001",
            price=None
        )

def test_validate_order_input_invalid_quantity():
    with pytest.raises(ValidationError, match="quantity must be a valid number"):
        validate_order_input(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity="abc",
            price=None
        )
    with pytest.raises(ValidationError, match="quantity must be greater than 0"):
        validate_order_input(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity="-0.5",
            price=None
        )
    with pytest.raises(ValidationError, match="quantity must be greater than 0"):
        validate_order_input(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity="0",
            price=None
        )

def test_validate_order_input_invalid_price_for_limit():
    with pytest.raises(ValidationError, match="price is required"):
        validate_order_input(
            symbol="BTCUSDT",
            side="BUY",
            order_type="LIMIT",
            quantity="0.001",
            price=None
        )
    with pytest.raises(ValidationError, match="price must be a valid number"):
        validate_order_input(
            symbol="BTCUSDT",
            side="BUY",
            order_type="LIMIT",
            quantity="0.001",
            price="xyz"
        )
    with pytest.raises(ValidationError, match="price must be greater than 0"):
        validate_order_input(
            symbol="BTCUSDT",
            side="BUY",
            order_type="LIMIT",
            quantity="0.001",
            price="-10"
        )

def test_validate_order_input_price_provided_for_market():
    with pytest.raises(ValidationError, match="price should only be provided for LIMIT orders"):
        validate_order_input(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity="0.001",
            price="50000"
        )
