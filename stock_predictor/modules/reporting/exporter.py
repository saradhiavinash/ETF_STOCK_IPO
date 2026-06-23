"""
exporter.py — Export signals to Excel and CSV
"""

import pandas as pd
import io
from datetime import datetime


def signals_to_dataframe(signals: list[dict]) -> pd.DataFrame:
    cols = [
        "label", "symbol", "action", "composite_score",
        "current_price", "day_change_pct", "price_target_12m", "upside_pct",
        "fundamental_score", "technical_score", "sentiment", "macro_score",
        "pe_ratio", "roe", "eps_growth", "rsi", "macd", "ema_trend",
        "golden_cross", "week52_high", "week52_low",
    ]
    rows = [{col: s.get(col) for col in cols} for s in signals]
    return pd.DataFrame(rows)


def export_to_excel(signals: list[dict]) -> bytes:
    """Returns Excel file as bytes (for Streamlit download button)."""
    df = signals_to_dataframe(signals)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Stock Signals", index=False)
    return buf.getvalue()


def export_to_csv(signals: list[dict]) -> str:
    """Returns CSV string."""
    return signals_to_dataframe(signals).to_csv(index=False)
