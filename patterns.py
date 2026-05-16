from config import MIN_BODY_RATIO


def body_size(c: dict) -> float:
    return abs(c["close"] - c["open"])


def detect_pattern(prev: dict, curr: dict) -> str | None:
    """
    Takes exactly two candles: prev and curr.
    Returns 'bullish', 'bearish', or None.

    Bullish engulfing:
      - prev is red (close < open)
      - curr is green (close > open)
      - curr body fully covers prev body
      - curr body >= MIN_BODY_RATIO * prev body

    Bearish engulfing:
      - prev is green (close > open)
      - curr is red (close < open)
      - curr body fully covers prev body
      - curr body >= MIN_BODY_RATIO * prev body
    """
    prev_body = body_size(prev)
    curr_body = body_size(curr)

    if curr_body < prev_body * MIN_BODY_RATIO:
        return None

    # Bullish engulfing
    if (prev["close"] < prev["open"] and          # prev is red
        curr["close"] > curr["open"] and           # curr is green
        curr["open"]  <= prev["close"] and         # curr opens below prev close
        curr["close"] >= prev["open"]):            # curr closes above prev open
        return "bullish"

    # Bearish engulfing
    if (prev["close"] > prev["open"] and           # prev is green
        curr["close"] < curr["open"] and           # curr is red
        curr["open"]  >= prev["close"] and         # curr opens above prev close
        curr["close"] <= prev["open"]):            # curr closes below prev open
        return "bearish"

    return None