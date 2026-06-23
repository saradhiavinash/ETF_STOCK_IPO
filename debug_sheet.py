"""
Debug Google Sheet structure
"""
import pandas as pd

GOOGLE_SHEET_CSV = (
    "https://docs.google.com/spreadsheets/d/"
    "1S_pl68J22LP7lXZOJ1JxBLjFcTJJm9vuZZiEDUtx7ko/export?format=csv&gid=1641153372"
)

print("Loading Google Sheet IPO tab...")
print("=" * 80)

df = pd.read_csv(GOOGLE_SHEET_CSV, header=None, dtype=str)

print(f"\nTotal rows: {len(df)}")
print(f"Total columns: {len(df.columns)}\n")

print("First 10 rows:")
print("-" * 80)

for i in range(min(10, len(df))):
    row = df.iloc[i]
    print(f"Row {i}: ", end="")
    for j in range(min(10, len(row))):
        val = row.iloc[j]
        if pd.notna(val):
            print(f"[{j}]={val[:30] if len(str(val)) > 30 else val} ", end="")
    print()

print("\n" + "=" * 80)
print("\nExpected structure:")
print("Row 0: empty/header")
print("Row 1: [_, 'IPO Tracker']")
print("Row 2: [_, 'Company', 'Symbol', 'Price Band', ...]")
print("Row 3+: [_, <company>, <symbol>, <data>...]")
