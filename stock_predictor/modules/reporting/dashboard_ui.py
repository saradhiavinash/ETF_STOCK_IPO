"""
dashboard_ui.py — Streamlit UI components for stock_predictor
"""

import streamlit as st
import pandas as pd


def render_signal_card(signal: dict):
    """Render a single stock signal card."""
    color = signal.get("color", "#888")
    action = signal.get("action", "N/A")
    label = signal.get("label", signal.get("symbol"))
    price = signal.get("current_price", 0)
    upside = signal.get("upside_pct")
    target = signal.get("price_target_12m")
    score = signal.get("composite_score", 0)

    st.markdown(
        f"""
        <div style="border-left: 5px solid {color}; padding: 10px 15px; 
                    background: #1A1D23; border-radius: 5px; margin-bottom: 10px;">
            <b style="font-size:16px">{label}</b>
            &nbsp;&nbsp;
            <span style="color:{color}; font-weight:bold">{action}</span>
            &nbsp;&nbsp;
            <span style="color:#aaa">Score: {score}/10</span>
            <br/>
            <span>₹{price:,.2f}</span>
            {"&nbsp; → &nbsp;<b>Target: ₹" + str(target) + f" ({upside:+.1f}%)</b>" if target and upside else ""}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_signals_table(signals: list[dict]):
    """Render all signals as a sortable dataframe."""
    if not signals:
        st.warning("No signals generated yet.")
        return

    rows = []
    for s in signals:
        rows.append({
            "Stock": s.get("label"),
            "Symbol": s.get("symbol"),
            "Signal": s.get("action"),
            "Score": s.get("composite_score"),
            "Price": s.get("current_price"),
            "Day%": s.get("day_change_pct"),
            "12M Target": s.get("price_target_12m"),
            "Upside%": s.get("upside_pct"),
            "P/E": s.get("pe_ratio"),
            "ROE": s.get("roe"),
            "RSI": s.get("rsi"),
            "MACD": s.get("macd"),
            "EMA Trend": s.get("ema_trend"),
            "Sentiment": s.get("sentiment"),
        })

    df = pd.DataFrame(rows).sort_values("Score", ascending=False)
    st.dataframe(df, use_container_width=True, hide_index=True)
