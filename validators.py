from typing import Optional

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP"}


def validate_symbol(symbol: str) -> str:
    symbol = symbol.upper().strip()
    if not symbol or len(symbol) < 3:
        raise ValueError(f"Invalid symbol: '{symbol}'. Example: BTCUSDT")
    return symbol


def validate_side(side: str) -> str:
    side = side.upper().strip()
    if side not in VALID_SIDES:
        raise ValueError(
            f"Invalid side '{side}'. Allowed values: {', '.join(VALID_SIDES)}"
        )
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.upper().strip()
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. Allowed values: {', '.join(VALID_ORDER_TYPES)}"
        )
    return order_type


def validate_quantity(quantity: str) -> float:
    try:
        qty = float(quantity)
        if qty <= 0:
            raise ValueError
        return qty
    except (ValueError, TypeError):
        raise ValueError(
            f"Invalid quantity '{quantity}'. Must be a positive number. Example: 0.001"
        )


def validate_price(price: Optional[str], label: str = "price") -> float:
    if price is None:
        raise ValueError(f"--{label} is required for this order type.")
    try:
        p = float(price)
        if p <= 0:
            raise ValueError
        return p
    except (ValueError, TypeError):
        raise ValueError(
            f"Invalid {label} '{price}'. Must be a positive number. Example: 90000"
        )