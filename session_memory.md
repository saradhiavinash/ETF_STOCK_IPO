# Session Memory — Updated 4 June 2026 (End of Session)

## Project
- **ETF App:** ETF Signal Dashboard — Streamlit
- **Stock App:** Long-Term Stock Prediction Dashboard — Streamlit
- **Repo:** https://github.com/saradhiavinash/etf-trade-dashboard.git (branch: main)
- **Live:** Streamlit Cloud (auto-deploys on push)
- **Local:** `C:\Users\z003y41h\Desktop\Stock Trading`
- **venv:** `.venv\Scripts\python.exe`
- **ETF HEAD:** `43275eb`

## Project Structure (Restructured June 4 2026)
```
Stock Trading/
├── etf_screener/        ← existing ETF project (moved here)
│   ├── dashboard.py     ← streamlit run etf_screener/dashboard.py
│   ├── portfolio.json
│   ├── modules/         (data_fetcher, technical_indicators, sentiment_analyzer, signal_engine)
│   └── .streamlit/
├── stock_predictor/     ← NEW long-term stock prediction (built June 4 2026)
│   ├── app.py           ← streamlit run stock_predictor/app.py  (port 8502)
│   ├── watchlist.json
│   ├── modules/data/, analysis/, prediction/, risk/, reporting/
│   └── .streamlit/
├── .venv/               ← shared
└── .env                 ← shared
```

## Portfolio (from Google Sheet — auto-loaded every 60s)
| ETF | Units | Avg Cost | Notes |
|-----|-------|----------|-------|
| HDFCSML250 | 131 | ₹150.96 | Sold 32 units @₹172.27 (profit booked) |
| PSUBNKBEES | 364 | ₹97.51 | |
| GOLDBEES | 193 | ₹126.64 | |
| JUNIORBEES | 45 | ₹776.74 | -0.41%, Buy Prob 79% — hold/accumulate |

## Google Sheet
- **Edit URL:** https://docs.google.com/spreadsheets/d/1irjEYSjtaH60N_AcmPACxPvAbEmQwQzhgAYsPzSb6Iw/edit
- **CSV export:** https://docs.google.com/spreadsheets/d/1irjEYSjtaH60N_AcmPACxPvAbEmQwQzhgAYsPzSb6Iw/export?format=csv (no gid needed)
- **Sheet layout (rows 4+ = data, row 3 = headers):**
  - Col B = NSE Symbol (e.g. GOLDBEES) — UPPERCASE
  - Col C = Units held
  - Col D = Avg cost
  - Col E = Invested (auto-calculated in sheet)
  - Col G = Profit booked symbol
  - Col H = Units sold
  - Col I = Sell price
  - Col J = Sale proceeds (pre-calc)

## How to add a new ETF
- Just add the NSE symbol in **column B** of the sheet
- Leave units/avg blank or 0 for watchlist (signals only, no P&L)
- Fill units + avg cost to track as a holding with full P&L
- Dashboard auto-detects risk category from internal ETF_METADATA lookup
- Unknown symbols default to **"Aggressive"** risk

## Features Implemented (current — HEAD 43275eb)
- ✅ Auto-load portfolio + profit booked from Google Sheet (60s cache)
- ✅ Fallback to portfolio.json (utf-8-sig encoding fix for PowerShell BOM)
- ✅ ETF_METADATA dict + etf_meta() function for risk/label/yf_symbol lookup
- ✅ load_sheet_etfs() — drives signals table from sheet (not hardcoded list)
- ✅ Any ETF added to sheet auto-appears in signals table with full analysis
- ✅ Summary bar: Total Invested, Current Value, Unrealised P&L, Profit Booked (₹ + %), Total Gain (₹ + %)
- ✅ Profit Booked % = realized_pnl / (total_invested + sold_units_cost) — portfolio-level wealth view
- ✅ Profit Booked detail expander with per-trade % column
- ✅ Per-ETF mini cards with live price, P&L%, units, avg cost
- ✅ Signals table: RSI, Buy Prob%, Signal, Sell Qty, Trail SL, Score, Today%, Source
- ✅ NSE live price (primary), YF 15min (fallback), EOD (last resort)
- ✅ NaN guard for empty sheet cells (math.isnan check)
- ✅ Google Sheets info banner at bottom of dashboard
- ✅ Edit My Portfolio section removed (sheet is source of truth)

## ETF_METADATA — Known ETFs (risk auto-assigned)
| Symbol | Label | Risk |
|--------|-------|------|
| HDFCSML250 | HDFC Smallcap 250 ETF | Very Aggressive |
| PSUBNKBEES | PSU Bank BeES | Aggressive |
| NIFTYBEES | Nifty BeES | Stable |
| GOLDBEES | Gold BeES | Stable |
| BANKBEES | Bank BeES | Aggressive |
| ITBEES | IT BeES | Aggressive |
| JUNIORBEES | Junior BeES | Very Aggressive |
| MOM100 | Momentum 100 | Very Aggressive |
| SILVERBEES | Silver BeES | Aggressive |
| CPSEETF | CPSE ETF | Aggressive |
| ICICIB22 | Bharat 22 ETF | Aggressive |
| SETFNIF50 | SBI Nifty 50 ETF | Stable |
| PHARMABEES | Pharma BeES | Aggressive |
| Unknown | symbol itself | Aggressive (default) |

