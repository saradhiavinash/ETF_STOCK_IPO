"""
Test IPO data fetching for specific IPOs
"""
import sys
sys.path.insert(0, 'ipo_analyzer')

from modules.data.ipo_fetcher import fetch_ipo_details

# Test IPOs
ipos_to_test = [
    ("TURTLEMINT", "Turtlemint Fintech Solutions"),
    ("RIYAASAT", "Riyaasat Lifestyle"),
]

print("Testing IPO data fetching...\n")
print("=" * 80)

for symbol, company in ipos_to_test:
    print(f"\n🔍 Fetching: {company} ({symbol})")
    print("-" * 80)
    
    data = fetch_ipo_details(symbol, company)
    
    print(f"Company: {data['company']}")
    print(f"Symbol: {data['symbol']}")
    print(f"Price Band: {data.get('price_band', '—')}")
    print(f"Lot Size: {data.get('lot_size', '—')}")
    print(f"GMP: {data.get('gmp', '—')}")
    print(f"Status: {data.get('status', '—')}")
    print(f"Subscription: {data.get('subscription_total', '—')}")
    print(f"P/E: {data.get('pe_ratio', '—')}")
    print(f"Sources attempted: {data.get('_sources', [])}")
    print(f"Fetched real data: {data.get('_fetched_real_data', False)}")

print("\n" + "=" * 80)
print("\n✅ Test complete!")
print("\nIf all fields show '—', the scrapers couldn't find these IPOs on:")
print("  - IPOWatch.in")
print("  - MoneyControl")
print("  - InvestorGain")
print("  - Chittorgarh")
print("\nReasons:")
print("  1. IPO not listed on these sites yet")
print("  2. Symbol/name mismatch")
print("  3. URLs constructed don't exist")
print("\nSolution: Add data manually to Google Sheet columns C-I")
