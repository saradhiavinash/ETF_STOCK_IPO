"""
stop_loss.py — ATR-based stop loss and trailing stop loss
"""

import pandas as pd
import ta


def get_stop_loss(df: pd.DataFrame, multiplier: float = 2.0) -> dict:
    """
    ATR-based stop loss.
    multiplier: 2.0 for long-term (wider stop), 1.5 for medium-term
    Returns: stop_loss price and trailing_stop (from recent swing high)
    """
    if df.empty or len(df) < 20:
        return {}

    try:
        atr = ta.volatility.AverageTrueRange(
            df["High"], df["Low"], df["Close"], window=14
        ).average_true_range().iloc[-1]

        current_price = df["Close"].iloc[-1]
        stop_loss = round(current_price - (multiplier * atr), 2)

        # Trailing stop: 8% below recent 20-day high (long-term friendly)
        recent_high = df["Close"].rolling(20).max().iloc[-1]
        trailing_stop = round(recent_high * 0.92, 2)

        return {
            "atr": round(atr, 2),
            "stop_loss": stop_loss,
            "trailing_stop": trailing_stop,
        }
    except Exception as e:
        print(f"[stop_loss] Error: {e}")
        return {}
