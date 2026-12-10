
import requests
import streamlit as st
import xml.etree.ElementTree as ET
from modules.news_classifier import classify_news

BASE_URL = "https://news.google.com/rss/search"

SEARCH_CATEGORIES = {
    "GOLD & METALS": "gold OR silver OR bullion",
    "FED & INTEREST RATES": "Federal Reserve OR Fed OR interest rates OR Powell",
    "GEOPOLITICS & WAR": "war OR geopolitics OR sanctions",
    "TECHNOLOGY & AI": "NVIDIA OR artificial intelligence OR semiconductors",
    "ENERGY & OIL": "oil OR crude oil OR OPEC OR energy",
    "CRYPTO & DIGITAL ASSETS": "bitcoin OR cryptocurrency OR crypto",
    "GLOBAL ECONOMY & TRADE": "global economy OR tariffs OR recession OR trade",
    "EMPLOYMENT & INFLATION": "inflation OR employment OR payrolls OR unemployment"
}


@st.cache_data(ttl=300, show_spinner=False)
def fetch_news(search_term=None, limit=15):

    articles_by_id = {}
    errors = []

    for category, query in SEARCH_CATEGORIES.items():

        params = {
            "q": f"{query} when:1d",
            "hl": "en-US",
            "gl": "US",
            "ceid": "US:en"
        }

        try:
            response = requests.get(
                BASE_URL,
                params=params,
                timeout=20,
                headers={"User-Agent": "Mozilla/5.0"}
            )

            response.raise_for_status()

            root = ET.fromstring(response.content)

            for item in root.findall(".//item")[:limit]:

                title = item.findtext("title", "Untitled")
                link = item.findtext("link", "")
                description = item.findtext("description", "")

                article_id = link or title

                if article_id in articles_by_id:
                    continue

                article = {
                    "uuid": article_id,
                    "title": title,
                    "description": description,
                    "source": (
                        item.findtext("source")
                        or "Google News"
                    ),
                    "published_at": item.findtext("pubDate"),
                    "url": link,
                    "entities": []
                }

                article["categories"] = classify_news(article)

                articles_by_id[article_id] = article

        except Exception as error:
            errors.append(f"{category}: {error}")

    articles = list(articles_by_id.values())

    return {
        "success": True,
        "error": "; ".join(errors) if errors else None,
        "articles": articles
    }
