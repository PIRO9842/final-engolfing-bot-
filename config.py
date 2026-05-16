# ================================================================
#  FOREX ENGULFING SCANNER — CONFIG
#  Fill in your details below. That's all you need to touch.
# ================================================================

# ----------------------------------------------------------------
# 1. OANDA API
#    Steps:
#    a) Go to https://www.oanda.com/register/ → open free account
#    b) Login → My Account → Manage API Access → Generate Token
#    c) Paste the token below
#    d) Your Account ID is shown on your dashboard (e.g. 101-001-XXXXXXX)
#    e) Use "practice" for demo account, "live" for real account
# ----------------------------------------------------------------
OANDA_API_TOKEN   = "dfb28312b0afc3fcc8cd4ffa0aacd060-9e1cdec0b0167c674bbf4e2d93606018"
OANDA_ACCOUNT_ID  = "101-004-39327353-001"
OANDA_ENVIRONMENT = "practice"   # "practice" or "live"
# ----------------------------------------------------------------
# 2. TELEGRAM
#    Steps:
#    a) Open Telegram → search @BotFather → type /newbot
#    b) Give it a name → copy the token it gives you
#    c) Open this URL in browser (after starting a chat with your bot):
#       https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates
#    d) Send your bot any message, refresh URL, copy "id" from "chat"
# ----------------------------------------------------------------
TELEGRAM_BOT_TOKEN = "8714769652:AAG0G5xkbbbdZPA95T54JE24KZgD4QMSWM8"
TELEGRAM_CHAT_ID   = "6271673623"

# ----------------------------------------------------------------
# 3. PAIRS TO MONITOR
#    OANDA format uses underscore: EUR_USD, GBP_JPY etc.
#    Add/remove any pairs you want.
# ----------------------------------------------------------------
PAIRS = [
    "EUR_USD", "GBP_USD", "USD_JPY", "USD_CHF",
    "AUD_USD", "NZD_USD", "USD_CAD", "EUR_GBP",
    "EUR_JPY", "GBP_JPY", "EUR_CHF", "AUD_JPY",
    "GBP_CHF", "EUR_AUD", "EUR_CAD", "GBP_AUD",
    "GBP_CAD", "AUD_CAD", "AUD_CHF", "AUD_NZD",
    "NZD_JPY", "CAD_JPY", "CHF_JPY", "NZD_CAD",
    "EUR_NZD", "GBP_NZD", "NZD_CHF", "USD_SGD",
    "CAD_CHF"
]

# ----------------------------------------------------------------
# 4. TIMEFRAMES
#    Format: "Label": "OANDA_granularity"
#    OANDA supports: S5,S10,S30,M1,M2,M4,M5,M10,M15,M30,
#                    H1,H2,H3,H4,H6,H8,H12,D,W,M
# ----------------------------------------------------------------
TIMEFRAMES = {
    
    "1H":    "H1",
    "4H":    "H4",
    "Daily": "D",
}

# ----------------------------------------------------------------
# 5. SCANNER SETTINGS
# ----------------------------------------------------------------
CANDLE_COUNT       = 7     # How many candles to fetch per check (min 3)
SCAN_INTERVAL_MIN  = 15     # How often to scan (minutes)
MIN_BODY_RATIO     = 1.1    # Current candle body must be >= N x previous body
                            # Set to 1.0 to detect all engulfing patterns
                            # Set to 1.5 for stronger signals only
