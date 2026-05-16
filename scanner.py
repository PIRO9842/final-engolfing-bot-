#!/usr/bin/env python3
"""
FOREX ENGULFING PATTERN SCANNER
- Polls every 30 seconds
- Telegram commands: /stop, /status, /pause, /resume
- Runs 24/7, stops only on /stop command
"""

import time
import logging
import threading
import requests
from datetime import datetime, timezone

from config import PAIRS, TIMEFRAMES, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
from oanda_client import fetch_candles, test_connection
from patterns import detect_pattern
from notifier import send_telegram, build_alert_message
from database import init_db, already_alerted, record_alert, cleanup_old_alerts

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("scanner.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ── Global State ─────────────────────────────────────────────
is_running  = True   # False = fully stop the bot
is_paused   = False  # True  = skip scanning but keep listening
scan_count  = 0
alert_count = 0
start_time  = datetime.now(timezone.utc)


# ── Telegram Command Listener ─────────────────────────────────

def get_updates(offset: int) -> list:
    try:
        r = requests.get(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates",
            params={"offset": offset, "timeout": 10},
            timeout=15
        )
        return r.json().get("result", [])
    except Exception:
        return []


def handle_commands():
    """
    Runs in background thread.
    Listens for Telegram messages and handles commands.
    """
    global is_running, is_paused
    offset = 0

    logger.info("📲 Telegram command listener started")

    while is_running:
        updates = get_updates(offset)

        for update in updates:
            offset = update["update_id"] + 1

            # Only accept messages from your chat
            msg = update.get("message", {})
            chat_id = str(msg.get("chat", {}).get("id", ""))
            if chat_id != str(TELEGRAM_CHAT_ID):
                continue

            text = msg.get("text", "").strip().lower()
            logger.info(f"📩 Command received: {text}")

            if text == "/stop":
                send_telegram(
                    "⏹ <b>Scanner stopping...</b>\n"
                    "Send /start or restart the script to resume."
                )
                is_running = False

            elif text == "/pause":
                is_paused = True
                send_telegram(
                    "⏸ <b>Scanner paused.</b>\n"
                    "Send /resume to continue scanning."
                )

            elif text == "/resume":
                is_paused = False
                send_telegram("▶️ <b>Scanner resumed.</b> Back to scanning!")

            elif text == "/status":
                uptime  = datetime.now(timezone.utc) - start_time
                hours   = int(uptime.total_seconds() // 3600)
                minutes = int((uptime.total_seconds() % 3600) // 60)
                state   = "⏸ PAUSED" if is_paused else "✅ RUNNING"
                send_telegram(
                    f"📊 <b>Scanner Status</b>\n"
                    f"{'━'*22}\n"
                    f"State     : <b>{state}</b>\n"
                    f"Uptime    : <b>{hours}h {minutes}m</b>\n"
                    f"Scans done: <b>{scan_count}</b>\n"
                    f"Alerts sent: <b>{alert_count}</b>\n"
                    f"Pairs     : <b>{len(PAIRS)}</b>\n"
                    f"Timeframes: <b>{', '.join(TIMEFRAMES.keys())}</b>\n"
                    f"{'━'*22}"
                )

            elif text == "/help":
                send_telegram(
                    "🤖 <b>Available Commands</b>\n"
                    "{'━'*22}\n"
                    "/status  — show scanner info\n"
                    "/pause   — pause scanning\n"
                    "/resume  — resume scanning\n"
                    "/stop    — stop the bot completely\n"
                    "/help    — show this message"
                )

        time.sleep(2)  # check for new commands every 2 seconds


# ── Core Scanner ──────────────────────────────────────────────

def check_pair_timeframe(pair: str, tf_label: str, tf_granularity: str):
    global alert_count

    candles = fetch_candles(pair, tf_granularity)
    if not candles:
        return

    prev = candles[0]
    curr = candles[1]

    pattern = detect_pattern(prev, curr)
    if not pattern:
        return

    candle_time = curr["time"][:16]

    if already_alerted(pair, tf_label, candle_time, pattern):
        return

    msg     = build_alert_message(pair, tf_label, pattern, prev, curr)
    success = send_telegram(msg)

    if success:
        record_alert(pair, tf_label, candle_time, pattern)
        alert_count += 1
        logger.info(
            f"✅ {pattern.upper()} {pair.replace('_','/')} @ {tf_label} "
            f"candle={candle_time[11:16]} UTC"
        )


def scan_all():
    global scan_count

    if is_paused:
        logger.info("⏸ Paused — skipping scan")
        return

    now = datetime.now(timezone.utc).strftime("%H:%M:%S")
    logger.info(f"🔍 Scanning all pairs @ {now} UTC")

    for tf_label, tf_granularity in TIMEFRAMES.items():
        for pair in PAIRS:
            if not is_running:
                return
            check_pair_timeframe(pair, tf_label, tf_granularity)
            time.sleep(0.2)

    scan_count += 1
    cleanup_old_alerts(days=7)
    logger.info(f"✔ Scan #{scan_count} complete")


# ── Main ──────────────────────────────────────────────────────

def main():
    global is_running

    logger.info("=" * 50)
    logger.info("  FOREX ENGULFING SCANNER STARTING")
    logger.info("=" * 50)

    init_db()

    logger.info("Testing OANDA connection...")
    if not test_connection():
        logger.error("❌ OANDA connection failed!")
        send_telegram("❌ <b>Scanner failed!</b> OANDA API error.")
        return
    logger.info("✅ OANDA connected")

    send_telegram(
        f"🚀 <b>Engulfing Scanner LIVE!</b>\n"
        f"{'━'*22}\n"
        f"📊 Pairs      : <b>{len(PAIRS)} pairs</b>\n"
        f"⏱ Timeframes : <b>{', '.join(TIMEFRAMES.keys())}</b>\n"
        f"⚡ Polls every : <b>30 seconds</b>\n"
        f"{'━'*22}\n"
        f"Commands: /status /pause /resume /stop /help"
    )

    # Start command listener in background thread
    cmd_thread = threading.Thread(target=handle_commands, daemon=True)
    cmd_thread.start()

    # Main scan loop
    while is_running:
        scan_all()
        # Sleep in small chunks so /stop responds quickly
        for _ in range(30):
            if not is_running:
                break
            time.sleep(1)

    logger.info("Scanner stopped.")
    send_telegram("⏹ <b>Scanner fully stopped.</b>")


if __name__ == "__main__":
    main()