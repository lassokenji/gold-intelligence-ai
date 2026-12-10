import os
import requests
import streamlit as st

BASE_URL = "https://api.marketaux.com/v1/news/all"


def get_api_token():
    return (
        os.getenv("MARKETAUX_API_TOKEN")
        or st.secrets.get("MARKETAUX_API_TOKEN", "")
    )


@st.cache_data(ttl=300, show_spinner=False)
def fetch_news(search_term="gold OR Federal Reserve OR inflation", limit=15):
    token = get_api_token()

    if not token:
        return {
            "success": False,
            "error": "Marketaux API token not configured.",
            "articles": []
        }

    params = {
        "api_token": token,
        "search": search_term,
        "language": "en",
        "limit": limit
    }

    try:
        response = requests.get(
            BASE_URL,
            params=params,
            timeout=20
        )

        response.raise_for_status()
        result = response.json()

        articles = []

        for item in result.get("data", []):
            articles.append({
                "uuid": item.get("uuid"),
                "title": item.get("title", "Untitled"),
                "description": (
                    item.get("description")
                    or item.get("snippet")
                    or "No description available."
                ),
                "source": item.get("source", "Unknown"),
                "published_at": item.get("published_at"),
                "url": item.get("url"),
                "entities": item.get("entities", [])
            })

        return {
            "success": True,
            "error": None,
            "articles": articles
        }

    except requests.exceptions.HTTPError as error:
        return {
            "success": False,
            "error": f"Marketaux HTTP error: {error}",
            "articles": []
        }

    except requests.exceptions.RequestException as error:
        return {
            "success": False,
            "error": f"Connection error: {error}",
            "articles": []
        }

    except ValueError:
        return {
            "success": False,
            "error": "Invalid API response.",
            "articles": []
        }