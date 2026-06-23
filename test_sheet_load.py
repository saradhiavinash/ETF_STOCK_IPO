"""
Test what IPOs are being loaded from Google Sheet
"""
import sys
sys.path.insert(0, 'ipo_analyzer')

from modules.data.sheet_reader import load_ipos

print("Testing Google Sheet IPO loading...\n")
print("=" * 80)

ipos = load_ipos()

if ipos:
    print(f"\n✅ Found {len(ipos)} IPO(s) in the sheet:\n")
    
    for i, ipo in enumerate(ipos, 1):
        print(f"{i}. {ipo['company']} ({ipo['symbol']})")
        
        # Show manual data if provided
        manual_fields = []
        if 'manual_price_band' in ipo:
            manual_fields.append(f"Price Band: {ipo['manual_price_band']}")
        if 'manual_lot_size' in ipo:
            manual_fields.append(f"Lot Size: {ipo['manual_lot_size']}")
        if 'manual_gmp' in ipo:
            manual_fields.append(f"GMP: {ipo['manual_gmp']}")
        if 'manual_status' in ipo:
            manual_fields.append(f"Status: {ipo['manual_status']}")
        if 'manual_subscription' in ipo:
            manual_fields.append(f"Subscription: {ipo['manual_subscription']}")
        if 'manual_pe' in ipo:
            manual_fields.append(f"P/E: {ipo['manual_pe']}")
        
        if manual_fields:
            print(f"   Manual data: {', '.join(manual_fields)}")
        else:
            print(f"   No manual data provided")
        print()
else:
    print("❌ No IPOs found in the sheet!")
    print("\nCheck that:")
    print("  - Google Sheet has data in rows 4+ (row 3 is header)")
    print("  - Column B has Company Name")
    print("  - Column C has Symbol")

print("=" * 80)
