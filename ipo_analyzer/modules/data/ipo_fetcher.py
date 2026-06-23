"""
ipo_fetcher.py — Fetch IPO details from web sources
Automatically fetches: price band, lot size, dates, subscription, GMP, financials
"""

import requests
from bs4 import BeautifulSoup
import streamlit as st
from datetime import datetime
import re


def _fetch_generic_ipo_data(symbol: str, company: str) -> dict | None:
    """
    Fetch IPO data from generic listing pages.
    Tries multiple common IPO listing URLs.
    """
    try:
        # Try IPO Watch
        urls_to_try = [
            f"https://ipowatch.in/ipo/{symbol.lower()}-ipo",
            f"https://ipowatch.in/upcoming-ipo/{symbol.lower()}",
        ]
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        for url in urls_to_try:
            try:
                response = requests.get(url, headers=headers, timeout=8)
                if response.status_code != 200:
                    continue
                
                soup = BeautifulSoup(response.text, 'html.parser')
                data = {}
                
                # Generic extraction patterns
                text_content = soup.get_text()
                
                # Price band pattern
                price_match = re.search(r'Price\s+Band[:\s]+₹?\s*(\d+)\s*[-to]+\s*₹?\s*(\d+)', text_content, re.I)
                if price_match:
                    data["price_band"] = f"{price_match.group(1)}-{price_match.group(2)}"
                
                # Lot size pattern
                lot_match = re.search(r'Lot\s+Size[:\s]+(\d+)', text_content, re.I)
                if lot_match:
                    data["lot_size"] = int(lot_match.group(1))
                
                # GMP pattern
                gmp_match = re.search(r'GMP[:\s]+₹?\s*(\d+)', text_content, re.I)
                if gmp_match:
                    data["gmp"] = int(gmp_match.group(1))
                
                # Subscription pattern
                sub_match = re.search(r'Subscription[:\s]+([\d.]+)\s*x', text_content, re.I)
                if sub_match:
                    data["subscription_total"] = float(sub_match.group(1))
                
                if data:
                    return data
                    
            except Exception:
                continue
        
        return None
    except Exception:
        return None


@st.cache_data(ttl=600, show_spinner=False)
def fetch_ipo_details(symbol: str, company: str) -> dict:
    """
    Fetch comprehensive IPO details from multiple sources.
    Returns dict with all available data.
    """
    data = {
        "symbol": symbol,
        "company": company,
        "price_band": None,
        "lot_size": None,
        "open_date": None,
        "close_date": None,
        "listing_date": None,
        "issue_size": None,
        "gmp": None,
        "gmp_pct": None,
        "expected_listing": None,
        "subscription_qib": None,
        "subscription_nii": None,
        "subscription_retail": None,
        "subscription_total": None,
        "revenue": None,
        "profit": None,
        "pe_ratio": None,
        "industry_pe": None,
        "debt_equity": None,
        "industry": None,
        "registrar": None,
        "lead_managers": None,
        "min_investment": None,
        "status": "Upcoming",  # Upcoming, Open, Closed, Listed
    }
    
    # Try to fetch from multiple sources (continue even if one fails)
    sources_attempted = []
    
    try:
        # Source 1: Generic IPO data aggregator
        data_generic = _fetch_generic_ipo_data(symbol, company)
        if data_generic:
            data.update(data_generic)
            sources_attempted.append("generic")
    except Exception as e:
        pass
    
    try:
        # Source 2: MoneyControl IPO
        data_mc = _fetch_from_moneycontrol(symbol, company)
        if data_mc:
            data.update(data_mc)
            sources_attempted.append("moneycontrol")
    except Exception as e:
        pass
    
    try:
        # Source 3: InvestorGain (for GMP)
        data_gmp = _fetch_gmp_investorgain(symbol, company)
        if data_gmp:
            data.update(data_gmp)
            sources_attempted.append("investorgain")
    except Exception as e:
        pass
    
    try:
        # Source 4: Chittorgarh (for subscription and details)
        data_ch = _fetch_from_chittorgarh(symbol, company)
        if data_ch:
            data.update(data_ch)
            sources_attempted.append("chittorgarh")
    except Exception as e:
        pass
    
    # Determine IPO status based on dates
    if data.get("open_date") and data.get("close_date"):
        try:
            from datetime import datetime
            today = datetime.now()
            # Simple date comparison (enhance as needed)
            data["status"] = "Open"  # Default if we have dates
        except:
            pass
    
    # Calculate derived values
    if data["price_band"] and data["lot_size"]:
        try:
            # Extract upper price from band "200-210"
            prices = re.findall(r'\d+', str(data["price_band"]))
            if prices:
                upper_price = int(prices[-1])
                data["min_investment"] = upper_price * data["lot_size"]
        except Exception:
            pass
    
    if data["gmp"] and data["price_band"]:
        try:
            prices = re.findall(r'\d+', str(data["price_band"]))
            if prices:
                upper_price = int(prices[-1])
                data["expected_listing"] = upper_price + data["gmp"]
                data["gmp_pct"] = round((data["gmp"] / upper_price) * 100, 1)
        except Exception:
            pass
    
    # Add metadata about data sources
    data["_sources"] = sources_attempted
    data["_fetched_real_data"] = len(sources_attempted) > 0
    
    return data


