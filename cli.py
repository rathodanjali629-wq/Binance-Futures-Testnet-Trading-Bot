import argparse
import os
import sys

from dotenv import load_dotenv

from bot.client import APIError, BinanceClient, NetworkError
from bot.logging_config import setup_logger
from bot.orders import OrderManager
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

load_dotenv()
logger = setup_logger("cli")


def print_separator():
    print("=" * 52)


def print_order_summary(symbol, side, order_type, quantity, price=None, stop_price=None):
    print("\n" + "=" * 52)
    print("  ORDER REQUEST SUMMARY")
    print("=" * 52)
    print(f"  Symbol      : {symbol}")
    print(f"  Side        : {side}")
    print(f"  Type        : {order_type}")
    print(f"  Quantity    : {quantity}")
    if price is not None:
        print(f"  Price       : {price}")
    if stop_price is not None:
        print(f"  Stop Price  : {stop_price}")
    print_separator()


def print_order_response(response: dict):
    print("\n  ORDER RESPONSE")
    print("=" * 52)
    print(f"  Order ID    : {response.get('orderId', 'N/A')}")
    print(f"  Status      : {response.get('status', 'N/A')}")
    print(f"  Symbol      : {response.get('symbol', 'N/A')}")
    print(f"  Side        : {response.get('side', 'N/A')}")
    print(f"  Type        : {response.get('type', 'N/A')}")
    print(f"  Executed Qty: {response.get('executedQty', 'N/A')}")
    avg = response.get("avgPrice") or response.get("price", "N/A")
    print(f"  Avg Price   : {avg}")
    print_separator()


def main():
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py --symbol BTCUSDT --side BUY  --type MARKET --quantity 0.001
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT  --quantity 0.001 --price 90000
  python cli.py --symbol BTCUSDT --side SELL --type STOP   --quantity 0.001 --price 84000 --stop-price 85000
        """,
    )
    parser.add_argument("--symbol",     required=True,  help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side",       required=True,  help="BUY or SELL")
    parser.add_argument("--type",       required=True,  dest="order_type",
                                                        help="MARKET | LIMIT | STOP")
    parser.add_argument("--quantity",   required=True,  help="Order quantity, e.g. 0.001")
    parser.add_argument("--price",      required=False, default=None,
                                                        help="Limit price (required for LIMIT and STOP orders)")
    parser.add_argument("--stop-price", required=False, default=None, dest="stop_price",
                                                        help="Stop trigger price (required for STOP orders)")

    args = parser.parse_args()

    # Input validation
    try:
        symbol     = validate_symbol(args.symbol)
        side       = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity   = validate_quantity(args.quantity)
        price      = None
        stop_price = None

        if order_type == "LIMIT":
            price = validate_price(args.price, label="price")

        if order_type == "STOP":
            price      = validate_price(args.price,      label="price")
            stop_price = validate_price(args.stop_price, label="stop-price")

    except ValueError as e:
        print(f"\n[INPUT ERROR] {e}")
        logger.error(f"Input validation error: {e}")
        sys.exit(1)

    # Load credentials
    api_key    = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        print("\n[CONFIG ERROR] BINANCE_API_KEY and BINANCE_API_SECRET not found in .env")
        logger.error("Missing API credentials.")
        sys.exit(1)

    # Show summary
    print_order_summary(symbol, side, order_type, quantity, price, stop_price)

    # Place order
    client  = BinanceClient(api_key, api_secret)
    manager = OrderManager(client)

    try:
        if order_type == "MARKET":
            response = manager.place_market_order(symbol, side, quantity)
        elif order_type == "LIMIT":
            response = manager.place_limit_order(symbol, side, quantity, price)
        elif order_type == "STOP":
            response = manager.place_stop_limit_order(symbol, side, quantity, price, stop_price)

        print_order_response(response)
        print("\n  [SUCCESS] Order placed successfully.\n")
        logger.info(f"Order placed. orderId={response.get('orderId')} status={response.get('status')}")

    except APIError as e:
        print(f"\n  [API ERROR] {e}\n")
        logger.error(f"API error: {e}")
        sys.exit(1)
    except NetworkError as e:
        print(f"\n  [NETWORK ERROR] {e}\n")
        logger.error(f"Network error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n  [UNEXPECTED ERROR] {e}\n")
        logger.exception(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()