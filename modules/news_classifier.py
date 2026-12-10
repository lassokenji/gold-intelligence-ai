
CATEGORIES = {
    "GOLD & METALS": [
        "gold", "silver", "bullion", "precious metals",
        "xauusd", "gold prices"
    ],
    "FED & INTEREST RATES": [
        "federal reserve", "fed", "interest rate",
        "rate cut", "rate hike", "powell", "fomc"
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
        "stock market", "wall street", "equities"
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
