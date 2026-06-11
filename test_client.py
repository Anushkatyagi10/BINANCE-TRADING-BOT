import pytest
from unittest.mock import MagicMock, patch
import requests
from trading_bot.client import BinanceFuturesTestnetClient
from trading_bot.exceptions import ConfigurationError, APIError, NetworkError

def test_client_init_simulation():
    # Simulation mode should not require API key/secret
    client = BinanceFuturesTestnetClient(
        api_key=None,
        api_secret=None,
        simulate=True
    )
    assert client.simulate is True
    assert client.api_key == ""
    assert client.api_secret == ""

def test_client_init_live_missing_credentials():
    with pytest.raises(ConfigurationError, match="Missing API credentials"):
        BinanceFuturesTestnetClient(
            api_key=None,
            api_secret=None,
            simulate=False
        )

def test_client_simulate_order():
    client = BinanceFuturesTestnetClient(
        api_key=None,
        api_secret=None,
        simulate=True
    )
    params = {
        "symbol": "BTCUSDT",
        "side": "BUY",
        "type": "MARKET",
        "quantity": "0.001"
    }
    response = client.create_order(params)
    assert response["symbol"] == "BTCUSDT"
    assert response["status"] == "FILLED"
    assert response["type"] == "MARKET"
    assert response["executedQty"] == "0.001"

@patch("requests.Session.post")
def test_client_live_order_success(mock_post):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "orderId": 123456,
        "symbol": "BTCUSDT",
        "status": "NEW",
        "price": "50000",
        "origQty": "0.01",
        "executedQty": "0",
        "type": "LIMIT",
        "side": "BUY"
    }
    mock_post.return_value = mock_response

    client = BinanceFuturesTestnetClient(
        api_key="test_key",
        api_secret="test_secret",
        simulate=False
    )
    params = {
        "symbol": "BTCUSDT",
        "side": "BUY",
        "type": "LIMIT",
        "quantity": "0.01",
        "price": "50000"
    }
    response = client.create_order(params)
    assert response["orderId"] == 123456
    assert response["status"] == "NEW"
    mock_post.assert_called_once()

@patch("requests.Session.post")
def test_client_live_order_api_error(mock_post):
    mock_response = MagicMock()
    mock_response.status_code = 400
    mock_response.json.return_value = {
        "code": -2019,
        "msg": "Margin is insufficient."
    }
    mock_post.return_value = mock_response

    client = BinanceFuturesTestnetClient(
        api_key="test_key",
        api_secret="test_secret",
        simulate=False
    )
    params = {
        "symbol": "BTCUSDT",
        "side": "BUY",
        "type": "MARKET",
        "quantity": "100.0"
    }
    with pytest.raises(APIError, match="Binance API error \\(-2019\\): Margin is insufficient."):
        client.create_order(params)

@patch("requests.Session.post")
def test_client_live_order_network_error(mock_post):
    mock_post.side_effect = requests.RequestException("Connection refused")

    client = BinanceFuturesTestnetClient(
        api_key="test_key",
        api_secret="test_secret",
        simulate=False
    )
    params = {
        "symbol": "BTCUSDT",
        "side": "BUY",
        "type": "MARKET",
        "quantity": "0.001"
    }
    with pytest.raises(NetworkError, match="Network error: Connection refused"):
        client.create_order(params)