def _fetch_from_moneycontrol(symbol: str, company: str) -> dict | None:
    """Fetch IPO details from MoneyControl."""
    try:
        # Search for IPO on MoneyControl
        search_url = f"https://www.moneycontrol.com/ipo/{symbol.lower()}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(search_url, headers=headers, timeout=10)
        if response.status_code != 200:
            return None
        
        soup = BeautifulSoup(response.text, 'html.parser')
        data = {}
        
        # Extract price band
        price_elem = soup.find(text=re.compile(r'Price Band', re.I))
        if price_elem:
            price_parent = price_elem.find_parent()
            if price_parent:
                price_text = price_parent.get_text()
                price_match = re.search(r'₹?\s*(\d+)\s*-\s*₹?\s*(\d+)', price_text)
                if price_match:
                    data["price_band"] = f"{price_match.group(1)}-{price_match.group(2)}"
        
        # Extract lot size
        lot_elem = soup.find(text=re.compile(r'Lot Size', re.I))
        if lot_elem:
            lot_parent = lot_elem.find_parent()
            if lot_parent:
                lot_text = lot_parent.get_text()
                lot_match = re.search(r'(\d+)', lot_text)
                if lot_match:
                    data["lot_size"] = int(lot_match.group(1))
        
        # Extract dates
        for date_field, key in [("Open", "open_date"), ("Close", "close_date"), ("Listing", "listing_date")]:
            date_elem = soup.find(text=re.compile(date_field, re.I))
            if date_elem:
                date_parent = date_elem.find_parent()
                if date_parent:
                    date_text = date_parent.get_text()
                    date_match = re.search(r'(\d{1,2}[/-]\w+[/-]\d{2,4})', date_text)
                    if date_match:
                        data[key] = date_match.group(1)
        
        # Extract issue size
        size_elem = soup.find(text=re.compile(r'Issue Size', re.I))
        if size_elem:
            size_parent = size_elem.find_parent()
            if size_parent:
                size_text = size_parent.get_text()
                size_match = re.search(r'₹\s*([\d,]+)\s*(Cr|crore)', size_text, re.I)
                if size_match:
                    data["issue_size"] = f"₹{size_match.group(1)} Cr"
        
        return data if data else None
    except Exception as e:
        return None


def _fetch_gmp_investorgain(symbol: str, company: str) -> dict | None:
    """Fetch Grey Market Premium from InvestorGain."""
    try:
        url = "https://www.investorgain.com/report/live-ipo-gmp/331/"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            return None
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find table with IPO data
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            for row in rows:
                cells = row.find_all(['td', 'th'])
                if len(cells) < 2:
                    continue
                
                # Check if row contains our company/symbol
                row_text = ' '.join([cell.get_text().strip() for cell in cells])
                if symbol.upper() in row_text.upper() or company.upper() in row_text.upper():
                    # Try to extract GMP value
                    for cell in cells:
                        cell_text = cell.get_text().strip()
                        # Look for GMP value (typically a number with ₹ or +/-)
                        gmp_match = re.search(r'[+\-]?\s*₹?\s*(\d+)', cell_text)
                        if gmp_match:
                            gmp_value = int(gmp_match.group(1))
                            if 0 <= gmp_value <= 500:  # Sanity check
                                return {"gmp": gmp_value}
        
        return None
    except Exception as e:
        return None


