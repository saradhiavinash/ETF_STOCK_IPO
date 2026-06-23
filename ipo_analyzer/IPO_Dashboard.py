"""
IPO Analyzer Dashboard
Analyzes IPOs based on just Company Name and Symbol from Google Sheet.
All other data is auto-fetched from web sources.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
from streamlit_autorefresh import st_autorefresh
from datetime import datetime
import pandas as pd

from modules.data.sheet_reader import load_ipos
from modules.data.ipo_fetcher import fetch_ipo_details, get_mock_ipo_data
from modules.analysis.ipo_analyzer import analyze_ipo

st.set_page_config(
    page_title="IPO Analyzer",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Auto-refresh every 10 minutes
st_autorefresh(interval=10 * 60 * 1000, key="auto_refresh")

# Hide sidebar toggle
st.markdown('<style>[data-testid="collapsedControl"]{display:none}</style>', unsafe_allow_html=True)

st.title("🚀 IPO Analyzer Dashboard")
st.caption(f"{datetime.now().strftime('%d %b %Y, %I:%M %p')} IST  |  Auto-refreshes every 10 min")

# ── Load IPOs from Google Sheet ───────────────────────────────────────────────
sheet_ipos = load_ipos()

if not sheet_ipos:
    st.warning(
        "No IPOs loaded yet. Add IPO details to your Google Sheet:  \n"
        "**Column B**: Company Name  \n"
        "**Column C**: Symbol  \n\n"
        "[📝 Open Google Sheet](https://docs.google.com/spreadsheets/d/1S_pl68J22LP7lXZOJ1JxBLjFcTJJm9vuZZiEDUtx7ko/edit#gid=1641153372)"
    )
    st.stop()

st.divider()

# ── Analyze each IPO ──────────────────────────────────────────────────────────
st.subheader(f"📊 IPO Analysis ({len(sheet_ipos)} IPOs)")

rows = []

for ipo in sheet_ipos:
    try:
        # Fetch real IPO details from web sources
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
        
        # Analyze IPO
        analysis = analyze_ipo(data)
        
        # Build row for table
        rows.append({
            "Company": data["company"],
            "Symbol": data["symbol"],
            "Status": data.get("status", "—"),
            "Price Band": data.get("price_band", "—"),
            "Lot Size": data.get("lot_size", "—"),
            "Min Invest": f"₹{data.get('min_investment', 0):,}" if data.get("min_investment") else "—",
            "GMP (₹)": data.get("gmp", "—"),
            "GMP %": f"{data.get('gmp_pct', 0)}%" if data.get("gmp_pct") is not None else "—",
            "Subscription": f"{data.get('subscription_total', 0)}x" if data.get("subscription_total") else "—",
            "P/E": data.get("pe_ratio", "—"),
            "Score": f"{analysis['score']}/100",
            "Recommendation": analysis["action"],
            "_analysis": analysis,  # Store full analysis for details
            "_data": data,
        })
    except Exception as e:
        st.error(f"Error analyzing {ipo['company']}: {e}")
        continue

if not rows:
    st.error("❌ No IPO analysis available. Check data sources.")
    st.stop()

# Display summary table
df_ipos = pd.DataFrame(rows)

def color_recommendation(val):
    v = str(val)
    if v == "BUY":
        return "background:#d4edda;color:#155724;font-weight:800;font-size:1.05em"
    elif v == "HOLD":
        return "background:#fff3cd;color:#856404;font-weight:800;font-size:1.05em"
    elif v == "AVOID":
        return "background:#f8d7da;color:#721c24;font-weight:800;font-size:1.05em"
    return ""

def color_status(val):
    v = str(val)
    if v == "Open":
        return "color:#28a745;font-weight:600"
    elif v == "Upcoming":
        return "color:#0d6efd;font-weight:600"
    elif v == "Closed":
        return "color:#6c757d;font-weight:600"
    return ""

def color_gmp(val):
    v = str(val)
    if "%" not in v:
        return ""
    try:
        pct = float(v.replace("%", ""))
        if pct >= 15:
            return "color:#28a745;font-weight:700"
        elif pct >= 5:
            return "color:#28a745"
        elif pct < 0:
            return "color:#dc3545;font-weight:700"
    except:
        pass
    return ""

# Prepare display dataframe (drop internal columns)
df_display = df_ipos.drop(columns=["_analysis", "_data"], errors="ignore")

st.info("ℹ️ **Data Sources**: Auto-fetching from NSE India, Zerodha, MoneyControl, InvestorGain. You can also add details manually in [Google Sheet columns C-I](https://docs.google.com/spreadsheets/d/1S_pl68J22LP7lXZOJ1JxBLjFcTJJm9vuZZiEDUtx7ko/edit#gid=1641153372) for missing fields.")

styled = (
    df_display.style
    .map(color_recommendation, subset=["Recommendation"])
    .map(color_status, subset=["Status"])
    .map(color_gmp, subset=["GMP %"])
    .set_properties(**{"font-size": "0.88rem"})
)

st.caption(
    "💡 **Score** = Overall rating (0-100). **GMP** = Grey Market Premium (market sentiment). "
    "**Subscription** = Oversubscription level."
)

st.dataframe(styled, hide_index=True, height=400)

st.divider()

# ── Detailed Analysis for Each IPO ───────────────────────────────────────────
st.subheader("📋 Detailed Analysis")

for idx, row in df_ipos.iterrows():
    analysis = row["_analysis"]
    data = row["_data"]
    
    # Color based on recommendation
    action_colors = {
        "BUY": "#d4edda",
        "HOLD": "#fff3cd",
        "AVOID": "#f8d7da"
    }
    bg_color = action_colors.get(analysis["action"], "#f8f9fa")
    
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

st.divider()

# ── Footer ────────────────────────────────────────────────────────────────────
st.info(
    "🚀 IPOs are loaded automatically from your **[Google Sheet]("
    "https://docs.google.com/spreadsheets/d/1S_pl68J22LP7lXZOJ1JxBLjFcTJJm9vuZZiEDUtx7ko/edit#gid=1641153372)**. "
    "(IPO tab) Just add Company Name and Symbol — all other data is auto-fetched!"
)

st.caption(
    "**Data Sources:** MoneyControl, InvestorGain, Chittorgarh  \n"
    "**Note:** Currently using mock data for testing. Real web scraping will be enabled soon."
)
