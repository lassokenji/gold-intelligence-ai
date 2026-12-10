
CATEGORIES = {
    "GOLD & METALS": [
        "gold", "silver", "bullion", "precious metals",
        "xauusd", "gold prices", "platinum", "copper"
    ],

    "FED & INTEREST RATES": [
        "federal reserve", "fed", "interest rate",
        "rate cut", "rate hike", "powell", "fomc",
        "central bank", "monetary policy"
    ],

    "INFLATION": [
        "inflation", "cpi", "pce", "consumer prices",
        "producer prices"
    ],

    "EMPLOYMENT": [
        "nonfarm payroll", "nfp", "unemployment",
        "jobless claims", "employment", "labor market"
    ],

    "USD & TREASURIES": [
        "us dollar", "dxy", "treasury yields",
        "bond yields", "10-year yield", "dollar"
    ],

    "US INDICES": [
        "nasdaq", "dow jones", "s&p 500",
        "stock market", "wall street", "equities",
        "russell 2000"
    ],

    "GEOPOLITICS & WAR": [
        "war", "military conflict", "geopolitical",
        "invasion", "missile", "military strike",
        "sanctions", "ceasefire", "nato",
        "ukraine", "russia", "middle east",
        "iran", "israel", "china taiwan"
    ],

    "TECHNOLOGY & AI": [
        "nvidia", "artificial intelligence", "openai",
        "semiconductors", "chips", "microchips",
        "technology stocks", "ai industry",
        "data center", "machine learning"
    ],

    "CORPORATE EARNINGS": [
        "quarterly earnings", "earnings report",
        "revenue", "profit", "guidance",
        "quarterly results", "ipo", "stock buyback"
    ],

    "ENERGY & OIL": [
        "crude oil", "brent", "wti", "opec",
        "oil prices", "natural gas", "energy crisis",
        "oil production", "energy markets"
    ],

    "GLOBAL ECONOMY & TRADE": [
        "global economy", "recession", "gdp",
        "trade war", "tariffs", "trade agreement",
        "economic crisis", "china economy",
        "european economy", "supply chain"
    ],

    "CRYPTO & DIGITAL ASSETS": [
        "bitcoin", "btc", "ethereum", "crypto",
        "cryptocurrency", "digital assets"
    ]
}


def classify_news(article):
    title = article.get("title", "") or ""
    description = article.get("description", "") or ""

    text = f"{title} {description}".lower()

    matches = []

    for category, keywords in CATEGORIES.items():
        if any(keyword in text for keyword in keywords):
            matches.append(category)

    if not matches:
        matches.append("GENERAL MACRO")

    return matches


def classify_articles(articles):
    classified = []

    for article in articles:
        item = article.copy()
        item["categories"] = classify_news(article)
        classified.append(item)

    return classified
