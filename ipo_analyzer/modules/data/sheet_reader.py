"""
sheet_reader.py — Read IPO list from Google Sheets CSV export
User can provide Company Name, Symbol, and optionally other IPO details.
Missing fields will be auto-fetched from web sources.

Sheet layout:
  Row 0: empty/header
  Row 1: [_, "IPO Tracker"]
  Row 2: [_, "Company", "Symbol", "Price Band", "Lot Size", "GMP", "Status", ...]
  Row 3+: data

  Col 1: Company Name  (e.g., "ABC Limited") - REQUIRED
  Col 2: Symbol        (e.g., "ABC") - REQUIRED
  Col 3: Price Band    (e.g., "200-210") - OPTIONAL
  Col 4: Lot Size      (e.g., "71") - OPTIONAL
  Col 5: GMP           (e.g., "25") - OPTIONAL
  Col 6: Status        (e.g., "Open") - OPTIONAL
  Col 7: Subscription  (e.g., "3.9") - OPTIONAL
  Col 8: P/E Ratio     (e.g., "28.5") - OPTIONAL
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


@st.cache_data(ttl=60)  # Cache for 1 minute only
def load_ipos() -> list[dict] | None:
    """
    Load IPO list from Google Sheet.
    Returns list of dicts with 'company', 'symbol' and optional manual data.
    
    Expected sheet structure:
      Row 0: empty
      Row 1: ,Dash board,
      Row 2: ,Company,Symbol,Price Band,Lot Size,GMP,Status,Subscription,P/E
      Row 3+: ,<company>,<symbol>,<optional data>...
    """
    try:
        df = pd.read_csv(GOOGLE_SHEET_CSV, header=None, dtype=str)
        ipos = []
        seen = set()
        
        # Start from row 3 (0-indexed, so row index 3 = 4th row)
        for i in range(3, len(df)):
            row = df.iloc[i]
            
            # Required columns: Column 1 = Company Name, Column 2 = Symbol
            company = str(row.iloc[1]).strip() if len(row) > 1 and pd.notna(row.iloc[1]) else ""
            symbol = str(row.iloc[2]).strip().upper() if len(row) > 2 and pd.notna(row.iloc[2]) else ""
            
            # Skip invalid entries
            if not company or not symbol or _is_skip(company) or _is_skip(symbol):
                continue
            
            # Skip duplicates
            if symbol in seen:
                continue
            seen.add(symbol)
            
            # Build IPO dict with manual data if provided
            ipo_data = {
                "company": company,
                "symbol": symbol,
            }
            
            # Optional columns (will be used if web scraping fails)
            # Col 3: Price Band
            if len(row) > 3 and pd.notna(row.iloc[3]) and not _is_skip(row.iloc[3]):
                ipo_data["manual_price_band"] = str(row.iloc[3]).strip()
            
            # Col 4: Lot Size
            if len(row) > 4 and pd.notna(row.iloc[4]) and not _is_skip(row.iloc[4]):
                try:
                    ipo_data["manual_lot_size"] = int(str(row.iloc[4]).strip())
                except:
                    pass
            
            # Col 5: GMP
            if len(row) > 5 and pd.notna(row.iloc[5]) and not _is_skip(row.iloc[5]):
                try:
                    ipo_data["manual_gmp"] = int(str(row.iloc[5]).strip())
                except:
                    pass
            
            # Col 6: Status
            if len(row) > 6 and pd.notna(row.iloc[6]) and not _is_skip(row.iloc[6]):
                ipo_data["manual_status"] = str(row.iloc[6]).strip()
            
            # Col 7: Subscription
            if len(row) > 7 and pd.notna(row.iloc[7]) and not _is_skip(row.iloc[7]):
                try:
                    ipo_data["manual_subscription"] = float(str(row.iloc[7]).strip())
                except:
                    pass
            
            # Col 8: P/E Ratio
            if len(row) > 8 and pd.notna(row.iloc[8]) and not _is_skip(row.iloc[8]):
                try:
                    ipo_data["manual_pe"] = float(str(row.iloc[8]).strip())
                except:
                    pass
            
            ipos.append(ipo_data)
        
        return ipos if ipos else None
    
    except Exception as e:
        # More detailed error logging
        import traceback
        st.error(f"❌ Error loading IPO sheet: {e}")
        st.code(traceback.format_exc())
        return None
