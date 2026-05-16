"""
Run: python test_fix2.py
Tests different API call methods to find what actually works.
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

now = datetime.now(timezone.utc)
print(f"Your UTC time: {now.strftime('%Y-%m-%d %H:%M:%S')}\n")

# ── Test 1: Simple count fetch (original method) ─────────────
print("="*55)
print("TEST 1: Simple count=5 fetch (no 'to' param)")
r = requests.get(
    f"{BASE_URL}/v3/instruments/EUR_USD/candles",
    headers=HEADERS,
    params={"granularity": "M15", "count": 5, "price": "M"},
    timeout=10
)
raw = r.json().get("candles", [])
print(f"Returned {len(raw)} candles:")
for i, c in enumerate(raw):
    t        = c["time"][:16].replace("T", " ")
    complete = c.get("complete", "?")
    print(f"  [{i}] {t} UTC  complete={complete}")

# ── Test 2: Using 'to' with Z suffix ─────────────────────────
print("\n" + "="*55)
print("TEST 2: fetch with 'to' param using Z suffix")
fetch_to = (now + timedelta(minutes=15)).strftime("%Y-%m-%dT%H:%M:%SZ")
print(f"  'to' value: {fetch_to}")
r = requests.get(
    f"{BASE_URL}/v3/instruments/EUR_USD/candles",
    headers=HEADERS,
    params={"granularity": "M15", "count": 5, "price": "M", "to": fetch_to},
    timeout=10
)
print(f"  Status: {r.status_code}")
raw = r.json().get("candles", [])
print(f"  Returned {len(raw)} candles:")
for i, c in enumerate(raw):
    t        = c["time"][:16].replace("T", " ")
    complete = c.get("complete", "?")
    print(f"  [{i}] {t} UTC  complete={complete}")

# ── Test 3: Using RFC3339 format ──────────────────────────────
print("\n" + "="*55)
print("TEST 3: fetch with 'to' param using +00:00 format")
fetch_to2 = (now + timedelta(minutes=15)).strftime("%Y-%m-%dT%H:%M:%S+00:00")
print(f"  'to' value: {fetch_to2}")
r = requests.get(
    f"{BASE_URL}/v3/instruments/EUR_USD/candles",
    headers=HEADERS,
    params={"granularity": "M15", "count": 5, "price": "M", "to": fetch_to2},
    timeout=10
)
print(f"  Status: {r.status_code}")
raw = r.json().get("candles", [])
print(f"  Returned {len(raw)} candles:")
for i, c in enumerate(raw):
    t        = c["time"][:16].replace("T", " ")
    complete = c.get("complete", "?")
    print(f"  [{i}] {t} UTC  complete={complete}")

# ── Test 4: Unix timestamp ────────────────────────────────────
print("\n" + "="*55)
print("TEST 4: fetch with 'to' as unix timestamp")
unix_to = int((now + timedelta(minutes=15)).timestamp())
print(f"  'to' value: {unix_to}")
r = requests.get(
    f"{BASE_URL}/v3/instruments/EUR_USD/candles",
    headers=HEADERS,
    params={"granularity": "M15", "count": 5, "price": "M", "to": unix_to},
    timeout=10
)
print(f"  Status: {r.status_code}")
raw = r.json().get("candles", [])
print(f"  Returned {len(raw)} candles:")
for i, c in enumerate(raw):
    t        = c["time"][:16].replace("T", " ")
    complete = c.get("complete  ", "?")
    print(f"  [{i}] {t} UTC  complete={complete}")

print("\n" + "="*55)
print("DONE — paste full output above")