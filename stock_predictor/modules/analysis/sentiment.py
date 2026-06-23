"""
sentiment.py — News sentiment analysis using VADER
Returns: BULLISH / BEARISH / NEUTRAL with score
"""

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from modules.data.news_fetcher import get_news

_analyzer = SentimentIntensityAnalyzer()


def get_sentiment(query: str, max_articles: int = 10) -> dict:
    """
    Fetch news for query, score each article, return aggregate sentiment.
    """
    articles = get_news(query, max_articles)
    if not articles:
        return {"sentiment": "NEUTRAL", "score": 0.0, "articles": []}

    scores = []
    scored_articles = []
    for article in articles:
        text = article["title"] + " " + article.get("summary", "")
        vs = _analyzer.polarity_scores(text)
        compound = vs["compound"]
        scores.append(compound)
        scored_articles.append({
            **article,
            "compound": round(compound, 3),
            "sentiment": "BULLISH" if compound >= 0.15 else ("BEARISH" if compound <= -0.15 else "NEUTRAL"),
        })

    avg_score = sum(scores) / len(scores) if scores else 0.0
    overall = "BULLISH" if avg_score >= 0.15 else ("BEARISH" if avg_score <= -0.15 else "NEUTRAL")

    return {
        "sentiment": overall,
        "score": round(avg_score, 3),
        "articles": scored_articles,
    }
