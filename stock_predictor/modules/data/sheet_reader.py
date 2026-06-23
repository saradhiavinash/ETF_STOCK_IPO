"""
sheet_reader.py — Read stock portfolio & signals list from Google Sheets CSV export
Mirrors ETF screener logic exactly. Same sheet format, different sheet ID.

Sheet layout (confirmed):
  Row 0: empty
  Row 1: [_, "Dash board", _, _, _, _, "Profit booked", _, _, _]
  Row 2: [_, "Stocks", "Units", "Avg price", "Invested", _, "Stocks", "Units", "Avg price", "Profit"]
  Row 3+: data

  Col 1: Symbol        (stock ticker, e.g. SIEMENS, RELIANCE)
  Col 2: Units         (units held; empty = tracking only, no position)
  Col 3: Avg price     (average buy price)
  Col 4: Invested      (formula, ignored)
  Col 5: (divider, empty)
  Col 6: Profit-booked symbol
  Col 7: Units sold
  Col 8: Sell price
  Col 9: Profit        (formula, ignored)
"""

import os
import json
import math
import pandas as pd
import streamlit as st

GOOGLE_SHEET_CSV = (
    "https://docs.google.com/spreadsheets/d/"
    "1S_pl68J22LP7lXZOJ1JxBLjFcTJJm9vuZZiEDUtx7ko/export?format=csv&gid=1310406569"
)

PORTFOLIO_FILE = os.path.join(os.path.dirname(__file__), "../../watchlist.json")

# ── Stock metadata lookup (label, risk, yf_symbol) ───────────────────────────
# Add known stocks here. Unknown symbols get sensible defaults.

STOCK_METADATA = {
    "SIEMENS":    {"label": "Siemens India",           "yf_symbol": "SIEMENS.NS",    "risk": "Medium"},
    "RELIANCE":   {"label": "Reliance Industries",     "yf_symbol": "RELIANCE.NS",   "risk": "Medium"},
    "INFY":       {"label": "Infosys",                 "yf_symbol": "INFY.NS",       "risk": "Medium"},
    "TCS":        {"label": "Tata Consultancy",        "yf_symbol": "TCS.NS",        "risk": "Low"},
    "HDFCBANK":   {"label": "HDFC Bank",               "yf_symbol": "HDFCBANK.NS",   "risk": "Low"},
    "ICICIBANK":  {"label": "ICICI Bank",              "yf_symbol": "ICICIBANK.NS",  "risk": "Low"},
    "SBIN":       {"label": "State Bank of India",     "yf_symbol": "SBIN.NS",       "risk": "Medium"},
    "TATASTEEL":  {"label": "Tata Steel",              "yf_symbol": "TATASTEEL.NS",  "risk": "High"},
    "WIPRO":      {"label": "Wipro",                   "yf_symbol": "WIPRO.NS",      "risk": "Medium"},
    "BHARTIARTL": {"label": "Bharti Airtel",           "yf_symbol": "BHARTIARTL.NS", "risk": "Medium"},
    "TITAN":      {"label": "Titan Company",           "yf_symbol": "TITAN.NS",      "risk": "Medium"},
    "BAJFINANCE": {"label": "Bajaj Finance",           "yf_symbol": "BAJFINANCE.NS", "risk": "High"},
    "MARUTI":     {"label": "Maruti Suzuki",           "yf_symbol": "MARUTI.NS",     "risk": "Medium"},
    "SUNPHARMA":  {"label": "Sun Pharma",              "yf_symbol": "SUNPHARMA.NS",  "risk": "Medium"},
    "LT":         {"label": "Larsen & Toubro",         "yf_symbol": "LT.NS",         "risk": "Medium"},
}

RISK_COLORS = {
    "Low":    "#28a745",
    "Medium": "#fd7e14",
    "High":   "#dc3545",
}


def stock_meta(sym: str) -> dict:
    """Return metadata for a stock symbol, or sensible defaults for unknowns."""
    m = STOCK_METADATA.get(sym.upper())
    if m:
        return {**m, "risk_color": RISK_COLORS.get(m["risk"], "#fd7e14")}
    # Default: assume NSE-listed Indian stock
    return {
        "label":      sym,
        "yf_symbol":  f"{sym}.NS",
        "risk":       "Medium",
        "risk_color": "#fd7e14",
    }


