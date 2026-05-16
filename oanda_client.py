import requests
import logging
from typing import Optional
from config import OANDA_API_TOKEN, OANDA_ENVIRONMENT

logger = logging.getLogger(__name__)

BASE_URL = (
    "https://api-fxtrade.oanda.com"
    if OANDA_ENVIRONMENT == "live"
    else "https://api-fxpractice.oanda.com"
)
HEADERS = {
    "Authorization": f"Bearer {OANDA_API_TOKEN}",
    "Content-Type": "application/json"
}


def fetch_candles(pair: str, granularity: str) -> Optional[list[dict]]:
    """
    Returns exactly [prev, curr] — the last two CLOSED candles.

    We fetch 5 candles, skip any incomplete ones, then return
    only the final two complete candles as [prev, curr].

    Verified working with test output:
      [0] 18:45 complete=True
      [1] 19:00 complete=True
      [2] 19:15 complete=True
      [3] 19:30 complete=True  ← curr (just closed)
      [4] 19:45 complete=False ← forming, skipped
    After filtering: complete = [18:45, 19:00, 19:15, 19:30]
    We return:       [19:15, 19:30] = [prev, curr]
    """
    url    = f"{BASE_URL}/v3/instruments/{pair}/candles"
    params = {"granularity": granularity, "count": 5, "price": "M"}

    try:
        response = requests.get(url, headers=HEADERS, params=params, timeout=10)
        response.raise_for_status()

        # Keep only complete candles
        complete = [
            {
                "time":  c["time"],
                "open":  float(c["mid"]["o"]),
                "high":  float(c["mid"]["h"]),
                "low":   float(c["mid"]["l"]),
                "close": float(c["mid"]["c"]),
            }
            for c in response.json().get("candles", [])
            if c.get("complete") is True
        ]

        if len(complete) < 2:
            logger.warning(f"Not enough complete candles: {pair} @ {granularity}")
            return None

        # Return ONLY the last two: [prev, curr]
        prev = complete[-2]
        curr = complete[-1]

        logger.info(
            f"{pair} @ {granularity} → "
            f"PREV={prev['time'][11:16]} "
            f"CURR={curr['time'][11:16]} UTC"
        )

        return [prev, curr]

    except Exception as e:
        logger.error(f"Error fetching {pair} @ {granularity}: {e}")
        return None


def test_connection() -> bool:
    try:
        r = requests.get(
            f"{BASE_URL}/v3/instruments/EUR_USD/candles",
            headers=HEADERS,
            params={"granularity": "M15", "count": 3, "price": "M"},
            timeout=10
        )
        return r.status_code == 200
    except Exception:
        return False