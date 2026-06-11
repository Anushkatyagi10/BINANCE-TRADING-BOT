from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Dict, Optional, Union


@dataclass(frozen=True)
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: Decimal
    price: Optional[Decimal] = None


@dataclass(frozen=True)
class OrderResult:
    order_id: Union[int, str]
    symbol: str
    side: str
    order_type: str
    status: str
    executed_qty: Decimal
    avg_price: Optional[Decimal]
    raw_response: Dict[str, Any]
