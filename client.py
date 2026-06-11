from __future__ import annotations

import hashlib
import hmac
import logging
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from .exceptions import APIError, ConfigurationError, NetworkError

DEFAULT_BASE_URL = "https://testnet.binancefuture.com"


class BinanceFuturesTestnetClient:
    def __init__(
        self,
        *,
        api_key: Optional[str],
        api_secret: Optional[str],
        base_url: str = DEFAULT_BASE_URL,
        timeout: int = 15,
        logger: Optional[logging.Logger] = None,
        simulate: bool = False,
    ) -> None:
        self.simulate = simulate
        self.api_key = api_key or ""
        self.api_secret = api_secret or ""
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.logger = logger or logging.getLogger("trading_bot")
        self.session = requests.Session()

        if not self.simulate and (not self.api_key or not self.api_secret):
            raise ConfigurationError(
                "Missing API credentials. Provide BINANCE_API_KEY and BINANCE_API_SECRET."
            )

    def _build_signature(self, params: Dict[str, Any]) -> str:
        encoded_params = urlencode(params, doseq=True)
        return hmac.new(
            self.api_secret.encode("utf-8"),
            encoded_params.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _sanitize_log_params(self, params: Dict[str, Any]) -> Dict[str, Any]:
        redacted = dict(params)
        redacted.pop("signature", None)
        return redacted

    def _parse_response_json(self, response: requests.Response) -> Dict[str, Any]:
        try:
            payload = response.json()
        except ValueError:
            payload = {"raw_response_text": response.text}
        return payload if isinstance(payload, dict) else {"payload": payload}

    def _signed_post(self, path: str, params: Dict[str, Any]) -> Dict[str, Any]:
        timestamped = {**params, "timestamp": int(time.time() * 1000)}
        signature = self._build_signature(timestamped)
        payload = {**timestamped, "signature": signature}
        url = f"{self.base_url}{path}"

        self.logger.info(
            "API request | method=POST | url=%s | params=%s",
            url,
            self._sanitize_log_params(timestamped),
        )

        try:
            response = self.session.post(
                url=url,
                headers={"X-MBX-APIKEY": self.api_key},
                data=payload,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            self.logger.exception("Network failure while calling Binance API.")
            raise NetworkError(f"Network error: {exc}") from exc

        parsed = self._parse_response_json(response)

        if response.status_code >= 400:
            code = parsed.get("code")
            msg = parsed.get("msg", response.text)
            self.logger.error(
                "API error | status=%s | code=%s | message=%s | response=%s",
                response.status_code,
                code,
                msg,
                parsed,
            )
            if code is not None:
                raise APIError(f"Binance API error ({code}): {msg}", code=code)
            raise APIError(f"Binance API error: {msg}")

        self.logger.info(
            "API response | status=%s | body=%s",
            response.status_code,
            parsed,
        )
        return parsed

    def _simulate_new_order(self, params: Dict[str, Any]) -> Dict[str, Any]:
        timestamp_ms = int(time.time() * 1000)
        order_type = str(params["type"])
        quantity = str(params["quantity"])
        price = str(params.get("price", "0"))
        status = "FILLED" if order_type == "MARKET" else "NEW"
        avg_price = price if order_type == "LIMIT" else "0"

        simulated_response = {
            "orderId": timestamp_ms,
            "symbol": params["symbol"],
            "status": status,
            "clientOrderId": f"sim_{timestamp_ms}",
            "price": price,
            "avgPrice": avg_price,
            "origQty": quantity,
            "executedQty": quantity if status == "FILLED" else "0",
            "cumQty": quantity if status == "FILLED" else "0",
            "cumQuote": "0",
            "timeInForce": params.get("timeInForce", "GTC"),
            "type": order_type,
            "reduceOnly": False,
            "closePosition": False,
            "side": params["side"],
            "positionSide": "BOTH",
            "stopPrice": "0",
            "workingType": "CONTRACT_PRICE",
            "priceProtect": False,
            "origType": order_type,
            "updateTime": timestamp_ms,
        }

        self.logger.info(
            "SIMULATED API request | path=/fapi/v1/order | params=%s",
            self._sanitize_log_params(params),
        )
        self.logger.info("SIMULATED API response | body=%s", simulated_response)
        return simulated_response

    def create_order(self, params: Dict[str, Any]) -> Dict[str, Any]:
        if self.simulate:
            return self._simulate_new_order(params)
        return self._signed_post("/fapi/v1/order", params)
