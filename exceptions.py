from typing import Optional


class TradingBotError(Exception):
    """Base class for bot-specific exceptions."""


class ValidationError(TradingBotError):
    """Raised when user input fails validation."""


class ConfigurationError(TradingBotError):
    """Raised when the application configuration is invalid."""


class APIError(TradingBotError):
    """Raised when Binance API returns a failure response."""

    def __init__(self, message: str, code: Optional[int] = None) -> None:
        super().__init__(message)
        self.code = code


class NetworkError(TradingBotError):
    """Raised when there is a network/transport issue talking to Binance."""
