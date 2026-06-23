"""
price_fetcher.py — Fetch OHLCV historical price data
Supports: NSE (India via yfinance .NS suffix) and US stocks (NYSE/NASDAQ)
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta


def get_price_history(symbol: str, period: str = "2y") -> pd.DataFrame:
    """
    Fetch OHLCV data for a symbol.
    period: '1y', '2y', '5y' etc.
    Returns DataFrame with columns: Open, High, Low, Close, Volume
    """
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period)
        if df.empty:
            return pd.DataFrame()
        df.index = pd.to_datetime(df.index)
        return df[["Open", "High", "Low", "Close", "Volume"]]
    except Exception as e:
        print(f"[price_fetcher] Error fetching {symbol}: {e}")
        return pd.DataFrame()


def get_current_price(symbol: str) -> dict:
    """Returns current price, day change %, 52w high/low."""
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.fast_info
        return {
            "symbol": symbol,
            "price": info.last_price,
            "day_change_pct": round(
                (info.last_price - info.previous_close) / info.previous_close * 100, 2
            ),
            "week52_high": info.year_high,
            "week52_low": info.year_low,
        }
    except Exception as e:
        print(f"[price_fetcher] Error fetching price for {symbol}: {e}")
        return {}
