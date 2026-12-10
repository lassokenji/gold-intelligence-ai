
import os
import json
import streamlit as st
from google import genai

@st.cache_data(ttl=3600)
def analyze_news(article):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        try:
            api_key = st.secrets["GEMINI_API_KEY"]
        except Exception:
            return {"error": "GEMINI_API_KEY not found"}

    try:
        client = genai.Client(api_key=api_key)

        prompt = f"""
You are a financial news analyst specializing in gold (XAUUSD),
US100 and US30.

Analyze this news article and explain its possible market impact.

TITLE: {article.get("title", "")}
DESCRIPTION: {article.get("description", "")}
SOURCE: {article.get("source", "")}
DATE: {article.get("published_at", "")}
CATEGORIES: {article.get("categories", [])}

Return a JSON object with exactly these fields:
- event: short name of the event
- importance: HIGH, MEDIUM or LOW
- gold: possible impact on XAUUSD
- us100: possible impact on US100
- us30: possible impact on US30
- reason: explanation of the possible impact
- bullish_scenario: possible bullish scenario
- bearish_scenario: possible bearish scenario
- confidence: HIGH, MEDIUM or LOW
- invalidation: what information or market behavior could invalidate the analysis

Use Spanish for all explanations.
Do not invent facts that are not in the article.
If the impact is uncertain, say so.
Do not give direct buy or sell instructions.
"""

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "temperature": 0.2
            }
        )

        result = json.loads(response.text)
        result["error"] = None
        return result

    except Exception as e:
        return {"error": str(e)}
