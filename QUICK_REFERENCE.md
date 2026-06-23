# Quick Reference Guide — Stock Trading Dashboards

## 🎯 Dashboard Comparison

| Feature | ETF Screener | Stock Predictor |
|---------|-------------|-----------------|
| **Purpose** | Short-to-medium term ETF trading | Long-term stock investment |
| **Port** | 8501 | 8502 |
| **Data Source** | Google Sheet (ETF tracking) | Google Sheet (Stock tracking) |
| **Analysis Type** | Technical (RSI, MACD, EMA) | Multi-layer (Fund + Tech + Sent + Macro) |
| **Signal Types** | BUY / HOLD / SELL + Partial booking | STRONG BUY / BUY / HOLD / CAUTION / AVOID |
| **Time Horizon** | Days to weeks | Months to years (12M targets) |
| **Price Data** | NSE live + YF 15min fallback | YF historical + fast_info |
| **Special Features** | Trailing SL, partial profit tranches | Price targets, sentiment, fundamentals |

---

## 🚀 Quick Start

### 1. Run the Dashboards

```powershell
# Terminal 1: ETF Screener
streamlit run etf_screener/dashboard.py --server.port 8501

# Terminal 2: Stock Predictor
streamlit run stock_predictor/app.py --server.port 8502
```

### 2. Access the Dashboards

- **ETF Screener:** http://localhost:8501
- **Stock Predictor:** http://localhost:8502

---

## 📊 Adding Symbols

### ETF Screener Sheet
1. Open: https://docs.google.com/spreadsheets/d/1irjEYSjtaH60N_AcmPACxPvAbEmQwQzhgAYsPzSb6Iw/edit
2. Add NSE symbol to **Column B** (row 4+)
3. For holdings: Fill **Column C** (units) and **Column D** (avg cost)
4. For watchlist only: Leave units/cost empty
5. Dashboard auto-updates in 60 seconds

### Stock Predictor Sheet
1. Open: https://docs.google.com/spreadsheets/d/1MMg1m4fb379v2Qn1HEain1akLY-HSy_bEHx2rQicWRg/edit
2. Add NSE symbol to **Column B** (row 4+)
3. Same format as ETF screener
4. Example: SIEMENS, RELIANCE, INFY, TCS, etc.

---

## 🎨 Understanding Signals

### ETF Screener Signals

**BUY/HOLD/SELL based on portfolio P&L:**
- 🟢 **BUY MORE** — P&L < 0% or < 2% with BUY signal
- 🟡 **HOLD** — Breakeven to 8% gain
- 🔴 **SELL 25%** — P&L ≥ 12% (first tranche)
- 🔴 **SELL 50%** — P&L ≥ 18% (book half, ride half)
- 🔴 **SELL 75%** — P&L ≥ 25% (keep 25% riding)

**For Watchlist (no units):**
- 🟢 BUY — Technical score +2 or +3
- 🔴 SELL — Technical score -2 or -3
- 🟡 HOLD — Technical score -1, 0, +1

### Stock Predictor Signals

**Composite Score 0-10:**
- **STRONG BUY** — Score ≥ 7.5 (green)
- **BUY** — Score ≥ 6.0 (blue)
- **HOLD** — Score ≥ 4.5 (yellow)
- **CAUTION** — Score ≥ 3.0 (orange)
- **AVOID** — Score < 3.0 (red)

**Score Breakdown:**
- Fundamental: 40% (P/E, ROE, EPS growth, debt, revenue)
- Technical: 30% (RSI, MACD, EMA trend)
- Sentiment: 15% (News analysis via VADER)
- Macro: 15% (Nifty trend, USD/INR)

---

## 📈 Reading the Tables

### ETF Screener Table Columns

| Column | Meaning |
|--------|---------|
| **Signal** | Action recommendation + profit booking tranche |
| **Sell Qty** | Units to sell at this tranche (if applicable) |
| **Score** | Technical score -3 to +3 |
| **Buy Prob %** | Probability-weighted buy signal (5-95%) |
| **Trail SL** | 3% below 10-day high — exit if breached |
| **Src** | 🟢 NSE Live (real-time) / 🟡 YF ~15m / ⚪ EOD |

### Stock Predictor Table Columns

