"""
fundamental_fetcher.py — Fetch fundamental data via yfinance
Metrics: P/E, EPS, Revenue growth, ROE, Debt/Equity, Market Cap
"""

import yfinance as yf


def get_fundamentals(symbol: str) -> dict:
    """
    Returns key fundamental metrics for long-term analysis.
    """
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        return {
            "symbol": symbol,
            "pe_ratio": info.get("trailingPE"),
            "forward_pe": info.get("forwardPE"),
            "eps": info.get("trailingEps"),
            "eps_growth_yoy": info.get("earningsGrowth"),          # YoY EPS growth
            "revenue_growth": info.get("revenueGrowth"),           # YoY revenue growth
            "roe": info.get("returnOnEquity"),                     # Return on Equity
            "debt_to_equity": info.get("debtToEquity"),
            "current_ratio": info.get("currentRatio"),
            "profit_margin": info.get("profitMargins"),
            "market_cap": info.get("marketCap"),
            "dividend_yield": info.get("dividendYield"),
            "beta": info.get("beta"),
            "sector": info.get("sector"),
            "industry": info.get("industry"),
        }
    except Exception as e:
        print(f"[fundamental_fetcher] Error for {symbol}: {e}")
        return {}
