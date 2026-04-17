from typing import Any, Dict

from bot.client import BinanceClient
from bot.logging_config import setup_logger

logger = setup_logger("bot.orders")

ORDER_ENDPOINT = "/fapi/v1/order"


class OrderManager:
    def __init__(self, client: BinanceClient):
        self.client = client

    def place_market_order(
        self, symbol: str, side: str, quantity: float
    ) -> Dict[str, Any]:
        logger.info(f"Placing MARKET {side} | {symbol} | qty={quantity}")
        params = {
            "symbol": symbol,
            "side": side,
            "type": "MARKET",
            "quantity": quantity,
        }
        return self.client.post(ORDER_ENDPOINT, params)

    def place_limit_order(
        self, symbol: str, side: str, quantity: float, price: float
    ) -> Dict[str, Any]:
        logger.info(f"Placing LIMIT {side} | {symbol} | qty={quantity} | price={price}")
        params = {
            "symbol": symbol,
            "side": side,
            "type": "LIMIT",
            "quantity": quantity,
            "price": price,
            "timeInForce": "GTC",
        }
        return self.client.post(ORDER_ENDPOINT, params)

    def place_stop_limit_order(
        self, symbol: str, side: str, quantity: float, price: float, stop_price: float
    ) -> Dict[str, Any]:
        logger.info(
            f"Placing STOP {side} | {symbol} | qty={quantity} | price={price} | stopPrice={stop_price}"
        )
        params = {
            "symbol": symbol,
            "side": side,
            "type": "STOP",
            "quantity": quantity,
            "price": price,
            "stopPrice": stop_price,
            "timeInForce": "GTC",
        }
        return self.client.post(ORDER_ENDPOINT, params)