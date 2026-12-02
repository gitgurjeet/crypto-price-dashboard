
"""
news.py
-------
Fetches recent crypto news headlines via RSS (no API key needed) and scores
their sentiment using a simple keyword-based approach.
"""

import requests
import xml.etree.ElementTree as ET

RSS_URL = "https://www.coindesk.com/arc/outboundfeeds/rss/"

POSITIVE_WORDS = [
    "surge", "rally", "soar", "gain", "gains", "bullish", "record high",
    "jump", "jumps", "climb", "climbs", "breakout", "recover", "recovery",
    "boost", "positive", "upgrade", "approval", "approved", "adoption",
    "growth", "rise", "rises", "rising", "win", "wins"
]

NEGATIVE_WORDS = [
    "crash", "plunge", "drop", "drops", "slump", "bearish", "sell-off",
    "selloff", "decline", "declines", "tumble", "tumbles", "fall", "falls",
    "falling", "loss", "losses", "fear", "hack", "hacked", "exploit",
    "lawsuit", "ban", "banned", "fraud", "collapse", "warning"
]


def fetch_news(limit=10):
    """Fetch recent headlines from CoinDesk's RSS feed."""
    response = requests.get(RSS_URL, timeout=10)
    response.raise_for_status()
    root = ET.fromstring(response.content)

    items = []
    for item in root.findall(".//item")[:limit]:
        title = item.findtext("title", default="").strip()
        link = item.findtext("link", default="").strip()
        if title:
            items.append({"title": title, "link": link})
    return items
    

def score_headline(title):
    """Simple keyword-based sentiment score for one headline."""
    text = title.lower()
    pos = sum(1 for word in POSITIVE_WORDS if word in text)
    neg = sum(1 for word in NEGATIVE_WORDS if word in text)
    if pos > neg:
        return "Positive"
    elif neg > pos:
        return "Negative"
    return "Neutral"


def get_market_news(limit=10):
    """Fetch headlines and attach a sentiment label, plus an overall summary."""
    try:
        headlines = fetch_news(limit)
    except Exception as e:
        print(f" Could not fetch news: {e}")
        return {"headlines": [], "overall": "Unknown", "counts": {"Positive": 0, "Negative": 0, "Neutral": 0}}

    for h in headlines:
        h["sentiment"] = score_headline(h["title"])

    counts = {"Positive": 0, "Negative": 0, "Neutral": 0}
    for h in headlines:
        counts[h["sentiment"]] += 1

    if counts["Positive"] > counts["Negative"]:
        overall = "Positive"
    elif counts["Negative"] > counts["Positive"]:
        overall = "Negative"
    else:
        overall = "Neutral"

    return {"headlines": headlines, "overall": overall, "counts": counts}