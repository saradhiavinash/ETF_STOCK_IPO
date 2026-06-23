"""
macro_fetcher.py — Fetch macro-level indicators
Includes: FII/DII flow (NSE), RBI repo rate, USD/INR
"""

import requests
import yfinance as yf


def get_usdinr() -> float:
    """Returns current USD/INR exchange rate."""
    try:
        ticker = yf.Ticker("USDINR=X")
        return ticker.fast_info.last_price
    except Exception:
        return None


def get_nifty50_trend() -> dict:
    """Returns Nifty 50 recent trend data."""
    try:
        ticker = yf.Ticker("^NSEI")
        hist = ticker.history(period="3mo")
        if hist.empty:
            return {}
        current = hist["Close"].iloc[-1]
        start = hist["Close"].iloc[0]
        return {
            "nifty_current": round(current, 2),
            "nifty_3m_change_pct": round((current - start) / start * 100, 2),
        }
    except Exception as e:
        print(f"[macro_fetcher] Error: {e}")
        return {}
