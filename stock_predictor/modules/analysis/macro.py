"""
macro.py — Score the macro environment
Returns a macro score contribution (-1, 0, +1)
"""

from modules.data.macro_fetcher import get_nifty50_trend, get_usdinr


def get_macro_score() -> dict:
    """
    Returns macro score and signals.
    Score: +1 (favorable), 0 (neutral), -1 (unfavorable)
    """
    score = 0
    signals = {}

    # Nifty trend
    nifty = get_nifty50_trend()
    if nifty:
        change = nifty.get("nifty_3m_change_pct", 0)
        if change > 5:
            score += 1; signals["market_trend"] = f"BULLISH (+{change}%)"
        elif change < -5:
            score -= 1; signals["market_trend"] = f"BEARISH ({change}%)"
        else:
            signals["market_trend"] = f"NEUTRAL ({change}%)"

    # USD/INR (weaker rupee = negative for imports)
    usdinr = get_usdinr()
    if usdinr:
        signals["usdinr"] = round(usdinr, 2)
        if usdinr > 86:
            score -= 1; signals["rupee"] = "WEAK RUPEE (negative)"
        elif usdinr < 83:
            score += 1; signals["rupee"] = "STRONG RUPEE (positive)"
        else:
            signals["rupee"] = "STABLE"

    return {
        "macro_score": max(-1, min(1, score)),
        "signals": signals,
    }
