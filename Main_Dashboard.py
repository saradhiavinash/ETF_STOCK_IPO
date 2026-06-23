"""
Unified Trading Dashboard
Combines ETF Screener, Stock Predictor, and IPO Analyzer in one app with tabs
"""

import streamlit as st
from streamlit_autorefresh import st_autorefresh
from datetime import datetime

st.set_page_config(
    page_title="Trading Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Auto-refresh every 5 minutes
st_autorefresh(interval=5 * 60 * 1000, key="auto_refresh")

# Hide sidebar toggle
st.markdown('<style>[data-testid="collapsedControl"]{display:none}</style>', unsafe_allow_html=True)

# Main title
st.title("📊 Trading Dashboard")
st.caption(f"{datetime.now().strftime('%d %b %Y, %I:%M %p')} IST  |  Auto-refreshes every 5 min")

st.info(
    "📊 Data loaded from **[Google Sheet](https://docs.google.com/spreadsheets/d/1S_pl68J22LP7lXZOJ1JxBLjFcTJJm9vuZZiEDUtx7ko/edit)**: "
    "[ETF tab](https://docs.google.com/spreadsheets/d/1S_pl68J22LP7lXZOJ1JxBLjFcTJJm9vuZZiEDUtx7ko/edit#gid=0) | "
    "[STOCK tab](https://docs.google.com/spreadsheets/d/1S_pl68J22LP7lXZOJ1JxBLjFcTJJm9vuZZiEDUtx7ko/edit#gid=1310406569) | "
    "[IPO tab](https://docs.google.com/spreadsheets/d/1S_pl68J22LP7lXZOJ1JxBLjFcTJJm9vuZZiEDUtx7ko/edit#gid=1641153372)"
)

st.divider()

# Create tabs
tab1, tab2, tab3 = st.tabs(["📈 ETF Screener", "📈 Stock Predictor", "🚀 IPO Analyzer"])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1: ETF SCREENER
# ═══════════════════════════════════════════════════════════════════════════════
with tab1:
    import sys
    import os
    import pandas as pd
    import yfinance as yf
    import ta
    import json
    import math
    import requests
    
    # Add ETF screener to path
    etf_path = os.path.join(os.path.dirname(__file__), "etf_screener")
    if etf_path not in sys.path:
        sys.path.insert(0, etf_path)
    
    # Read and execute dashboard code (excluding main title)
    with open("etf_screener/ETF_Dashboard.py", encoding="utf-8") as f:
        code = f.read()
        # Remove the main title and page config
        code = code.replace('st.set_page_config(page_title="ETF Signals", page_icon="📈",\n                   layout="wide", initial_sidebar_state="collapsed")', '')
        code = code.replace('st.title("📈 ETF Signal Dashboard")', 'st.subheader("📊 ETF Signals & Portfolio")')
        code = code.replace('st.caption(f"{datetime.now().strftime(\'%d %b %Y, %I:%M %p\')} IST  |  Auto-refreshes every 5 min  |  🟢 NSE Live = real-time  🟡 YF ~15m = 15min delayed  ⚪ EOD = prev close")', '')
        code = code.replace('st_autorefresh(interval=300_000, key="autorefresh")', '')
        exec(code)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2: STOCK PREDICTOR
# ═══════════════════════════════════════════════════════════════════════════════
with tab2:
    import sys
    import os
    stock_path = os.path.join(os.path.dirname(__file__), "stock_predictor")
    if stock_path not in sys.path:
        sys.path.insert(0, stock_path)
    
    from stock_predictor.modules.data.sheet_reader import load_sheet_stocks, load_portfolio as load_stock_portfolio
    from stock_predictor.modules.data.price_fetcher import get_current_price, get_price_history
    import pandas as pd
    import ta
    
    st.subheader("📈 Stock Signals & Portfolio")
    
    # Constants
    BASE_TARGET_STOCK = 3.0
    STOP_LOSS_STOCK = 2.0
    
    # Load data
    sheet_stocks = load_sheet_stocks() or []
    portfolio_stocks = load_stock_portfolio()
    portfolio_map_stocks = {p["nse_symbol"]: p for p in portfolio_stocks}
    
    # Portfolio Summary
    if portfolio_stocks:
        total_invested_stocks = 0.0
        total_current_stocks = 0.0
        for p in portfolio_stocks:
            try:
                df_p = get_price_history(p["yf_symbol"], period="1y")
                if df_p.empty:
                    continue
                price_p = get_current_price(p["yf_symbol"])
                current_price = price_p.get("price") if price_p else round(float(df_p["Close"].iloc[-1]), 2)
                invested = round(p["avg_cost"] * p["units"], 2)
                current = round(current_price * p["units"], 2)
                total_invested_stocks += invested
                total_current_stocks += current
            except Exception:
                continue
        
        st.markdown(f'''
        <div style="background:#e7f3ff;padding:14px 20px;border-radius:10px;border-left:6px solid #0d6efd;display:flex;gap:40px;flex-wrap:wrap;margin-bottom:10px">
            <div><div style="font-size:0.8rem;color:#555">Total Invested</div>
                 <div style="font-size:1.3rem;font-weight:700">&#8377;{total_invested_stocks:,.0f}</div></div>
            <div><div style="font-size:0.8rem;color:#555">Current Value</div>
                 <div style="font-size:1.3rem;font-weight:700">&#8377;{total_current_stocks:,.0f}</div></div>
        </div>
        ''', unsafe_allow_html=True)
    
    st.divider()
    
    # Technical signal computation
    def compute_signals_stock(df, avg_cost=None):
        close = df["Close"]
        rsi_val = round(float(ta.momentum.RSIIndicator(close, window=14).rsi().iloc[-1]), 1)
        macd_o = ta.trend.MACD(close)
        macd_v = float(macd_o.macd().iloc[-1])
        macd_s = float(macd_o.macd_signal().iloc[-1])
        ema9 = float(close.ewm(span=9).mean().iloc[-1])
        ema21 = float(close.ewm(span=21).mean().iloc[-1])
        ema200 = float(close.ewm(span=200).mean().iloc[-1])
        price = round(float(close.iloc[-1]), 2)
        prev = round(float(close.iloc[-2]), 2)
        day_chg = round(((price - prev) / prev) * 100, 2)
        low_52w = round(float(close.tail(252).min()), 2)
        
        score = 0
        if rsi_val < 40: score += 1
        elif rsi_val > 65: score -= 1
        if macd_v > macd_s: score += 1
        else: score -= 1
        if ema9 > ema21: score += 1
        else: score -= 1
        
        if score >= 2:
            action = "BUY"; target_pct = 5.0 if score == 3 else BASE_TARGET_STOCK
        elif score <= -2:
            action = "SELL"; target_pct = 0.0
        else:
            action = "HOLD"; target_pct = 0.0
        
        score_base = {-3: 10, -2: 20, -1: 35, 0: 45, 1: 55, 2: 68, 3: 83}[score]
        rsi_bonus = round((50 - rsi_val) * 0.3)
        macd_bonus = 5 if macd_v > macd_s else -5
        deep_oversold = 15 if rsi_val < 35 else 0
        below_avg = 10 if (avg_cost and price < avg_cost) else 0
        near_52w_low = 10 if low_52w > 0 and (price - low_52w) / low_52w < 0.08 else 0
        above_ema200 = -10 if price > ema200 * 1.15 else 0
        buy_prob = min(95, max(5, score_base + rsi_bonus + macd_bonus + deep_oversold + below_avg + near_52w_low + above_ema200))
        
        return dict(price=price, day_chg=day_chg, rsi=rsi_val, score=score, action=action, target_pct=target_pct, buy_prob=buy_prob)
    
    # Signals table
    st.subheader("📊 Stock Signals")
    
    if not sheet_stocks:
        st.warning("No stocks loaded. Add symbols to [Google Sheet (STOCK tab)](https://docs.google.com/spreadsheets/d/1S_pl68J22LP7lXZOJ1JxBLjFcTJJm9vuZZiEDUtx7ko/edit#gid=1310406569)")
    else:
        rows_stocks = []
        for stock in sheet_stocks:
            try:
                df = get_price_history(stock["yf_symbol"], period="1y")
                if df.empty or len(df) < 50:
                    continue
                price_info = get_current_price(stock["yf_symbol"])
                if not price_info:
                    continue
                nse = stock["nse_symbol"]
                avg_cost = portfolio_map_stocks[nse]["avg_cost"] if nse in portfolio_map_stocks else None
                sig = compute_signals_stock(df, avg_cost=avg_cost)
                price = price_info.get("price", sig["price"])
                day_chg = price_info.get("day_change_pct", sig["day_chg"])
                sl_price = round(price * (1 - STOP_LOSS_STOCK / 100), 2)
                tgt_price = round(price * (1 + sig["target_pct"] / 100), 2) if sig["target_pct"] > 0 else None
                day_str = f"{'+' if day_chg>=0 else ''}{day_chg}%"
                tech_icon = {"BUY": "🟢 BUY", "SELL": "🔴 SELL", "HOLD": "🟡 HOLD"}.get(sig["action"])
                
                rows_stocks.append({
                    "Stock": stock["label"],
                    "Symbol": nse,
                    "Risk": stock.get("risk", "Medium"),
                    "Signal": tech_icon,
                    "Score": f"{sig['score']}/3",
                    "Price (₹)": price,
                    "Today %": day_str,
                    "RSI": sig["rsi"],
                    "Buy Prob %": sig["buy_prob"],
                    "Stop Loss": sl_price,
                    "Target": f"{tgt_price:.2f}" if tgt_price else "—",
                    "52w Low": f"{price_info.get('week52_low', 0):.2f}" if price_info.get("week52_low") else "—",
                    "52w High": f"{price_info.get('week52_high', 0):.2f}" if price_info.get("week52_high") else "—",
                })
            except Exception as e:
                continue
        
        if rows_stocks:
            df_signals_stocks = pd.DataFrame(rows_stocks)
            
            def color_signal_stock(val):
                v = str(val)
                if "BUY" in v: return "color:#28a745;font-weight:700"
                if "SELL" in v: return "color:#dc3545;font-weight:700"
                if "HOLD" in v: return "color:#fd7e14;font-weight:700"
                return ""
            
            def color_risk_stock(val):
                m = {"Low": "#28a745", "Medium": "#fd7e14", "High": "#dc3545"}
                return f"color:{m.get(val,'#fd7e14')};font-weight:600"
            
            def color_prob_stock(val):
                try:
                    v = int(val)
                    if v >= 70: return "color:#28a745;font-weight:700"
                    elif v >= 50: return "color:#fd7e14;font-weight:700"
                    else: return "color:#dc3545;font-weight:700"
                except: return ""
            
            styled_stocks = (
                df_signals_stocks.style
                .map(color_signal_stock, subset=["Signal"])
                .map(color_risk_stock, subset=["Risk"])
                .map(color_prob_stock, subset=["Buy Prob %"])
                .set_properties(**{"font-size": "0.88rem"})
            )
            
            st.caption("💡 **Signal** = BUY/HOLD/SELL based on RSI, MACD, EMA. **Score** = -3 to +3 technical strength.")
            st.dataframe(styled_stocks, hide_index=True, height=500)
        else:
            st.error("❌ No signals generated. Check stock symbols.")


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3: IPO ANALYZER
# ═══════════════════════════════════════════════════════════════════════════════
with tab3:
    import sys
    import os
    ipo_path = os.path.join(os.path.dirname(__file__), "ipo_analyzer")
    if ipo_path not in sys.path:
        sys.path.insert(0, ipo_path)
    
    from ipo_analyzer.modules.data.sheet_reader import load_ipos
    from ipo_analyzer.modules.data.ipo_fetcher import fetch_ipo_details, get_mock_ipo_data
    from ipo_analyzer.modules.analysis.ipo_analyzer import analyze_ipo
    import pandas as pd
    
    st.subheader("🚀 IPO Analysis")
    
    sheet_ipos = load_ipos()
    
    if not sheet_ipos:
        st.warning(
            "No IPOs loaded. Add to [Google Sheet (IPO tab)](https://docs.google.com/spreadsheets/d/1S_pl68J22LP7lXZOJ1JxBLjFcTJJm9vuZZiEDUtx7ko/edit#gid=1641153372):  \n"
            "**Column B**: Company Name | **Column C**: Symbol"
        )
    else:
        rows_ipo = []
        
        for ipo in sheet_ipos:
            try:
                # Fetch real IPO data from web sources
                data = fetch_ipo_details(ipo["symbol"], ipo["company"])
                
                # Override with manual data from sheet if provided (manual data takes priority)
                if "manual_price_band" in ipo:
                    data["price_band"] = ipo["manual_price_band"]
                if "manual_lot_size" in ipo:
                    data["lot_size"] = ipo["manual_lot_size"]
                if "manual_gmp" in ipo:
                    data["gmp"] = ipo["manual_gmp"]
                if "manual_status" in ipo:
                    data["status"] = ipo["manual_status"]
                if "manual_subscription" in ipo:
                    data["subscription_total"] = ipo["manual_subscription"]
                if "manual_pe" in ipo:
                    data["pe_ratio"] = ipo["manual_pe"]
                
                # Recalculate derived values if manual data was provided
                if data.get("price_band") and data.get("lot_size"):
                    import re
                    prices = re.findall(r'\d+', str(data["price_band"]))
                    if prices:
                        upper_price = int(prices[-1])
                        data["min_investment"] = upper_price * data["lot_size"]
                        
                        if data.get("gmp"):
                            data["expected_listing"] = upper_price + data["gmp"]
                            data["gmp_pct"] = round((data["gmp"] / upper_price) * 100, 1)
                analysis = analyze_ipo(data)
                
                rows_ipo.append({
                    "Company": data["company"],
                    "Symbol": data["symbol"],
                    "Status": data.get("status", "—"),
                    "Price Band": data.get("price_band", "—"),
                    "Lot Size": str(data.get("lot_size", "—")),
                    "Min Invest": f"₹{data.get('min_investment', 0):,}" if data.get("min_investment") else "—",
                    "GMP (₹)": str(data.get("gmp", "—")),
                    "GMP %": f"{data.get('gmp_pct', 0)}%" if data.get("gmp_pct") is not None else "—",
                    "Subscription": f"{data.get('subscription_total', 0)}x" if data.get("subscription_total") else "—",
                    "P/E": str(data.get("pe_ratio", "—")),
                    "Score": f"{analysis['score']}/100",
                    "Recommendation": analysis["action"],
                    "_analysis": analysis,
                    "_data": data,
                })
            except Exception as e:
                continue
        
        if rows_ipo:
            df_ipos = pd.DataFrame(rows_ipo)
            
            def color_recommendation(val):
                v = str(val)
                if v == "BUY": return "background:#d4edda;color:#155724;font-weight:800;font-size:1.05em"
                elif v == "HOLD": return "background:#fff3cd;color:#856404;font-weight:800;font-size:1.05em"
                elif v == "AVOID": return "background:#f8d7da;color:#721c24;font-weight:800;font-size:1.05em"
                return ""
            
            def color_status(val):
                v = str(val)
                if v == "Open": return "color:#28a745;font-weight:600"
                elif v == "Upcoming": return "color:#0d6efd;font-weight:600"
                elif v == "Closed": return "color:#6c757d;font-weight:600"
                return ""
            
            def color_gmp(val):
                v = str(val)
                if "%" not in v:
                    return ""
                try:
                    pct = float(v.replace("%", ""))
                    if pct >= 15: return "color:#28a745;font-weight:700"
                    elif pct >= 5: return "color:#28a745"
                    elif pct < 0: return "color:#dc3545;font-weight:700"
                except: pass
                return ""
            
            df_display_ipo = df_ipos.drop(columns=["_analysis", "_data"], errors="ignore")
            
            st.info("ℹ️ **Data Sources**: Auto-fetching from NSE India, Zerodha, MoneyControl, InvestorGain. You can also add details manually in [Google Sheet columns C-I](https://docs.google.com/spreadsheets/d/1S_pl68J22LP7lXZOJ1JxBLjFcTJJm9vuZZiEDUtx7ko/edit#gid=1641153372) for missing fields.")
            
            styled_ipo = (
                df_display_ipo.style
                .map(color_recommendation, subset=["Recommendation"])
                .map(color_status, subset=["Status"])
                .map(color_gmp, subset=["GMP %"])
                .set_properties(**{"font-size": "0.88rem"})
            )
            
            st.caption("💡 **Score** = Overall rating (0-100). **GMP** = Grey Market Premium.")
            st.dataframe(styled_ipo, hide_index=True, height=400)
            
            st.divider()
            
            # Detailed Analysis
            st.subheader("📋 Detailed Analysis")
            
            for idx, row in df_ipos.iterrows():
                analysis = row["_analysis"]
                data = row["_data"]
                
                with st.expander(f"🔍 {data['company']} ({data['symbol']}) — {analysis['action']} — Score: {analysis['score']}/100", expanded=False):
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.markdown(f"### {analysis['action']} Recommendation")
                        st.markdown(f"**{analysis['recommendation']}**")
                        st.markdown("---")
                        st.markdown("#### Detailed Score Breakdown")
                        st.markdown(analysis["details"])
                    
                    with col2:
                        st.markdown("#### IPO Details")
                        if data.get("price_band"):
                            st.metric("Price Band", f"₹{data['price_band']}")
                        if data.get("lot_size"):
                            st.metric("Lot Size", data['lot_size'])
                        if data.get("min_investment"):
                            st.metric("Min Investment", f"₹{data['min_investment']:,}")
                        st.markdown("---")
                        if data.get("open_date"):
                            st.markdown(f"**Open Date:** {data['open_date']}")
                        if data.get("close_date"):
                            st.markdown(f"**Close Date:** {data['close_date']}")
                        if data.get("listing_date"):
                            st.markdown(f"**Listing Date:** {data['listing_date']}")
                        if data.get("industry"):
                            st.markdown(f"**Industry:** {data['industry']}")
                        st.markdown("---")
                        if data.get("subscription_retail"):
                            st.markdown(f"**Retail Sub:** {data['subscription_retail']}x")
                        if data.get("subscription_qib"):
                            st.markdown(f"**QIB Sub:** {data['subscription_qib']}x")
                        if data.get("subscription_nii"):
                            st.markdown(f"**NII Sub:** {data['subscription_nii']}x")
        
        st.caption("**Note:** Currently using mock data for testing. Real web scraping will be enabled soon.")
