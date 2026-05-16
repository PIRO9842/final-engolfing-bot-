# 📈 Forex Engulfing Pattern Scanner
### Real-time alerts via Telegram | Powered by OANDA API (Free)

---

## 📁 Files Overview

| File | Purpose |
|------|---------|
| `config.py` | ⚙️ Your settings — edit this first |
| `scanner.py` | 🚀 Main script — run this |
| `oanda_client.py` | 📡 Fetches candles from OANDA |
| `patterns.py` | 🔍 Detects engulfing patterns |
| `notifier.py` | 📱 Sends Telegram alerts |
| `database.py` | 🗄️ Saves alerts to SQLite (no duplicates) |
| `requirements.txt` | 📦 Python dependencies |

---

## 🚀 Setup (One Time Only)

### Step 1 — Install Python
Download Python 3.11+ from https://python.org
Make sure to check "Add to PATH" during install.

### Step 2 — Install dependencies
Open a terminal in this folder and run:
```
pip install -r requirements.txt
```

### Step 3 — Get your OANDA API token (Free)
1. Go to https://www.oanda.com/register/
2. Create a FREE practice account (no real money needed)
3. Login → top right menu → "Manage API Access"
4. Click "Generate" → copy the token
5. Your Account ID is on your dashboard (looks like: 101-001-XXXXXXX)
6. Paste both into config.py

### Step 4 — Set up Telegram Bot (Free)
1. Open Telegram → search for **@BotFather**
2. Send: `/newbot`
3. Give it any name (e.g. "My Forex Scanner")
4. Copy the token it gives you → paste into config.py as TELEGRAM_BOT_TOKEN
5. Start a chat with your new bot (search its name, press Start)
6. Visit this URL in your browser (replace YOUR_TOKEN):
   `https://api.telegram.org/botYOUR_TOKEN/getUpdates`
7. Send your bot any message (e.g. "hello"), then refresh the URL
8. Find `"chat":{"id": 123456789}` — copy that number → paste as TELEGRAM_CHAT_ID

### Step 5 — Run the scanner
```
python scanner.py
```

You'll get a Telegram message immediately confirming it's live! ✅

---

## 🔄 Keep It Running 24/7

### On Windows (Task Scheduler)
1. Open Task Scheduler → Create Basic Task
2. Trigger: "When computer starts"
3. Action: Start a program → `python` with argument `C:\path\to\scanner.py`

### On Mac/Linux (cron)
```bash
crontab -e
# Add this line (adjust path):
@reboot cd /path/to/forex_scanner && python scanner.py >> scanner.log 2>&1
```

### On a VPS (recommended for true 24/7)
```bash
# Install dependencies
pip install -r requirements.txt

# Run with nohup (keeps running after you disconnect)
nohup python scanner.py &

# Or use screen
screen -S scanner
python scanner.py
# Press Ctrl+A then D to detach
```

---

## 📬 What Your Telegram Alerts Look Like

```
🟢 BULLISH ENGULFING ⬆️
━━━━━━━━━━━━━━━━━━━━━━
📊 Pair       : GBP/JPY
⏱ Timeframe  : 4H
🕐 Time       : 2026-05-08 08:00 UTC
━━━━━━━━━━━━━━━━━━━━━━
Prev  O: 193.24100  C: 192.87300
Curr  O: 192.81000  C: 193.65200
💪 Strength   : 1.82x
━━━━━━━━━━━━━━━━━━━━━━
📈 Potential LONG opportunity
⚠️ Always use proper risk management!
```

---

## ⚙️ Customization Tips

**Only want alerts on higher timeframes?**
Edit TIMEFRAMES in config.py — remove "15m" and "30m"

**Only want strong signals?**
Change MIN_BODY_RATIO = 1.5 in config.py
(Current candle must be 1.5x bigger than previous)

**Add more pairs?**
Add any OANDA pair in the PAIRS list using underscore format: "XAU_USD" for Gold!

---

## ❓ Troubleshooting

| Problem | Fix |
|---------|-----|
| "OANDA API connection failed" | Check your token in config.py, make sure no extra spaces |
| No Telegram message | Verify you messaged your bot first before getting the chat ID |
| "Not enough candles" | Normal during weekends (forex market closed) |
| Scanner stops randomly | Use a VPS or the cron/Task Scheduler method above |