## Features Lost in Revert (657685d) — NOT yet re-implemented
- ❌ Buy Prob% fix (cheapness bonus requires score >= 0 / neutral trend)
- ❌ Risk-based tranche thresholds (Stable 8/12/18, Aggressive 12/18/25, Very Aggressive 15/22/30)
- ❌ Tranche tracker (original_units, tranches_sold in portfolio)
- ❌ Next Trigger column (next P&L% threshold + price)

## Key Technical Rules
- NEVER mix string "—" with float columns in dataframes → Arrow serialization crash
- NEVER use avg_cost=0 in portfolio → ZeroDivisionError
- Always `math.isnan()` after `float()` on sheet cells — NaN passes `<= 0` silently
- Always validate with `ast.parse(open('dashboard.py', encoding='utf-8').read())` before committing
- PowerShell `Set-Content` writes UTF-8 BOM → use `encoding='utf-8-sig'` to read, or rewrite with Python
- `save_portfolio()` removed — sheet is sole source of truth
- Always `git add`, `git commit`, `git push` after every file change

## Realized P&L Calculation
- **Profit Booked (₹):** `(sell_price - avg_cost) × units_sold` = actual profit earned
- **Profit Booked (%):** `realized_pnl / (total_current_invested + sold_units_cost)` = wealth-level %
- **Total Gain %:** `(unrealised + realised) / total_capital_deployed`

---

## Stock Predictor (NEW — built June 4 2026)

### Google Sheet
- **Edit:** https://docs.google.com/spreadsheets/d/1MMg1m4fb379v2Qn1HEain1akLY-HSy_bEHx2rQicWRg/edit
- **CSV:** https://docs.google.com/spreadsheets/d/1MMg1m4fb379v2Qn1HEain1akLY-HSy_bEHx2rQicWRg/export?format=csv
- **Layout:** identical to ETF screener format
  - Row 2 = headers: "Stocks","Units","Avg price","Invested",_,"Stocks","Units","Avg price","Profit"
  - Row 3+ = data (currently SIEMENS in row 3, no units/price filled yet)
  - ColB=Symbol, ColC=Units, ColD=AvgPrice, ColG=PBSymbol, ColH=UnitsSold, ColI=SellPrice

### sheet_reader.py Key Functions
- `load_sheet_stocks()` — all stocks from sheet (mirrors ETF screener's `load_sheet_etfs`)
- `load_portfolio()` — units > 0 only
- `load_profit_booked()` — cols 6, 7, 8
- `stock_meta(sym)` — label, yf_symbol, risk, risk_color
- `_fetch_raw()` / `_detect_columns()` — debug helpers

### Module Structure
```
stock_predictor/modules/
  data/
    price_fetcher.py        # yfinance OHLCV (2y history)
    fundamental_fetcher.py  # P/E, ROE, EPS, revenue growth via yfinance
    news_fetcher.py         # Google News RSS
    macro_fetcher.py        # Nifty50 trend, USD/INR
    sheet_reader.py         # Google Sheets reader
  analysis/
    technical.py            # RSI, MACD, EMA50/200, BB — score -3 to +3
    fundamental.py          # Scoring 0-10 (P/E, ROE, EPS growth, debt)
    sentiment.py            # VADER on news headlines
    macro.py                # Macro score -1/0/+1
  prediction/
    score_engine.py         # Composite: Fund40% + Tech30% + Sent15% + Macro15%
    price_target.py         # 12M target via Forward EPS × sector P/E
    ml_model.py             # RandomForest (optional, not trained yet)
  risk/
    stop_loss.py            # ATR-based stop loss + 8% trailing stop
    position_sizer.py       # Kelly criterion / fixed % sizing
  reporting/
    dashboard_ui.py         # Streamlit signal cards + table
    exporter.py             # Excel + CSV export
```

### Signal Weights
| Layer | Weight | Range |
|---|---|---|
| Fundamental | 40% | 0–10 |
| Technical | 30% | 0–10 (mapped from -3/+3) |
| Sentiment | 15% | 0–10 (mapped from -1/+1) |
| Macro | 15% | 0–10 (mapped from -1/+1) |

Actions: STRONG BUY (≥7.5) / BUY (≥6.0) / HOLD (≥4.5) / CAUTION (≥3.0) / AVOID (<3.0)

### Stock Predictor — To Do
- ❌ Wire `score_engine.py` into `app.py` for full signals table
- ❌ Fix `use_container_width` deprecation → use `width='stretch'` / `width='content'`
- ❌ Add more stocks to the Google Sheet (col B row 4+)
- ❌ Train ML model (optional)