| Column | Meaning |
|--------|---------|
| **Signal** | STRONG BUY / BUY / HOLD / CAUTION / AVOID |
| **Score** | Composite 0-10 (weighted across 4 layers) |
| **12M Target** | Estimated price 12 months ahead |
| **Upside %** | % gain from current price to target |
| **Fund Score** | Fundamental strength 0-10 |
| **Tech Score** | Technical strength 0-10 |
| **Sentiment** | BULLISH / NEUTRAL / BEARISH |
| **P/E** | Price-to-Earnings ratio |
| **ROE** | Return on Equity % |
| **RSI** | Relative Strength Index (14-day) |
| **MACD** | BULLISH (above signal) / BEARISH |
| **EMA Trend** | UPTREND / DOWNTREND |

---

## 🔧 Troubleshooting

### "No stocks/ETFs loaded"
- Check sheet is publicly shared: **Anyone with link → Viewer**
- Verify symbols are in Column B starting row 4
- Check for typos in NSE symbols (must be uppercase)

### "Could not analyze [SYMBOL]"
- Symbol may not be listed on NSE or not in yfinance
- Check if symbol exists: https://finance.yahoo.com (add .NS suffix)
- Example: SIEMENS → SIEMENS.NS

### "Slow signal generation"
- Stock predictor fetches fundamentals + news for each stock
- Expected: 3-5 seconds per stock
- For 10 stocks: ~30-50 seconds total
- Progress bar shows status

### "Sheet changes not reflecting"
- Wait 60 seconds for cache to expire
- Or restart the dashboard to force refresh

---

## 💡 Pro Tips

### ETF Screener
1. **Buy Prob %** is more nuanced than raw score
   - Factors in RSI oversold, MACD, proximity to 52-week low
   - ≥70% = strong buy signal
2. **Trail SL** updates daily — check before market open
3. **Partial booking** preserves upside while locking profits

### Stock Predictor
1. **STRONG BUY** is rare — high conviction signal
2. **12M Target** assumes sector P/E + EPS growth
3. **Sentiment** can be noisy — weight with fundamentals
4. **Focus on Fund Score** for long-term holds
5. **P/E < 15 + ROE > 20%** = quality value play

---

## 📅 When to Use Each Dashboard

### Use ETF Screener When:
- Trading ETFs (index funds, sectoral, thematic)
- Short-to-medium term horizon (days to weeks)
- Looking for entry/exit points based on technicals
- Want to book partial profits at milestones
- Need real-time NSE prices

### Use Stock Predictor When:
- Investing in individual stocks
- Long-term horizon (6-12+ months)
- Interested in fundamentals + macro environment
- Want comprehensive analysis (not just technicals)
- Planning portfolio allocation

### Use Both When:
- ETF core portfolio + stock satellites
- Different time horizons for different holdings
- Cross-referencing signals (e.g., NIFTY BEES on ETF, TCS on stock)

---

## 🛡️ Risk Management

### ETF Screener
- **Stop Loss:** 2% below entry (or trail SL if in profit)
- **Position Sizing:** Based on risk category
  - Stable: larger positions (e.g., NIFTYBEES, GOLDBEES)
  - Aggressive: medium positions (e.g., BANKBEES)
  - Very Aggressive: smaller positions (e.g., JUNIORBEES, MOM100)
- **Tranches:** Never sell 100% at once — ride winners

### Stock Predictor
- **Score-Based Allocation:**
  - STRONG BUY: Larger position (if fundamentals strong)
  - BUY: Medium position
  - HOLD: Maintain or reduce
  - CAUTION/AVOID: Exit or avoid entry
- **Diversification:** Don't concentrate all in one stock
- **Rebalance:** Review quarterly based on updated signals

---

## 🔄 Refresh Cycles

| Component | Cache TTL | Notes |
|-----------|-----------|-------|
| Google Sheets | 60 sec | Portfolio + watchlist data |
| NSE Live Price | 30 sec | ETF screener only |
| YF Price Data | 60 sec | 15-min delayed or EOD |
| Dashboard Auto-refresh | 5 min (ETF) / 10 min (Stock) | Full page reload |

---

## 📞 Support Files

- **Project Notes:** `/memories/repo/project_notes.md`
- **Build Summary:** `BUILD_SUMMARY.md`
- **Session Memory:** `session_memory.md` (current work log)

---

**Happy Trading!** 📈✨

Remember:
- ETF Screener = Tactical trading
- Stock Predictor = Strategic investing
- Both use same Google Sheets format for consistency
