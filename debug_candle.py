"""
RUN THIS FIRST before anything else.
Command: python debug_candles.py

This will show you EXACTLY what OANDA is returning so we can
see which candle is complete and which is forming — and fix accordingly.
"""

import requests
from datetime import datetime, timezone
from config import OANDA_API_TOKEN, OANDA_ENVIRONMENT

BASE_URL = (
    "https://api-fxtrade.oanda.com"
    if OANDA_ENVIRONMENT == "live"
    else "https://api-fxpractice.oanda.com"
)

HEADERS = {
    "Authorization": f"Bearer {OANDA_API_TOKEN}",
    "Content-Type": "application/json"
}


def debug_fetch(pair: str, granularity: str, count: int = 10):
    print(f"\n{'='*60}")
    print(f"  Pair: {pair}  |  Granularity: {granularity}  |  count={count}")
    print(f"  Your UTC time right now: {datetime.now(timezone.utc).strftime('%H:%M:%S')}")
    print(f"{'='*60}")

    url    = f"{BASE_URL}/v3/instruments/{pair}/candles"
    params = {"granularity": granularity, "count": count, "price": "M"}

    r    = requests.get(url, headers=HEADERS, params=params, timeout=10)
    data = r.json()

    raw = data.get("candles", [])
    print(f"  OANDA returned {len(raw)} candles:\n")

    complete = []
    for i, c in enumerate(raw):
        is_complete = c.get("complete", False)
        t           = c["time"][:16].replace("T", " ")
        status      = "✅ COMPLETE" if is_complete else "🔄 FORMING  ← skipped by scanner"
        print(f"  [{i+1}] {t} UTC  →  {status}")
        if is_complete:
            complete.append(c)

    print(f"\n  After filtering — {len(complete)} complete candles remain:")
    if len(complete) >= 2:
        prev = complete[-2]["time"][:16].replace("T", " ")
        curr = complete[-1]["time"][:16].replace("T", " ")
        print(f"  candles[-2] = {prev} UTC  ← PREVIOUS candle (used for pattern)")
        print(f"  candles[-1] = {curr} UTC  ← CURRENT candle  (this shows in your alert)")
        print()

        now_utc = datetime.now(timezone.utc)
        now_str = now_utc.strftime("%Y-%m-%d %H:%M")
        if curr == now_str:
            print(f"  ✅ CORRECT — alert will show the just-closed candle")
        else:
            print(f"  ❌ WRONG   — alert is {now_str} but showing {curr}")
            print(f"     → We need to increase count further")
    print()


if __name__ == "__main__":
    print("\n" + "🔍 OANDA CANDLE DEBUG ".center(60, "="))
    print(f"  Running at: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} UTC")
    print("=" * 60)

    # Test all 5 timeframes on EUR/USD
    for tf in ["M15", "M30", "H1", "H4", "D"]:
        debug_fetch("EUR_USD", tf, count=10)

    print("=" * 60)
    print("  Paste the output above in the chat so we can fix it!")
    print("=" * 60 + "\n")