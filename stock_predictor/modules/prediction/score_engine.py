"""
score_engine.py — Composite long-term signal engine
Weights: Fundamental 40% | Technical 30% | Sentiment 15% | Macro 15%
Output: STRONG BUY / BUY / HOLD / CAUTION / AVOID
"""

from modules.analysis.technical import get_technical_signals
from modules.analysis.fundamental import score_fundamentals
from modules.analysis.sentiment import get_sentiment
from modules.analysis.macro import get_macro_score
from modules.data.price_fetcher import get_price_history, get_current_price
from modules.data.fundamental_fetcher import get_fundamentals


WEIGHTS = {
    "fundamental": 0.40,
    "technical":   0.30,
    "sentiment":   0.15,
    "macro":       0.15,
}


def generate_signal(symbol: str, label: str) -> dict:
    """
    Full pipeline: fetch data → score → combine → return signal dict.
    """
    # 1. Fetch
    price_df = get_price_history(symbol, period="2y")
    fundamentals = get_fundamentals(symbol)
    price_info = get_current_price(symbol)

    # 2. Score each layer (normalize all to 0–10)
    tech = get_technical_signals(price_df)
    tech_score_raw = tech.get("score", 0)  # -3 to +3
    tech_score_10 = (tech_score_raw + 3) / 6 * 10  # map to 0–10

    fund = score_fundamentals(fundamentals)
    fund_score_10 = fund.get("fundamental_score", 5)  # already 0–10

    sent = get_sentiment(label)
    sent_raw = sent.get("score", 0.0)  # -1 to +1
    sent_score_10 = (sent_raw + 1) / 2 * 10  # map to 0–10

    macro = get_macro_score()
    macro_raw = macro.get("macro_score", 0)  # -1 to +1
    macro_score_10 = (macro_raw + 1) / 2 * 10

    # 3. Weighted composite (0–10)
    composite = (
        fund_score_10  * WEIGHTS["fundamental"] +
        tech_score_10  * WEIGHTS["technical"] +
        sent_score_10  * WEIGHTS["sentiment"] +
        macro_score_10 * WEIGHTS["macro"]
    )

    # 4. Action
    if composite >= 7.5:
        action, color = "STRONG BUY", "#00C9A7"
    elif composite >= 6.0:
        action, color = "BUY", "#00B4D8"
    elif composite >= 4.5:
        action, color = "HOLD", "#FFD166"
    elif composite >= 3.0:
        action, color = "CAUTION", "#FF9F1C"
    else:
        action, color = "AVOID", "#EF476F"

    # 5. Price target (simple DCF-inspired: EPS growth + P/E rerating)
    from modules.prediction.price_target import estimate_price_target
    price_target = estimate_price_target(fundamentals, price_info)

    current_price = price_info.get("price", 0)
    upside_pct = (
        round((price_target - current_price) / current_price * 100, 1)
        if price_target and current_price else None
    )

    return {
        "symbol": symbol,
        "label": label,
        "action": action,
        "color": color,
        "composite_score": round(composite, 1),
        "fundamental_score": round(fund_score_10, 1),
        "technical_score": round(tech_score_10, 1),
        "sentiment": sent.get("sentiment"),
        "macro_score": round(macro_score_10, 1),
        "current_price": current_price,
        "day_change_pct": price_info.get("day_change_pct"),
        "week52_high": price_info.get("week52_high"),
        "week52_low": price_info.get("week52_low"),
        "price_target_12m": price_target,
        "upside_pct": upside_pct,
        "rsi": tech.get("rsi"),
        "macd": tech.get("macd"),
        "ema_trend": tech.get("ema_trend"),
        "golden_cross": tech.get("golden_cross"),
        "pe_ratio": fundamentals.get("pe_ratio"),
        "roe": fundamentals.get("roe"),
        "eps_growth": fundamentals.get("eps_growth_yoy"),
        "fund_details": fund.get("details", {}),
    }
