import hashlib
import hmac
import time
import requests
from typing import Any, Dict

from bot.logging_config import setup_logger

logger = setup_logger("bot.client")

BASE_URL = "https://testnet.binancefuture.com"


class APIError(Exception):
    pass


class NetworkError(Exception):
    pass


class BinanceClient:
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": self.api_key})

    def _get_server_time(self) -> int:
        try:
            response = self.session.get(f"{BASE_URL}/fapi/v1/time", timeout=5)
            return response.json()["serverTime"]
        except Exception:
            return int(time.time() * 1000)

    def _timestamp(self) -> int:
        return self._get_server_time()

    def _sign(self, params: Dict) -> Dict:
        query_string = "&".join(f"{k}={v}" for k, v in params.items())
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def post(self, endpoint: str, params: Dict) -> Dict[str, Any]:
        params["timestamp"] = self._timestamp()
        params = self._sign(params)

        url = f"{BASE_URL}{endpoint}"

        safe_params = {k: v for k, v in params.items() if k != "signature"}
        logger.debug(f"POST {url} | params: {safe_params}")

        try:
            response = self.session.post(url, data=params, timeout=10)
            response_data = response.json()
            logger.debug(f"Response [{response.status_code}]: {response_data}")

            if not response.ok:
                code = response_data.get("code", "")
                msg = response_data.get("msg", "Unknown API error")
                raise APIError(f"API Error {code}: {msg}")

            return response_data

        except requests.exceptions.ConnectionError:
            logger.error("Network connection failed.")
            raise NetworkError(
                "Cannot connect to Binance Testnet. Check your internet connection."
            )
        except requests.exceptions.Timeout:
            logger.error("Request timed out.")
            raise NetworkError("Request timed out. Please try again.")
        except requests.exceptions.JSONDecodeError:
            logger.error("Could not parse API response as JSON.")
            raise APIError("Received an invalid (non-JSON) response from the API.")