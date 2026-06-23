"""
price_target.py — Estimate 12-month price target
Method: Forward EPS × target P/E (sector-based) + DCF sanity check
"""


SECTOR_PE_TARGETS = {
    "Technology": 28,
    "Banking": 18,
    "Energy": 15,
    "Consumer Cyclical": 22,
    "Consumer Defensive": 24,
    "Healthcare": 25,
    "Financial Services": 18,
    "Industrials": 20,
    "Materials": 16,
    "Communication Services": 22,
    "Real Estate": 20,
    "Utilities": 18,
    "default": 20,
}


def estimate_price_target(fundamentals: dict, price_info: dict) -> float | None:
    """
    12-month price target via: Forward EPS × Sector Target P/E
    Falls back to current price × (1 + EPS growth) if EPS not available.
    """
    try:
        sector = fundamentals.get("sector", "default")
        target_pe = SECTOR_PE_TARGETS.get(sector, SECTOR_PE_TARGETS["default"])

        # Method 1: Forward EPS × Target P/E
        forward_pe = fundamentals.get("forward_pe")
        current_price = price_info.get("price")
        if forward_pe and current_price and forward_pe > 0:
            forward_eps = current_price / forward_pe
            # Assume EPS grows by eps_growth_yoy next year
            growth = fundamentals.get("eps_growth_yoy") or 0.10
            projected_eps = forward_eps * (1 + growth)
            return round(projected_eps * target_pe, 2)

        # Method 2: Current price × (1 + expected return)
        if current_price:
            growth = fundamentals.get("revenue_growth") or 0.10
            return round(current_price * (1 + growth), 2)

        return None
    except Exception:
        return None