# ── Helpers ───────────────────────────────────────────────────────────────────

def _safe_float(val):
    try:
        f = float(str(val).replace(",", ""))
        return None if math.isnan(f) else f
    except (ValueError, TypeError):
        return None


def _is_skip(sym: str) -> bool:
    return sym.upper() in ("", "NAN", "NONE", "STOCKS", "SYMBOL", "N/A", "NA", "-", "#N/A")


# ── Loaders (mirrors ETF screener exactly) ────────────────────────────────────

@st.cache_data(ttl=60)
def load_portfolio() -> list[dict]:
    """
    Load stocks with units > 0 (active holdings) from Google Sheet.
    Falls back to watchlist.json if sheet fails.
    Mirrors ETF screener's load_portfolio().
    """
    try:
        df = pd.read_csv(GOOGLE_SHEET_CSV, header=None, dtype=str)
        portfolio = []
        for i in range(3, len(df)):
            row = df.iloc[i]
            sym = str(row.iloc[1]).strip().upper()
            if not sym or _is_skip(sym):
                continue
            try:
                units    = float(row.iloc[2])
                avg_cost = float(row.iloc[3])
            except (ValueError, TypeError):
                continue
            if math.isnan(units) or math.isnan(avg_cost) or units <= 0 or avg_cost <= 0:
                continue
            m = stock_meta(sym)
            portfolio.append({
                "label":      m["label"],
                "nse_symbol": sym,
                "yf_symbol":  m["yf_symbol"],
                "units":      units,
                "avg_cost":   avg_cost,
                "risk":       m["risk"],
                "risk_color": m["risk_color"],
            })
        if portfolio:
            return portfolio
    except Exception:
        pass
    # Fallback
    if os.path.exists(PORTFOLIO_FILE):
        with open(PORTFOLIO_FILE, "r", encoding="utf-8-sig") as f:
            return json.load(f)
    return []


@st.cache_data(ttl=60)
def load_sheet_stocks() -> list[dict] | None:
    """
    Load ALL stocks from sheet (including those with no units = tracking only).
    Used to drive the signals table.
    Mirrors ETF screener's load_sheet_etfs().
    """
    try:
        df = pd.read_csv(GOOGLE_SHEET_CSV, header=None, dtype=str)
        stocks = []
        seen = set()
        for i in range(3, len(df)):
            row = df.iloc[i]
            sym = str(row.iloc[1]).strip().upper()
            if not sym or _is_skip(sym) or sym in seen:
                continue
            seen.add(sym)
            m = stock_meta(sym)
            stocks.append({
                "nse_symbol": sym,
                "yf_symbol":  m["yf_symbol"],
                "label":      m["label"],
                "risk":       m["risk"],
                "risk_color": m["risk_color"],
            })
        return stocks if stocks else None
    except Exception:
        return None


@st.cache_data(ttl=60)
def load_profit_booked() -> list[dict]:
    """
    Load profit-booked entries from right-side columns of sheet.
    Col 6=symbol, 7=units_sold, 8=sell_price.
    Mirrors ETF screener's load_profit_booked().
    """
    try:
        df = pd.read_csv(GOOGLE_SHEET_CSV, header=None, dtype=str)
        booked = []
        for i in range(3, len(df)):
            row = df.iloc[i]
            if len(row) < 9:
                continue
            sym = str(row.iloc[6]).strip().upper()
            if not sym or _is_skip(sym):
                continue
            try:
                units_sold = float(row.iloc[7])
                sell_price = float(row.iloc[8])
            except (ValueError, TypeError):
                continue
            if math.isnan(units_sold) or math.isnan(sell_price) or units_sold <= 0 or sell_price <= 0:
                continue
            booked.append({"nse_symbol": sym, "units_sold": units_sold, "sell_price": sell_price})
        return booked
    except Exception:
        return []


# ── Debug helper (used by app.py expander) ────────────────────────────────────

@st.cache_data(ttl=60)
def _fetch_raw() -> pd.DataFrame | None:
    try:
        return pd.read_csv(GOOGLE_SHEET_CSV, header=None, dtype=str)
    except Exception:
        return None


def _detect_columns(df: pd.DataFrame) -> tuple[int, dict]:
    return 3, {"symbol": 1, "units": 2, "avg_cost": 3, "pb_symbol": 6, "pb_units": 7, "pb_price": 8}
