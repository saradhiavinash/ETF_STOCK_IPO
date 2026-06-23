"""
Stock Predictor Dashboard
Technical signals for stocks (same approach as ETF screener)
Data source: Google Sheets (same format as ETF screener dashboard)
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import pandas as pd
import streamlit as st
from streamlit_autorefresh import st_autorefresh
from datetime import datetime
import yfinance as yf
import ta
from modules.data.sheet_reader import (
    load_sheet_stocks, load_portfolio,
)
from modules.data.price_fetcher import get_current_price, get_price_history

st.set_page_config(
    page_title="Stock Predictor",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Auto-refresh every 10 minutes
st_autorefresh(interval=10 * 60 * 1000, key="auto_refresh")

# Constants
BASE_TARGET = 3.0
STOP_LOSS   = 2.0

# Hide sidebar toggle
st.markdown('<style>[data-testid="collapsedControl"]{display:none}</style>', unsafe_allow_html=True)

st.title("📈 Stock Signal Dashboard")
st.caption(f"{datetime.now().strftime('%d %b %Y, %I:%M %p')} IST  |  Auto-refreshes every 10 min")

# ── Load data from Google Sheet ───────────────────────────────────────────────
sheet_stocks  = load_sheet_stocks() or []
portfolio     = load_portfolio()

# Create portfolio map for quick lookup
portfolio_map = {p["nse_symbol"]: p for p in portfolio}

# ── Portfolio Summary ─────────────────────────────────────────────────────────
if portfolio:
    total_invested = 0.0
    total_current  = 0.0
    for p in portfolio:
        try:
            df_p = get_price_history(p["yf_symbol"], period="1y")
            if df_p.empty:
                continue
            price_p   = get_current_price(p["yf_symbol"])
            current_price = price_p.get("price") if price_p else round(float(df_p["Close"].iloc[-1]), 2)
            invested  = round(p["avg_cost"] * p["units"], 2)
            current   = round(current_price * p["units"], 2)
            total_invested += invested
            total_current  += current
        except Exception:
            continue
    
    # Summary bar
    st.markdown(f'''
    <div style="background:#e7f3ff;padding:14px 20px;border-radius:10px;border-left:6px solid #0d6efd;display:flex;gap:40px;flex-wrap:wrap;margin-bottom:10px">
        <div><div style="font-size:0.8rem;color:#555">Total Invested</div>
             <div style="font-size:1.3rem;font-weight:700">&#8377;{total_invested:,.0f}</div></div>
        <div><div style="font-size:0.8rem;color:#555">Current Value</div>
             <div style="font-size:1.3rem;font-weight:700">&#8377;{total_current:,.0f}</div></div>
    </div>
    ''', unsafe_allow_html=True)

st.divider()

# ── Technical signal computation (same as ETF screener) ──────────────────────
def compute_signals(df, avg_cost=None):
    """Compute technical signals using RSI, MACD, EMA (same as ETF screener)."""
    close   = df["Close"]
    rsi_val = round(float(ta.momentum.RSIIndicator(close, window=14).rsi().iloc[-1]), 1)
    macd_o  = ta.trend.MACD(close)
    macd_v  = float(macd_o.macd().iloc[-1])
    macd_s  = float(macd_o.macd_signal().iloc[-1])
    ema9    = float(close.ewm(span=9).mean().iloc[-1])
    ema21   = float(close.ewm(span=21).mean().iloc[-1])
    ema200  = float(close.ewm(span=200).mean().iloc[-1])
    price   = round(float(close.iloc[-1]), 2)
    prev    = round(float(close.iloc[-2]), 2)
    day_chg = round(((price - prev) / prev) * 100, 2)
    low_52w = round(float(close.tail(252).min()), 2)
    
    score = 0
    if rsi_val < 40:    score += 1
    elif rsi_val > 65:  score -= 1
    if macd_v > macd_s: score += 1
    else:               score -= 1
    if ema9 > ema21:    score += 1
    else:               score -= 1
    
    if score >= 2:
        action = "BUY";  target_pct = 5.0 if score == 3 else BASE_TARGET
    elif score <= -2:
        action = "SELL"; target_pct = 0.0
    else:
        action = "HOLD"; target_pct = 0.0
    
    # Buy probability (same as ETF screener)
    score_base = {-3: 10, -2: 20, -1: 35, 0: 45, 1: 55, 2: 68, 3: 83}[score]
    rsi_bonus  = round((50 - rsi_val) * 0.3)
    macd_bonus = 5 if macd_v > macd_s else -5
    deep_oversold  = 15 if rsi_val < 35 else 0
    below_avg      = 10 if (avg_cost and price < avg_cost) else 0
    near_52w_low   = 10 if low_52w > 0 and (price - low_52w) / low_52w < 0.08 else 0
    above_ema200   = -10 if price > ema200 * 1.15 else 0
    buy_prob = min(95, max(5, score_base + rsi_bonus + macd_bonus
                              + deep_oversold + below_avg + near_52w_low + above_ema200))
    
    return dict(price=price, day_chg=day_chg, rsi=rsi_val,
                score=score, action=action, target_pct=target_pct, buy_prob=buy_prob)

# ── Signals table ─────────────────────────────────────────────────────────────
st.subheader("📊 Stock Signals")

if not sheet_stocks:
    st.warning(
        "No stocks loaded yet. Add stock symbols to column B (row 4 onwards) in your sheet: "
        "[📝 Open Google Sheet](https://docs.google.com/spreadsheets/d/1S_pl68J22LP7lXZOJ1JxBLjFcTJJm9vuZZiEDUtx7ko/edit#gid=1310406569)"
    )
else:
    rows = []
    for stock in sheet_stocks:
        try:
            # Get price history
            df = get_price_history(stock["yf_symbol"], period="1y")
            if df.empty or len(df) < 50:
                continue
            
            # Get current price
            price_info = get_current_price(stock["yf_symbol"])
            if not price_info:
                continue
            
            # Compute signals
            nse = stock["nse_symbol"]
            avg_cost = portfolio_map[nse]["avg_cost"] if nse in portfolio_map else None
            sig = compute_signals(df, avg_cost=avg_cost)
            
            price = price_info.get("price", sig["price"])
            day_chg = price_info.get("day_change_pct", sig["day_chg"])
            sl_price = round(price * (1 - STOP_LOSS / 100), 2)
            tgt_price = round(price * (1 + sig["target_pct"] / 100), 2) if sig["target_pct"] > 0 else None
            day_str = f"{'+' if day_chg>=0 else ''}{day_chg}%"
            
            # Simple signal icon (same as ETF screener for watchlist)
            tech_icon = {"BUY": "🟢 BUY", "SELL": "🔴 SELL", "HOLD": "🟡 HOLD"}.get(sig["action"])
            
            rows.append({
                "Stock":        stock["label"],
                "Symbol":       nse,
                "Risk":         stock.get("risk", "Medium"),
                "Signal":       tech_icon,
                "Score":        f"{sig['score']}/3",
                "Price (₹)":    price,
                "Today %":      day_str,
                "RSI":          sig["rsi"],
                "Buy Prob %":   sig["buy_prob"],
                "Stop Loss":    sl_price,
                "Target":       tgt_price if tgt_price else "—",
                "52w Low":      round(price_info.get("week52_low", 0), 2) if price_info.get("week52_low") else "—",
                "52w High":     round(price_info.get("week52_high", 0), 2) if price_info.get("week52_high") else "—",
            })
        except Exception as e:
            print(f"Error analyzing {stock['label']}: {e}")
            continue
    
    if rows:
        df_signals = pd.DataFrame(rows)
        
        # Styling functions (same as ETF screener)
        def color_signal(val):
            v = str(val)
            if "BUY" in v:  return "color:#28a745;font-weight:700"
            if "SELL" in v: return "color:#dc3545;font-weight:700"
            if "HOLD" in v: return "color:#fd7e14;font-weight:700"
            return ""
        
        def color_risk(val):
            m = {"Low": "#28a745", "Medium": "#fd7e14", "High": "#dc3545"}
            return f"color:{m.get(val,'#fd7e14')};font-weight:600"
        
        def color_prob(val):
            try:
                v = int(val)
                if v >= 70:   return "color:#28a745;font-weight:700"
                elif v >= 50: return "color:#fd7e14;font-weight:700"
                else:         return "color:#dc3545;font-weight:700"
            except: return ""
        
        styled = (
            df_signals.style
            .map(color_signal, subset=["Signal"])
            .map(color_risk,   subset=["Risk"])
            .map(color_prob,   subset=["Buy Prob %"])
            .set_properties(**{"font-size": "0.88rem"})
        )
        
        st.caption(
            "💡 **Signal** = BUY/HOLD/SELL based on RSI, MACD, EMA.  "
            "**Score** = -3 to +3 technical strength.  "
            "**Buy Prob %** = probability-weighted buy signal (higher is better)."
        )
        st.dataframe(styled, hide_index=True, height=500)
    else:
        st.error("❌ No signals generated. Check that stock symbols are valid.")

st.divider()

# ── Footer info ───────────────────────────────────────────────────────────────
st.info(
    "📊 Stocks are loaded automatically from your **[Google Sheet]("
    "https://docs.google.com/spreadsheets/d/1S_pl68J22LP7lXZOJ1JxBLjFcTJJm9vuZZiEDUtx7ko/edit#gid=1310406569)**. "
    "(STOCK tab) Updates every 60 seconds (cached)."
)

st.divider()
st.caption("For informational use only. Not financial advice.")
