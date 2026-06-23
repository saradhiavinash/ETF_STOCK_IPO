"""
ipo_analyzer.py — Analyze IPO and provide BUY/HOLD/AVOID recommendation
Scoring system based on: Valuation, Financials, Subscription, GMP, Industry
"""


def analyze_ipo(data: dict) -> dict:
    """
    Analyze IPO data and return recommendation with detailed scores.
    
    Returns:
        {
            "action": "BUY" | "HOLD" | "AVOID",
            "score": int (0-100),
            "recommendation": str,
            "valuation_score": int (0-20),
            "financial_score": int (0-25),
            "subscription_score": int (0-25),
            "gmp_score": int (0-20),
            "risk_score": int (0-10),
            "details": str
        }
    """
    
    valuation_score = _score_valuation(data)
    financial_score = _score_financials(data)
    subscription_score = _score_subscription(data)
    gmp_score = _score_gmp(data)
    risk_score = _score_risk(data)
    
    total_score = valuation_score + financial_score + subscription_score + gmp_score + risk_score
    
    # Adjust for missing data - if we have very limited data, be more cautious
    data_availability = sum([
        1 if data.get("pe_ratio") else 0,
        1 if data.get("gmp") else 0,
        1 if data.get("subscription_total") else 0,
        1 if data.get("price_band") else 0,
    ])
    
    # If less than 2 fields available, reduce score (incomplete information)
    if data_availability < 2:
        total_score = int(total_score * 0.7)  # 30% penalty for missing data
    
    # Determine action - be clear and actionable
    if total_score >= 70:
        action = "BUY"
        recommendation = "✅ Strong Buy — Attractive opportunity with good metrics"
    elif total_score >= 55:
        action = "BUY"
        recommendation = "✅ Buy — Good opportunity, reasonable risk-reward"
    elif total_score >= 40:
        action = "HOLD"
        recommendation = "⚠️ Hold/Watch — Mixed signals, wait for more data or better entry"
    elif total_score >= 25:
        action = "AVOID"
        recommendation = "❌ Avoid — Weak metrics or overvalued"
    else:
        action = "AVOID"
        recommendation = "❌ Strong Avoid — High risk, poor fundamentals"
    
    # Build detailed breakdown
    details = _build_details(data, valuation_score, financial_score, subscription_score, gmp_score, risk_score)
    
    return {
        "action": action,
        "score": total_score,
        "recommendation": recommendation,
        "valuation_score": valuation_score,
        "financial_score": financial_score,
        "subscription_score": subscription_score,
        "gmp_score": gmp_score,
        "risk_score": risk_score,
        "details": details
    }


def _score_valuation(data: dict) -> int:
    """Score based on P/E ratio vs industry (0-20 points)."""
    score = 0
    
    if data.get("pe_ratio") and data.get("industry_pe"):
        pe = data["pe_ratio"]
        ind_pe = data["industry_pe"]
        
        if pe < ind_pe * 0.7:  # 30% below industry = great
            score = 20
        elif pe < ind_pe * 0.85:  # 15% below = good
            score = 15
        elif pe < ind_pe:  # Below industry = fair
            score = 12
        elif pe < ind_pe * 1.15:  # Up to 15% premium = acceptable
            score = 8
        elif pe < ind_pe * 1.3:  # Up to 30% premium = expensive
            score = 4
        else:  # >30% premium = overvalued
            score = 0
    
    return score


def _score_financials(data: dict) -> int:
    """Score based on revenue, profit, debt (0-25 points)."""
    score = 0
    
    # Revenue check (0-10 points)
    if data.get("revenue"):
        rev = data["revenue"]
        if rev >= 1000:  # ₹1000 Cr+
            score += 10
        elif rev >= 500:  # ₹500-1000 Cr
            score += 7
        elif rev >= 200:  # ₹200-500 Cr
            score += 5
        elif rev >= 100:  # ₹100-200 Cr
            score += 3
    
    # Profitability (0-10 points)
    if data.get("profit") and data.get("revenue"):
        profit_margin = (data["profit"] / data["revenue"]) * 100
        if profit_margin >= 20:  # 20%+ margin
            score += 10
        elif profit_margin >= 15:  # 15-20%
            score += 8
        elif profit_margin >= 10:  # 10-15%
            score += 6
        elif profit_margin >= 5:  # 5-10%
            score += 4
        elif profit_margin > 0:  # Profitable
            score += 2
    
    # Debt to Equity (0-5 points)
    if data.get("debt_equity") is not None:
        de = data["debt_equity"]
        if de < 0.3:  # Low debt
            score += 5
        elif de < 0.6:  # Moderate debt
            score += 3
        elif de < 1.0:  # Acceptable debt
            score += 1
    
    return score


