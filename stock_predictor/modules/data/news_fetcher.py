"""
news_fetcher.py — Fetch latest news headlines via Google News RSS
Uses VADER for quick sentiment scoring per article.
"""

import feedparser
import requests
from urllib.parse import quote


def get_news(query: str, max_articles: int = 10) -> list[dict]:
    """
    Fetch news articles for a query from Google News RSS.
    Returns list of {title, link, published, summary}.
    """
    url = f"https://news.google.com/rss/search?q={quote(query)}&hl=en-IN&gl=IN&ceid=IN:en"
    try:
        feed = feedparser.parse(url)
        articles = []
        for entry in feed.entries[:max_articles]:
            articles.append({
                "title": entry.get("title", ""),
                "link": entry.get("link", ""),
                "published": entry.get("published", ""),
                "summary": entry.get("summary", ""),
            })
        return articles
    except Exception as e:
        print(f"[news_fetcher] Error fetching news for '{query}': {e}")
        return []
