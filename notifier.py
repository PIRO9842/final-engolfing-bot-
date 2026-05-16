import requests
import logging
from datetime import datetime, timedelta
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

logger = logging.getLogger(__name__)

# Timeframe label → duration in minutes
TF_MINUTES = {
    "15m":   15,
    "30m":   30,
    "1H":    60,
    "4H":    240,
    "Daily": 1440,
}


def send_telegram(message: str) -> bool:
    url     = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id":    TELEGRAM_CHAT_ID,
        "text":       message,
        "parse_mode": "HTML"
    }
    try:
        r = requests.post(url, json=payload, timeout=10)
        r.raise_for_status()
        return True
    except Exception as e:
        logger.error(f"Telegram error: {e}")
        return False


def get_close_time(open_time_str: str, timeframe: str) -> str:
    """
    Candle open time + timeframe duration = candle close time.

    Example:
      open_time = "2026-05-15T19:30:00"
      timeframe = "15m"
      close_time = 19:30 + 15min = 19:45 ✅
    """
    minutes    = TF_MINUTES.get(timeframe, 0)
    open_dt    = datetime.fromisoformat(open_time_str[:19])
    close_dt   = open_dt + timedelta(minutes=minutes)
    return close_dt.strftime("%Y-%m-%d %H:%M")


def build_alert_message(pair: str, timeframe: str, pattern: str,
                        prev: dict, curr: dict) -> str:
    pair_display = pair.replace("_", "/")

    # Show CLOSE time not open time
    close_time = get_close_time(curr["time"], timeframe)

    if pattern == "bullish":
        emoji  = "🟢"
        label  = "BULLISH ENGULFING"
        action = "📈 Potential <b>LONG</b> opportunity"
        arrow  = "⬆️"
    else:
        emoji  = "🔴"
        label  = "BEARISH ENGULFING"
        action = "📉 Potential <b>SHORT</b> opportunity"
        arrow  = "⬇️"

    prev_body = abs(prev["close"] - prev["open"])
    curr_body = abs(curr["close"] - curr["open"])
    strength  = round(curr_body / prev_body, 2) if prev_body > 0 else 1.0

    return (
        f"{emoji} <b>{label}</b> {arrow}\n"
        f"{'━'*22}\n"
        f"📊 Pair        : <b>{pair_display}</b>\n"
        f"⏱ Timeframe   : <b>{timeframe}</b>\n"
        f"🕐 Closed at   : <b>{close_time} UTC</b>\n"
        f"{'━'*22}\n"
        f"Prev  O: {prev['open']:.5f}  C: {prev['close']:.5f}\n"
        f"Curr  O: {curr['open']:.5f}  C: {curr['close']:.5f}\n"
        f"💪 Strength    : {strength}x\n"
        f"{'━'*22}\n"
        f"{action}\n"
        f"⚠️ Always use proper risk management!"
    )