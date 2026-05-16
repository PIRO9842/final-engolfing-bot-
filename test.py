"""
Run: python test_fix.py
This shows exactly what candle times are being returned.
"""
import requests
from datetime import datetime, timezone, timedelta
from config import OANDA_API_TOKEN, OANDA_ENVIRONMENT

BASE_URL = (
    "https://api-fxtrade.oanda.com"
    if OANDA_ENVIRONMENT == "live"
    else "https://api-fxpractice.oanda.com"
)
HEADERS = {"Authorization": f"Bearer {OANDA_API_TOKEN}"}

GRANULARITY_MINUTES = {"M15": 15, "M30": 30, "H1": 60, "H4": 240}

now = datetime.now(timezone.utc)
print(f"\nYour UTC time: {now.strftime('%Y-%m-%d %H:%M:%S')}\n")

for gran, mins in GRANULARITY_MINUTES.items():
    # Calculate last closed candle time
    total_min    = now.hour * 60 + now.minute
    floored      = (total_min // mins) * mins
    closed_h     = floored // 60
    closed_m     = floored % 60
    last_closed  = now.replace(hour=closed_h, minute=closed_m, second=0, microsecond=0)
    fetch_to     = last_closed + timedelta(minutes=mins)

    print(f"{'='*55}")
    print(f"Timeframe : {gran}")
    print(f"Expected last closed candle : {last_closed.strftime('%H:%M')} UTC")
    print(f"Fetching candles up to      : {fetch_to.strftime('%H:%M')} UTC")

    r    = requests.get(
        f"{BASE_URL}/v3/instruments/EUR_USD/candles",
        headers=HEADERS,
        params={"granularity": gran, "count": 3,
                "to": fetch_to.strftime("%Y-%m-%dT%H:%M:%S.000000000Z"),
                "price": "M"},
        timeout=10
    )
    raw = r.json().get("candles", [])
    print(f"OANDA returned {len(raw)} candles:")
    for i, c in enumerate(raw):
        t = c["time"][:16].replace("T"," ")
        complete = c.get("complete","?")
        marker = "<-- CURR (alert shows this)" if i == len(raw)-1 else "<-- PREV" if i == len(raw)-2 else ""
        print(f"  [{i}] {t} UTC  complete={complete}  {marker}")
    print()