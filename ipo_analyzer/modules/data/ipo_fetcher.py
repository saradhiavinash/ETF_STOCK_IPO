"""
ipo_fetcher.py — Fetch IPO details from web sources
Automatically fetches: price band, lot size, dates, subscription, GMP, financials
"""

import requests
from bs4 import BeautifulSoup
import streamlit as st
from datetime import datetime
import re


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
    
    # Try to fetch from multiple sources
    try:
        # Source 1: MoneyControl IPO
        data_mc = _fetch_from_moneycontrol(symbol, company)
        if data_mc:
            data.update(data_mc)
    except Exception as e:
        pass
    
    try:
        # Source 2: InvestorGain (for GMP)
        data_gmp = _fetch_gmp_investorgain(symbol, company)
        if data_gmp:
            data.update(data_gmp)
    except Exception as e:
        pass
    
    try:
        # Source 3: Chittorgarh (for subscription and details)
        data_ch = _fetch_from_chittorgarh(symbol, company)
        if data_ch:
            data.update(data_ch)
    except Exception as e:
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
    
    return data


def _fetch_from_moneycontrol(symbol: str, company: str) -> dict | None:
    """Fetch IPO details from MoneyControl."""
    # This is a placeholder - actual implementation would scrape MoneyControl
    # For now, return mock data structure
    return None


def _fetch_gmp_investorgain(symbol: str, company: str) -> dict | None:
    """Fetch Grey Market Premium from InvestorGain."""
    # Placeholder - would scrape real GMP data
    return None


def _fetch_from_chittorgarh(symbol: str, company: str) -> dict | None:
    """Fetch subscription and IPO details from Chittorgarh."""
    # Placeholder - would scrape subscription data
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