def _fetch_from_chittorgarh(symbol: str, company: str) -> dict | None:
    """Fetch subscription and IPO details from Chittorgarh."""
    try:
        # Try to find IPO page
        search_url = f"https://www.chittorgarh.com/ipo/{symbol.lower()}/latest-ipo-news.html"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(search_url, headers=headers, timeout=10)
        if response.status_code != 200:
            return None
        
        soup = BeautifulSoup(response.text, 'html.parser')
        data = {}
        
        # Extract subscription data
        for category, key in [
            ("QIB", "subscription_qib"),
            ("NII", "subscription_nii"),
            ("Retail", "subscription_retail"),
            ("Total", "subscription_total")
        ]:
            sub_elem = soup.find(text=re.compile(category, re.I))
            if sub_elem:
                sub_parent = sub_elem.find_parent()
                if sub_parent:
                    sub_text = sub_parent.get_text()
                    sub_match = re.search(r'([\d.]+)\s*x', sub_text, re.I)
                    if sub_match:
                        data[key] = float(sub_match.group(1))
        
        # Extract financials
        revenue_elem = soup.find(text=re.compile(r'Revenue', re.I))
        if revenue_elem:
            rev_parent = revenue_elem.find_parent()
            if rev_parent:
                rev_text = rev_parent.get_text()
                rev_match = re.search(r'₹\s*([\d,]+)\s*(Cr|crore)', rev_text, re.I)
                if rev_match:
                    data["revenue"] = float(rev_match.group(1).replace(',', ''))
        
        profit_elem = soup.find(text=re.compile(r'Profit|PAT', re.I))
        if profit_elem:
            profit_parent = profit_elem.find_parent()
            if profit_parent:
                profit_text = profit_parent.get_text()
                profit_match = re.search(r'₹\s*([\d,]+)\s*(Cr|crore)', profit_text, re.I)
                if profit_match:
                    data["profit"] = float(profit_match.group(1).replace(',', ''))
        
        # Extract P/E ratio
        pe_elem = soup.find(text=re.compile(r'P/E|PE Ratio', re.I))
        if pe_elem:
            pe_parent = pe_elem.find_parent()
            if pe_parent:
                pe_text = pe_parent.get_text()
                pe_match = re.search(r'([\d.]+)', pe_text)
                if pe_match:
                    data["pe_ratio"] = float(pe_match.group(1))
        
        return data if data else None
    except Exception as e:
        return None


# Mock data function for testing (remove when real scrapers are implemented)
@st.cache_data(ttl=600, show_spinner=False)
def get_mock_ipo_data(symbol: str, company: str) -> dict:
    """
    Return mock IPO data for testing.
    Replace this with real fetch_ipo_details() once scrapers are ready.
    """
    return {
        "symbol": symbol,
        "company": company,
        "price_band": "200-210",
        "lot_size": 71,
        "open_date": "2026-06-24",
        "close_date": "2026-06-26",
        "listing_date": "2026-07-01",
        "issue_size": "₹500 Cr",
        "gmp": 25,
        "gmp_pct": 11.9,
        "expected_listing": 235,
        "subscription_qib": 3.5,
        "subscription_nii": 2.8,
        "subscription_retail": 5.2,
        "subscription_total": 3.9,
        "revenue": 850,  # in Crores
        "profit": 95,    # in Crores
        "pe_ratio": 28.5,
        "industry_pe": 32.0,
        "debt_equity": 0.35,
        "industry": "IT Services",
        "registrar": "Link Intime India Pvt Ltd",
        "lead_managers": "ICICI Securities, Kotak Mahindra Capital",
        "min_investment": 14910,
        "status": "Open",
    }
