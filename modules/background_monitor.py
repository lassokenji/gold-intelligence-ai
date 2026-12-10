
import os
import json
import requests
from pathlib import Path
from google import genai

from modules.news_classifier import classify_news

BASE_URL = "https://api.marketaux.com/v1/news/all"
MODEL = "gemini-3.5-flash-lite"

ROOT = Path(__file__).resolve().parent.parent
STATE_FILE = ROOT / "data" / "processed_news.json"


def load_processed():
    if not STATE_FILE.exists():
        return None

    try:
        return set(json.loads(STATE_FILE.read_text()))
    except Exception:
        return set()


def save_processed(processed):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(
        json.dumps(sorted(processed), indent=2)
    )


def get_news():
    token = os.getenv("MARKETAUX_API_TOKEN")

    if not token:
        raise RuntimeError("MARKETAUX_API_TOKEN missing")

    params = {
        "api_token": token,
        "search": "NVIDIA OR war OR bitcoin OR oil OR economy OR gold OR Federal Reserve OR inflation OR tariffs OR recession OR geopolitics OR artificial intelligence OR energy",
        "language": "en",
        "limit": 15
    }

    response = requests.get(
        BASE_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    articles = []

    for item in response.json().get("data", []):
        article = {
            "uuid": item.get("uuid"),
            "title": item.get("title", "Untitled"),
            "description": (
                item.get("description")
                or item.get("snippet")
                or ""
            ),
            "source": item.get("source", "Unknown"),
            "published_at": item.get("published_at"),
            "url": item.get("url")
        }

        article["categories"] = classify_news(article)
        articles.append(article)

    return articles


def analyze_article(article):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY missing")

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are a financial news analyst specializing in
gold (XAUUSD), US100 and US30.

Analyze this article and explain its possible
market impact.

TITLE: {article.get("title")}
DESCRIPTION: {article.get("description")}
SOURCE: {article.get("source")}
DATE: {article.get("published_at")}
CATEGORIES: {article.get("categories")}

Return JSON with exactly these fields:
event, importance, gold, us100, us30, reason,
bullish_scenario, bearish_scenario, confidence,
invalidation.

Use Spanish for all explanations.
Do not invent facts.
If impact is uncertain, say so.
Do not give direct buy or sell instructions.
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "temperature": 0.2
        }
    )

    return json.loads(response.text)


def send_alert(article, analysis):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        raise RuntimeError("Telegram credentials missing")

    message = f"""
🟡 GOLD INTELLIGENCE AI
━━━━━━━━━━━━━━━━━━

📰 NUEVA NOTICIA
{article.get("title")}

📡 Fuente: {article.get("source")}
📂 Categorías: {", ".join(article.get("categories", []))}
⚠️ Importancia: {analysis.get("importance", "N/A")}

━━━━━━━━━━━━━━━━━━
📊 IMPACTO EN EL SESGO

🥇 GOLD: {analysis.get("gold", "N/A")}
📈 US100: {analysis.get("us100", "N/A")}
📉 US30: {analysis.get("us30", "N/A")}

🧠 ANÁLISIS IA
{analysis.get("reason", "N/A")}

📈 Escenario alcista:
{analysis.get("bullish_scenario", "N/A")}

📉 Escenario bajista:
{analysis.get("bearish_scenario", "N/A")}

🎯 Confianza: {analysis.get("confidence", "N/A")}

⚠️ Invalidación:
{analysis.get("invalidation", "N/A")}

🔗 {article.get("url", "")}

Análisis informativo. No es una señal de entrada.
"""

    response = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={
            "chat_id": chat_id,
            "text": message[:4000]
        },
        timeout=30
    )

    response.raise_for_status()

    if not response.json().get("ok"):
        raise RuntimeError("Telegram rejected the message")


def main():
    print("GOLD INTELLIGENCE AI - Background Monitor")

    processed = load_processed()
    articles = get_news()

    # First execution: register existing news without
    # sending a notification for every old article.
    if processed is None:
        processed = {
            article.get("uuid") or article.get("url")
            for article in articles
            if article.get("uuid") or article.get("url")
        }

        save_processed(processed)
        print("Initial news registry created.")
        return

    new_count = 0

    for article in reversed(articles):
        article_id = article.get("uuid") or article.get("url")

        if not article_id or article_id in processed:
            continue

        try:
            print("Analyzing:", article.get("title"))

            analysis = analyze_article(article)

            send_alert(article, analysis)

            processed.add(article_id)
            new_count += 1

            print("Telegram alert sent.")

        except Exception as error:
            print("Article failed:", error)

    save_processed(processed)

    print("New alerts sent:", new_count)


if __name__ == "__main__":
    main()
