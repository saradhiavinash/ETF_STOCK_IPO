"""
sheet_reader.py — Read IPO list from Google Sheets CSV export
User provides only Company Name and Symbol. Everything else is auto-fetched.

Sheet layout:
  Row 0: empty/header
  Row 1: [_, "IPO Tracker"]
  Row 2: [_, "Company", "Symbol"]
  Row 3+: data

  Col 1: Company Name  (e.g., "ABC Limited")
  Col 2: Symbol        (e.g., "ABC")
"""

import pandas as pd
import streamlit as st

# Google Sheet URL with IPO tab (gid=1641153372)
GOOGLE_SHEET_CSV = (
    "https://docs.google.com/spreadsheets/d/"
    "1S_pl68J22LP7lXZOJ1JxBLjFcTJJm9vuZZiEDUtx7ko/export?format=csv&gid=1641153372"
)


def _is_skip(val: str) -> bool:
    """Check if value should be skipped."""
    return str(val).strip().upper() in ("", "NAN", "NONE", "IPO", "COMPANY", "SYMBOL", "N/A", "NA", "-", "#N/A")


@st.cache_data(ttl=300)  # Cache for 5 minutes
def load_ipos() -> list[dict] | None:
    """
    Load IPO list from Google Sheet.
    Returns list of dicts with 'company' and 'symbol' keys.
    
    Expected sheet structure:
      Row 0: empty
      Row 1: ,Dash board,
      Row 2: ,Company Name,Symbol
      Row 3+: ,<company>,<symbol>
    """
    try:
        df = pd.read_csv(GOOGLE_SHEET_CSV, header=None, dtype=str)
        ipos = []
        seen = set()
        
        # Start from row 3 (0-indexed, so row index 3 = 4th row)
        for i in range(3, len(df)):
            row = df.iloc[i]
            
            # Column 1 = Company Name, Column 2 = Symbol
            company = str(row.iloc[1]).strip() if len(row) > 1 and pd.notna(row.iloc[1]) else ""
            symbol = str(row.iloc[2]).strip().upper() if len(row) > 2 and pd.notna(row.iloc[2]) else ""
            
            # Skip invalid entries
            if not company or not symbol or _is_skip(company) or _is_skip(symbol):
                continue
            
            # Skip duplicates
            if symbol in seen:
                continue
            seen.add(symbol)
            
            ipos.append({
                "company": company,
                "symbol": symbol,
            })
        
        return ipos if ipos else None
    
    except Exception as e:
        # More detailed error logging
        import traceback
        st.error(f"❌ Error loading IPO sheet: {e}")
        st.code(traceback.format_exc())
        return None
