"""
python live_test.py

Run this and wait for ANY candle to close (max 15 min).
It polls OANDA every 2 seconds and prints the EXACT moment
a new candle appears. Paste the output here.
"""

import requests
import time
from datetime import datetime, timezone
from config import OANDA_API_TOKEN, OANDA_ENVIRONMENT

BASE_URL = (
    "https://api-fxtrade.oanda.com"
    if OANDA_ENVIRONMENT == "live"
    else "https://api-fxpractice.oanda.com"
)
HEADERS = {"Authorization": f"Bearer {OANDA_API_TOKEN}"}

def get_last_closed(granularity):
    r = requests.get(
        f"{BASE_URL}/v3/instruments/EUR_USD/candles",
        headers=HEADERS,
        params={"granularity": granularity, "count": 10, "price": "M"},
        timeout=10
    )
    candles = r.json().get("candles", [])
    closed  = [c for c in candles if c.get("complete")]
    return closed[-1]["time"][:16].replace("T"," ") if closed else None

print("👁  Watching EUR_USD M15 — waiting for next candle close...")
print("   (will catch it within 2 seconds of it closing)\n")

last = get_last_closed("M15")
print(f"Current last closed candle: {last}\n")

while True:
    now     = datetime.now(timezone.utc).strftime("%H:%M:%S")
    current = get_last_closed("M15")
    if current != last:
        print(f"[{now}] ✅ NEW CANDLE CLOSED: {current}")
        print(f"[{now}]    Previous was     : {last}")
        print(f"\nThis is the candle your alert should show.")
        last = current
    else:
        print(f"[{now}] waiting... last closed = {current}")
    time.sleep(2)