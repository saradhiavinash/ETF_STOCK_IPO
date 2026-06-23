"""
position_sizer.py — Calculate position size using Fixed % risk
Kelly Criterion also available.
"""


def fixed_percent_size(
    portfolio_value: float,
    risk_pct: float,
    entry_price: float,
    stop_loss: float,
) -> dict:
    """
    Risk a fixed % of portfolio on this trade.
    risk_pct: e.g. 0.02 = risk 2% of portfolio per trade
    """
    if entry_price <= stop_loss:
        return {"error": "Stop loss must be below entry price"}

    risk_per_share = entry_price - stop_loss
    max_loss = portfolio_value * risk_pct
    units = int(max_loss / risk_per_share)
    position_value = units * entry_price

    return {
        "units": units,
        "position_value": round(position_value, 2),
        "risk_per_share": round(risk_per_share, 2),
        "max_loss": round(max_loss, 2),
    }


def kelly_size(win_rate: float, avg_win: float, avg_loss: float) -> float:
    """
    Kelly Criterion: returns fraction of portfolio to invest.
    win_rate: 0.0 to 1.0
    avg_win / avg_loss: in currency or ratio
    """
    if avg_loss == 0:
        return 0.0
    b = avg_win / avg_loss
    kelly = (b * win_rate - (1 - win_rate)) / b
    return max(0.0, min(kelly, 0.25))  # cap at 25% (half-Kelly safety)
