"""
fundamental.py — Score a stock based on fundamental metrics
Scoring range: 0 to 10
"""


def score_fundamentals(data: dict) -> dict:
    """
    Input: dict from fundamental_fetcher.get_fundamentals()
    Returns: score (0-10) and individual metric grades
    """
    score = 0
    details = {}

    # P/E ratio (lower is better for value)
    pe = data.get("pe_ratio")
    if pe:
        if pe < 15:
            score += 2; details["pe"] = "UNDERVALUED"
        elif pe < 25:
            score += 1; details["pe"] = "FAIR"
        else:
            details["pe"] = "EXPENSIVE"

    # EPS growth
    eps_growth = data.get("eps_growth_yoy")
    if eps_growth:
        if eps_growth > 0.20:
            score += 2; details["eps_growth"] = "STRONG"
        elif eps_growth > 0.10:
            score += 1; details["eps_growth"] = "MODERATE"
        else:
            details["eps_growth"] = "WEAK"

    # Revenue growth
    rev_growth = data.get("revenue_growth")
    if rev_growth:
        if rev_growth > 0.15:
            score += 2; details["revenue_growth"] = "STRONG"
        elif rev_growth > 0.05:
            score += 1; details["revenue_growth"] = "MODERATE"
        else:
            details["revenue_growth"] = "WEAK"

    # ROE (Return on Equity)
    roe = data.get("roe")
    if roe:
        if roe > 0.20:
            score += 2; details["roe"] = "EXCELLENT"
        elif roe > 0.12:
            score += 1; details["roe"] = "GOOD"
        else:
            details["roe"] = "POOR"

    # Debt/Equity
    de = data.get("debt_to_equity")
    if de is not None:
        if de < 0.5:
            score += 2; details["debt"] = "LOW DEBT"
        elif de < 1.5:
            score += 1; details["debt"] = "MODERATE DEBT"
        else:
            details["debt"] = "HIGH DEBT"

    return {
        "fundamental_score": min(score, 10),
        "details": details,
    }
