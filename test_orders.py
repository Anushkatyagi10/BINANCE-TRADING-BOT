from decimal import Decimal
from unittest.mock import MagicMock
import pytest
from trading_bot.orders import OrderService, _decimal_to_str
from trading_bot.models import OrderRequest
from trading_bot.exceptions import APIError

def test_decimal_to_str():
    assert _decimal_to_str(Decimal("1.23000")) == "1.23"
    assert _decimal_to_str(Decimal("100")) == "100"
    assert _decimal_to_str(Decimal("0.00010")) == "0.0001"
    assert _decimal_to_str(Decimal("0")) == "0"

def test_order_service_place_market_order():
    mock_client = MagicMock()
    mock_client.create_order.return_value = {
        "orderId": 998877,
        "symbol": "BTCUSDT",
        "status": "FILLED",
        "executedQty": "0.001",
        "avgPrice": "62000.5"
    }

    order_request = OrderRequest(
        symbol="BTCUSDT",
        side="BUY",
        order_type="MARKET",
        quantity=Decimal("0.001"),
        price=None
    )

    service = OrderService(client=mock_client)
    result = service.place_order(order_request)

    assert result.order_id == 998877
    assert result.symbol == "BTCUSDT"
    assert result.side == "BUY"
    assert result.order_type == "MARKET"
    assert result.status == "FILLED"
    assert result.executed_qty == Decimal("0.001")
    assert result.avg_price == Decimal("62000.5")

    mock_client.create_order.assert_called_once_with({
        "symbol": "BTCUSDT",
        "side": "BUY",
        "type": "MARKET",
        "quantity": "0.001",
        "newOrderRespType": "RESULT"
    })

def test_order_service_place_limit_order():
    mock_client = MagicMock()
    mock_client.create_order.return_value = {
        "orderId": 998878,
        "symbol": "BTCUSDT",
        "status": "NEW",
        "executedQty": "0",
        "avgPrice": "65000"
    }

    order_request = OrderRequest(
        symbol="BTCUSDT",
        side="SELL",
        order_type="LIMIT",
        quantity=Decimal("0.01"),
        price=Decimal("65000.00")
    )

    service = OrderService(client=mock_client)
    result = service.place_order(order_request)

    assert result.order_id == 998878
    assert result.symbol == "BTCUSDT"
    assert result.side == "SELL"
    assert result.order_type == "LIMIT"
    assert result.status == "NEW"
    assert result.executed_qty == Decimal("0")
    assert result.avg_price == Decimal("65000")

    mock_client.create_order.assert_called_once_with({
        "symbol": "BTCUSDT",
        "side": "SELL",
        "type": "LIMIT",
        "quantity": "0.01",
        "price": "65000",
        "timeInForce": "GTC",
        "newOrderRespType": "RESULT"
    })

def test_order_service_propagates_exception():
    mock_client = MagicMock()
    mock_client.create_order.side_effect = APIError("Binance API error", code=-1000)

    order_request = OrderRequest(
        symbol="BTCUSDT",
        side="BUY",
        order_type="MARKET",
        quantity=Decimal("0.001"),
        price=None
    )

    service = OrderService(client=mock_client)
    with pytest.raises(APIError, match="Binance API error"):
        service.place_order(order_request)
