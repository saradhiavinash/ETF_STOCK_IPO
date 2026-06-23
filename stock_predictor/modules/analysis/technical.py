"""
technical.py — Technical indicators for long-term stock analysis
Uses: RSI, MACD, EMA (50, 200), Bollinger Bands, Volume MA
"""

import pandas as pd
import ta


def get_technical_signals(df: pd.DataFrame) -> dict:
    """
    Input: OHLCV DataFrame (at least 200 rows for EMA200)
    Returns: dict of signal strings and numeric scores
    """
    if df.empty or len(df) < 50:
        return {"error": "Insufficient data"}

    close = df["Close"]
    volume = df["Volume"]

    # RSI
    rsi = ta.momentum.RSIIndicator(close, window=14).rsi().iloc[-1]

    # MACD
    macd_obj = ta.trend.MACD(close)
    macd_line = macd_obj.macd().iloc[-1]
    macd_signal = macd_obj.macd_signal().iloc[-1]
    macd_crossover = "BULLISH" if macd_line > macd_signal else "BEARISH"

    # EMAs
    ema50 = ta.trend.EMAIndicator(close, window=50).ema_indicator().iloc[-1]
    ema200 = ta.trend.EMAIndicator(close, window=200).ema_indicator().iloc[-1] if len(df) >= 200 else None
    current_price = close.iloc[-1]

    ema_trend = "UPTREND" if current_price > ema50 else "DOWNTREND"
    golden_cross = None
    if ema200:
        golden_cross = "GOLDEN CROSS" if ema50 > ema200 else "DEATH CROSS"

    # Bollinger Bands
    bb = ta.volatility.BollingerBands(close)
    bb_upper = bb.bollinger_hband().iloc[-1]
    bb_lower = bb.bollinger_lband().iloc[-1]
    if current_price <= bb_lower:
        bb_signal = "OVERSOLD (BUY)"
    elif current_price >= bb_upper:
        bb_signal = "OVERBOUGHT (SELL)"
    else:
        bb_signal = "NEUTRAL"

    # Volume
    vol_ma20 = volume.rolling(20).mean().iloc[-1]
    vol_signal = "HIGH VOLUME" if volume.iloc[-1] > vol_ma20 * 1.5 else "NORMAL"

    # Score: -3 to +3
    score = 0
    if rsi < 40: score += 1
    elif rsi > 65: score -= 1
    if macd_crossover == "BULLISH": score += 1
    else: score -= 1
    if ema_trend == "UPTREND": score += 1
    else: score -= 1

    return {
        "rsi": round(rsi, 1),
        "macd": macd_crossover,
        "ema_trend": ema_trend,
        "golden_cross": golden_cross,
        "bollinger": bb_signal,
        "volume": vol_signal,
        "ema50": round(ema50, 2),
        "ema200": round(ema200, 2) if ema200 else None,
        "score": score,  # -3 to +3
    }
