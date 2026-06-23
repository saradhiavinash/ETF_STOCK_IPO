"""
ipo_fetcher.py — Fetch IPO details from web sources
Automatically fetches: price band, lot size, dates, subscription, GMP, financials
"""

import requests
from bs4 import BeautifulSoup
import streamlit as st
from datetime import datetime
import re
import json


def _fetch_from_nse(symbol: str, company: str) -> dict | None:
    """
    Fetch IPO data from NSE India.
    https://www.nseindia.com/market-data/all-upcoming-issues-ipo
    """
    try:
        # NSE requires headers to avoid blocking
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Referer': 'https://www.nseindia.com/',
            'Connection': 'keep-alive',
        }
        
        # First, get the main page to establish session
        session = requests.Session()
        session.get('https://www.nseindia.com/', headers=headers, timeout=10)
        
        # Now fetch the IPO data API endpoint
        api_url = 'https://www.nseindia.com/api/ipo-current-issue'
        response = session.get(api_url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            # Try the HTML page as fallback
            html_url = 'https://www.nseindia.com/market-data/all-upcoming-issues-ipo'
            response = session.get(html_url, headers=headers, timeout=10)
            
            if response.status_code != 200:
                return None
            
            soup = BeautifulSoup(response.text, 'html.parser')
            page_text = soup.get_text()
            
            # Search for IPO in page content
            if symbol.upper() not in page_text.upper() and company.upper() not in page_text.upper():
                return None
            
            data = {}
            
            # Find the section containing our IPO
            lines = page_text.split('\n')
            for i, line in enumerate(lines):
                if symbol.upper() in line.upper() or company.upper() in line.upper():
                    context = '\n'.join(lines[max(0, i-3):min(len(lines), i+15)])
                    
                    # Extract price band
                    price_match = re.search(r'₹?\s*(\d{2,4})\s*[-–to]+\s*₹?\s*(\d{2,4})', context)
                    if price_match:
                        lower = int(price_match.group(1))
                        upper = int(price_match.group(2))
                        if 10 <= lower <= 10000 and 10 <= upper <= 10000 and upper > lower:
                            data["price_band"] = f"{lower}-{upper}"
                    
                    # Extract lot size
                    lot_match = re.search(r'\b(\d+)\s*(?:shares?|lots?)\b', context, re.I)
                    if lot_match:
                        lot_val = int(lot_match.group(1))
                        if 10 <= lot_val <= 500:
                            data["lot_size"] = lot_val
                    
                    # Extract dates
                    date_match = re.findall(r'(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})', context)
                    if len(date_match) >= 2:
                        data["open_date"] = date_match[0]
                        data["close_date"] = date_match[1]
                    
                    # Extract issue size
                    size_match = re.search(r'₹?\s*([\d,]+)\s*(?:Cr|crore)', context, re.I)
                    if size_match:
                        data["issue_size"] = f"₹{size_match.group(1)} Cr"
                    
                    break
            
            return data if data else None
        
        # If API response is JSON
        try:
            json_data = response.json()
            
            # Search through the IPO list
            if isinstance(json_data, list):
                for ipo in json_data:
                    if isinstance(ipo, dict):
                        ipo_name = str(ipo.get('companyName', '')).upper()
                        ipo_symbol = str(ipo.get('symbol', '')).upper()
                        
                        if symbol.upper() in ipo_symbol or company.upper() in ipo_name:
                            data = {}
                            
                            # Extract price band
                            if 'priceband' in ipo or 'priceBand' in ipo:
                                price_band = ipo.get('priceband') or ipo.get('priceBand')
                                if price_band:
                                    data["price_band"] = str(price_band).strip()
                            
                            # Extract lot size
                            if 'lotSize' in ipo or 'lotsize' in ipo:
                                lot = ipo.get('lotSize') or ipo.get('lotsize')
                                try:
                                    data["lot_size"] = int(lot)
                                except:
                                    pass
                            
                            # Extract dates
                            if 'openDate' in ipo:
                                data["open_date"] = ipo.get('openDate')
                            if 'closeDate' in ipo:
                                data["close_date"] = ipo.get('closeDate')
                            
                            # Extract issue size
                            if 'issueSize' in ipo:
                                data["issue_size"] = ipo.get('issueSize')
                            
                            # Determine status
                            status = str(ipo.get('status', '')).lower()
                            if 'open' in status:
                                data["status"] = "Open"
                            elif 'upcoming' in status or 'forthcoming' in status:
                                data["status"] = "Upcoming"
                            elif 'closed' in status:
                                data["status"] = "Closed"
                            
                            return data
            
            return None
        except:
            return None
            
    except Exception as e:
        return None


def _fetch_from_zerodha(symbol: str, company: str) -> dict | None:
    """
    Fetch IPO data from Zerodha IPO page.
    https://zerodha.com/ipo/
    """
    try:
        url = "https://zerodha.com/ipo/"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            return None
        
        soup = BeautifulSoup(response.text, 'html.parser')
        data = {}
        
        # Get full page content for searching
        page_text = soup.get_text()
        
        # Check if company name or symbol appears
        if company.upper() in page_text.upper() or symbol.upper() in page_text.upper():
            
            # Search in all text content near the company/symbol
            # Find sections containing the IPO
            all_text = page_text
            
            # Extract price band more broadly
            # Look for pattern like "144-152" or "₹144 to ₹152" near company name
            lines = all_text.split('\n')
            for i, line in enumerate(lines):
                if symbol.upper() in line.upper() or company.upper() in line.upper():
                    # Check this line and next few lines for data
                    context = '\n'.join(lines[max(0, i-2):min(len(lines), i+10)])
                    
                    # Price band
                    price_match = re.search(r'₹?\s*(\d{2,4})\s*[-–to]+\s*₹?\s*(\d{2,4})', context)
                    if price_match and not data.get("price_band"):
                        lower = int(price_match.group(1))
                        upper = int(price_match.group(2))
                        # Sanity check - price should be between 10 and 10000
                        if 10 <= lower <= 10000 and 10 <= upper <= 10000 and upper > lower:
                            data["price_band"] = f"{lower}-{upper}"
                    
                    # Lot size (typically 50-200 for most IPOs)
                    lot_match = re.search(r'\b(\d+)\s*(?:shares?|lots?|units?)\b', context, re.I)
                    if lot_match and not data.get("lot_size"):
                        lot_val = int(lot_match.group(1))
                        if 10 <= lot_val <= 500:
                            data["lot_size"] = lot_val
                    
                    # Status
                    if re.search(r'\bopen\b|\bsubscribe\b', context, re.I):
                        data["status"] = "Open"
                    elif re.search(r'\bupcoming\b|\bsoon\b', context, re.I):
                        data["status"] = "Upcoming"
                    elif re.search(r'\bclosed?\b|\bended\b', context, re.I):
                        data["status"] = "Closed"
                    
                    # Dates (open/close)
                    date_pattern = r'(\d{1,2})\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+(\d{4})'
                    dates = re.findall(date_pattern, context, re.I)
                    if len(dates) >= 2:
                        data["open_date"] = f"{dates[0][0]} {dates[0][1]} {dates[0][2]}"
                        data["close_date"] = f"{dates[1][0]} {dates[1][1]} {dates[1][2]}"
                    
                    break
        
        return data if data else None
    except Exception as e:
        return None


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


@st.cache_data(ttl=60, show_spinner=False)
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
        # Source 1: NSE India (most reliable for Indian IPOs)
        data_nse = _fetch_from_nse(symbol, company)
        if data_nse:
            data.update(data_nse)
            sources_attempted.append("nse")
    except Exception as e:
        pass
    
    try:
        # Source 2: Zerodha IPO (good secondary source)
        data_zerodha = _fetch_from_zerodha(symbol, company)
        if data_zerodha:
            data.update(data_zerodha)
            sources_attempted.append("zerodha")
    except Exception as e:
        pass
    
    try:
        # Source 3: Generic IPO data aggregator
        data_generic = _fetch_generic_ipo_data(symbol, company)
        if data_generic:
            data.update(data_generic)
            sources_attempted.append("generic")
    except Exception as e:
        pass
    
    try:
        # Source 4: MoneyControl IPO
        data_mc = _fetch_from_moneycontrol(symbol, company)
        if data_mc:
            data.update(data_mc)
            sources_attempted.append("moneycontrol")
    except Exception as e:
        pass
    
    try:
        # Source 5: InvestorGain (for GMP)
        data_gmp = _fetch_gmp_investorgain(symbol, company)
        if data_gmp:
            data.update(data_gmp)
            sources_attempted.append("investorgain")
    except Exception as e:
        pass
    
    try:
        # Source 6: Chittorgarh (for subscription and details)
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
@st.cache_data(ttl=60, show_spinner=False)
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
