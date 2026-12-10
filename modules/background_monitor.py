
import os
import json
import requests
from pathlib import Path
from google import genai

from modules.news_classifier import classify_news

BASE_URL = "https://api.marketaux.com/v1/news/all"
MODEL = "gemini-3.1-flash-lite"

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
    from modules.news_engine import fetch_news

    result = fetch_news()

    if not result.get("success"):
        raise RuntimeError(
            result.get("error") or "News engine failed"
        )

    if result.get("error"):
        print("News source warning:", result["error"])

    return result.get("articles", [])


def is_relevant_news(article):
    title = article.get("title", "").lower()
    description = article.get("description", "").lower()
    categories = article.get("categories", [])

    text = title + " " + description

    # Excluir noticias deportivas y de entretenimiento
    excluded_keywords = [
        "gold cup", "world cup", "football",
        "soccer", "nfl", "nba", "mlb",
        "tennis", "cricket", "olympics",
        "sports", "match result", "transfer news",
        "celebrity", "entertainment"
    ]

    if any(word in text for word in excluded_keywords):
        return False

    # Categorías financieras relevantes
    relevant_categories = [
        "GOLD & METALS",
        "FED & INTEREST RATES",
        "INFLATION",
        "EMPLOYMENT",
        "USD & TREASURIES",
        "US INDICES",
        "GEOPOLITICS & WAR",
        "TECHNOLOGY & AI",
        "CORPORATE EARNINGS",
        "ENERGY & OIL",
        "GLOBAL ECONOMY & TRADE",
        "CRYPTO & DIGITAL ASSETS"
    ]

    if any(category in relevant_categories for category in categories):
        return True

    # Palabras clave financieras específicas
    keywords = [
        "xauusd", "bullion", "gold prices",
        "federal reserve", "interest rates",
        "inflation", "cpi", "pce",
        "nonfarm payrolls", "unemployment rate",
        "kevin warsh", "jerome powell",
        "fomc", "federal reserve chair",
        "military conflict", "economic sanctions",
        "crude oil", "opec",
        "nvidia earnings", "semiconductor restrictions",
        "nasdaq", "dow jones", "s&p 500",
        "treasury yields", "us dollar",
        "trade tariffs", "recession",
        "bitcoin price"
    ]

    return any(keyword in text for keyword in keywords)

def analyze_article(article):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY missing")

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are a professional financial news analyst specializing in
gold (XAUUSD), US100 and US30.

Analyze the article carefully. Do not exaggerate its market impact.

TITLE: {article.get("title")}
DESCRIPTION: {article.get("description")}
SOURCE: {article.get("source")}
DATE: {article.get("published_at")}
CATEGORIES: {article.get("categories")}

Evaluate these criteria:

1. FACT STATUS:
CONFIRMED_EVENT, DEVELOPING_EVENT, OPINION, SPECULATION or BACKGROUND.

2. IMPORTANCE:
HIGH, MEDIUM or LOW.

3. URGENCY:
IMMEDIATE, NEAR_TERM or LOW.


4. ASSET IMPACT:

Evaluate GOLD, US100 and US30 separately.

For each asset, assess:
- Direct impact from the news.
- Indirect macroeconomic impact.
- Potential short-term market reaction.
- Whether the impact is bullish, bearish or neutral.

IMPORTANT GUIDELINES:

- NVIDIA, AI and semiconductor news can affect US100 through technology-sector expectations, earnings, demand and trade restrictions.
- Oil and energy news can affect inflation expectations, bond yields, the US dollar and interest-rate expectations.
- Higher oil prices may increase inflation concerns, but the final impact depends on the economic context.
- Changes in inflation and interest-rate expectations can affect GOLD, US100 and US30 differently.
- Evaluate GOLD considering real yields, the US dollar, inflation expectations and geopolitical risk.
- Evaluate US100 considering technology stocks, Treasury yields, liquidity and risk appetite.
- Evaluate US30 considering industrial activity, economic growth, interest rates and corporate earnings.

Do not automatically classify relevant news as neutral.
Do not automatically assume a bullish or bearish reaction.
If the direction is genuinely uncertain, use NEUTRAL and explain why.
Never invent a market reaction unsupported by the available information.

5. MARKET REASONING:
Explain the possible transmission mechanism.
Consider whether the information is already known or priced in.
If evidence is insufficient, explicitly say so.


Return valid JSON with exactly these fields:

event,
fact_status,
importance,
urgency,

gold,
us100,
us30,

reason,
bullish_scenario,
bearish_scenario,

confidence,
invalidation.

For each asset (gold, us100, us30), return an object with exactly:
- impact: BULLISH, BEARISH or NEUTRAL
- immediate_impact: HIGH, MEDIUM or LOW
- potential_impact: HIGH, MEDIUM or LOW
- impact_type: DIRECT, INDIRECT or NONE
- reasoning: explain the market transmission mechanism.

IMPORTANT:
A relevant news event can have potential impact without an immediate directional effect.
Do not confuse importance with immediate market impact.
Do not force a bullish or bearish classification when evidence is insufficient.
Use NONE only when there is no meaningful transmission mechanism.

Use Spanish for all explanations.
Do not invent facts.
Do not present hypothetical events as confirmed.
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

━━━━━━━━━━━━━━━━━━
🔎 EVALUACIÓN DE LA NOTICIA

📌 Estado: {analysis.get("fact_status", "N/A")}
⚠️ Importancia: {analysis.get("importance", "N/A")}
⏱️ Urgencia: {analysis.get("urgency", "N/A")}

━━━━━━━━━━━━━━━━━━
📊 IMPACTO EN EL SESGO

🥇 GOLD: {analysis.get("gold", "N/A")}
📈 US100: {analysis.get("us100", "N/A")}
📉 US30: {analysis.get("us30", "N/A")}

━━━━━━━━━━━━━━━━━━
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
    MAX_ALERTS_PER_RUN = 5

    for article in reversed(articles):
        article_id = article.get("uuid") or article.get("url")

        if new_count >= MAX_ALERTS_PER_RUN:
            print("Alert limit reached.")
            break

        if not article_id or article_id in processed:
            continue

        if not is_relevant_news(article):
            processed.add(article_id)
            print("News skipped: low market relevance.")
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
