import sqlite3
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)
DB_FILE = "alerts.db"


def init_db():
    """Create the alerts table if it doesn't exist."""
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                pair        TEXT NOT NULL,
                timeframe   TEXT NOT NULL,
                pattern     TEXT NOT NULL,
                candle_time TEXT NOT NULL,
                sent_at     TEXT NOT NULL,
                UNIQUE(pair, timeframe, candle_time, pattern)
            )
        """)
        conn.commit()
    logger.info("Database initialized.")


def already_alerted(pair: str, timeframe: str, candle_time: str, pattern: str) -> bool:
    """Check if we already sent this exact alert."""
    with sqlite3.connect(DB_FILE) as conn:
        row = conn.execute(
            "SELECT id FROM alerts WHERE pair=? AND timeframe=? AND candle_time=? AND pattern=?",
            (pair, timeframe, candle_time, pattern)
        ).fetchone()
    return row is not None


def record_alert(pair: str, timeframe: str, candle_time: str, pattern: str):
    """Save a sent alert to the database."""
    with sqlite3.connect(DB_FILE) as conn:
        try:
            conn.execute(
                "INSERT INTO alerts (pair, timeframe, pattern, candle_time, sent_at) VALUES (?,?,?,?,?)",
                (pair, timeframe, pattern, candle_time, datetime.utcnow().isoformat())
            )
            conn.commit()
        except sqlite3.IntegrityError:
            pass  # Already exists, that's fine


def cleanup_old_alerts(days: int = 7):
    """Delete alerts older than N days to keep DB small."""
    cutoff = (datetime.utcnow() - timedelta(days=days)).isoformat()
    with sqlite3.connect(DB_FILE) as conn:
        deleted = conn.execute(
            "DELETE FROM alerts WHERE sent_at < ?", (cutoff,)
        ).rowcount
        conn.commit()
    if deleted:
        logger.info(f"Cleaned up {deleted} old alerts from database.")


def get_recent_alerts(limit: int = 20) -> list[dict]:
    """Return the most recent alerts (for debugging/summary)."""
    with sqlite3.connect(DB_FILE) as conn:
        rows = conn.execute(
            "SELECT pair, timeframe, pattern, candle_time, sent_at FROM alerts "
            "ORDER BY sent_at DESC LIMIT ?", (limit,)
        ).fetchall()
    return [
        {"pair": r[0], "timeframe": r[1], "pattern": r[2],
         "candle_time": r[3], "sent_at": r[4]}
        for r in rows
    ]