def _score_subscription(data: dict) -> int:
    """Score based on subscription levels (0-25 points)."""
    score = 0
    
    # Retail subscription (0-10 points) — most important for listing gains
    if data.get("subscription_retail"):
        retail = data["subscription_retail"]
        if retail >= 10:  # 10x+ = excellent
            score += 10
        elif retail >= 5:  # 5-10x = very good
            score += 8
        elif retail >= 3:  # 3-5x = good
            score += 6
        elif retail >= 2:  # 2-3x = fair
            score += 4
        elif retail >= 1:  # Subscribed
            score += 2
    
    # QIB subscription (0-8 points) — institutional interest
    if data.get("subscription_qib"):
        qib = data["subscription_qib"]
        if qib >= 5:  # 5x+
            score += 8
        elif qib >= 3:  # 3-5x
            score += 6
        elif qib >= 2:  # 2-3x
            score += 4
        elif qib >= 1:  # Subscribed
            score += 2
    
    # NII subscription (0-7 points) — HNI interest
    if data.get("subscription_nii"):
        nii = data["subscription_nii"]
        if nii >= 5:  # 5x+
            score += 7
        elif nii >= 3:  # 3-5x
            score += 5
        elif nii >= 2:  # 2-3x
            score += 3
        elif nii >= 1:  # Subscribed
            score += 1
    
    return score


def _score_gmp(data: dict) -> int:
    """Score based on Grey Market Premium (0-20 points)."""
    score = 0
    
    if data.get("gmp_pct"):
        gmp_pct = data["gmp_pct"]
        
        if gmp_pct >= 30:  # 30%+ premium = very strong
            score = 20
        elif gmp_pct >= 20:  # 20-30% = strong
            score = 17
        elif gmp_pct >= 15:  # 15-20% = good
            score = 14
        elif gmp_pct >= 10:  # 10-15% = positive
            score = 11
        elif gmp_pct >= 5:  # 5-10% = slight positive
            score = 7
        elif gmp_pct >= 0:  # 0-5% = neutral
            score = 4
        elif gmp_pct >= -5:  # 0 to -5% = slight negative
            score = 2
        # Negative GMP = 0 points
    
    return score


def _score_risk(data: dict) -> int:
    """Score based on overall risk factors (0-10 points)."""
    score = 10  # Start with full points, deduct for risks
    
    # High debt = risky
    if data.get("debt_equity") and data["debt_equity"] > 1.0:
        score -= 3
    
    # Overvalued = risky
    if data.get("pe_ratio") and data.get("industry_pe"):
        if data["pe_ratio"] > data["industry_pe"] * 1.5:
            score -= 3
    
    # Weak subscription = risky
    if data.get("subscription_total") and data["subscription_total"] < 1.0:
        score -= 2
    
    # Negative GMP = risky
    if data.get("gmp_pct") and data["gmp_pct"] < 0:
        score -= 2
    
    return max(0, score)


def _build_details(data: dict, val_sc: int, fin_sc: int, sub_sc: int, gmp_sc: int, risk_sc: int) -> str:
    """Build detailed analysis breakdown."""
    lines = []
    
    lines.append(f"**Valuation Score: {val_sc}/20**")
    if data.get("pe_ratio") and data.get("industry_pe"):
        lines.append(f"  • P/E: {data['pe_ratio']} vs Industry: {data['industry_pe']}")
    
    lines.append(f"\n**Financial Score: {fin_sc}/25**")
    if data.get("revenue"):
        lines.append(f"  • Revenue: ₹{data['revenue']} Cr")
    if data.get("profit"):
        margin = round((data['profit'] / data['revenue']) * 100, 1) if data.get('revenue') else 0
        lines.append(f"  • Profit: ₹{data['profit']} Cr (Margin: {margin}%)")
    if data.get("debt_equity") is not None:
        lines.append(f"  • Debt/Equity: {data['debt_equity']}")
    
    lines.append(f"\n**Subscription Score: {sub_sc}/25**")
    if data.get("subscription_retail"):
        lines.append(f"  • Retail: {data['subscription_retail']}x")
    if data.get("subscription_qib"):
        lines.append(f"  • QIB: {data['subscription_qib']}x")
    if data.get("subscription_nii"):
        lines.append(f"  • NII: {data['subscription_nii']}x")
    
    lines.append(f"\n**Market Sentiment (GMP) Score: {gmp_sc}/20**")
    if data.get("gmp"):
        lines.append(f"  • GMP: ₹{data['gmp']} ({data.get('gmp_pct', 0)}%)")
    if data.get("expected_listing"):
        lines.append(f"  • Expected Listing: ₹{data['expected_listing']}")
    
    lines.append(f"\n**Risk Score: {risk_sc}/10**")
    
    return "\n".join(lines)
