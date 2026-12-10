import streamlit as st
import pandas as pd
from modules.news_engine import fetch_news
from modules.news_classifier import classify_articles
from datetime import datetime
from modules.ai_analyzer import analyze_news
from modules.economic_calendar import fetch_economic_calendar

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="GOLD INTELLIGENCE AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------
# DESIGN SYSTEM
# --------------------------------

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: #0B1018;
        color: #E8EDF5;
    }

    [data-testid="stSidebar"] {
        background: #101722;
        border-right: 1px solid #202C3A;
    }

    .brand {
        font-size: 22px;
        font-weight: 800;
        letter-spacing: -1px;
        color: #E8EDF5;
    }

    .gold { color: #D6AD60; }

    .muted {
        color: #8491A3;
        font-size: 12px;
    }

    .panel {
        background: #121B27;
        border: 1px solid #253244;
        border-radius: 12px;
        padding: 18px;
        margin-bottom: 12px;
    }

    .market-name {
        color: #91A0B4;
        font-size: 12px;
        font-weight: 600;
    }

    .market-symbol {
        font-size: 23px;
        font-weight: 800;
        margin: 5px 0 12px 0;
    }

    .bull {
        color: #35C98A;
        font-weight: 700;
    }

    .bear {
        color: #F16F75;
        font-weight: 700;
    }

    .neutral {
        color: #E3B85C;
        font-weight: 700;
    }

    .headline {
        color: #F0F3F8;
        font-weight: 700;
        font-size: 15px;
    }

    div[data-testid="stMetric"] {
        background: #121B27;
        border: 1px solid #253244;
        padding: 14px;
        border-radius: 10px;
    }

    div[data-testid="stMetricLabel"] {
        color: #91A0B4;
    }

    .stTabs [data-baseweb="tab"] {
        color: #AEB9C7;
    }

    hr {
        border-color: #253244;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------
# SAMPLE DATA
# --------------------------------

markets = [
    {"name": "GOLD", "symbol": "XAUUSD",
     "bias": "BULLISH", "confidence": "72%",
     "reason": "Illustrative USD weakness scenario."},

    {"name": "NASDAQ", "symbol": "US100",
     "bias": "BEARISH", "confidence": "64%",
     "reason": "Illustrative higher-yield scenario."},

    {"name": "DOW JONES", "symbol": "US30",
     "bias": "NEUTRAL", "confidence": "51%",
     "reason": "Illustrative mixed macro signals."}
]

news = [
    {
        "time": "08:30",
        "title": "US CPI inflation release",
        "impact": "HIGH",
        "description": "Example release for dashboard testing.",
        "bias": "Potentially bearish for gold if inflation "
                "raises rate expectations and supports USD."
    },
    {
        "time": "10:00",
        "title": "US ISM Manufacturing PMI",
        "impact": "MEDIUM",
        "description": "Example economic headline.",
        "bias": "Market reaction depends on actual versus "
                "forecast and the details of the report."
    }
]

calendar = pd.DataFrame([
    ["08:30", "US CPI", "3.1%", "3.4%", "HIGH"],
    ["10:00", "ISM Manufacturing PMI", "49.5", "50.2", "MEDIUM"],
    ["14:00", "FOMC Meeting Minutes", "—", "—", "HIGH"]
], columns=["TIME", "EVENT", "FORECAST", "ACTUAL", "IMPACT"])

def render_live_news():
    st.markdown("### Live Financial News")

    col1, col2 = st.columns([3, 1])

    with col1:
        st.caption("SOURCE: MARKETAUX")

    with col2:
        if st.button("↻ Refresh news", use_container_width=True, key="live_news_refresh_unique"):
            fetch_news.clear()

    with st.spinner("Fetching financial headlines..."):
        result = fetch_news()
    
    if result["success"]:
        result["articles"] = classify_articles(result["articles"])

    if not result["success"]:
        st.error(result["error"])
        return

    articles = result["articles"]

    st.caption(f"{len(articles)} articles retrieved")

    if not articles:
        st.info("No matching articles found.")
        return

    if "telegram_seen_articles" not in st.session_state:
        st.session_state.telegram_seen_articles = {
            item.get("uuid") or item.get("url") or item.get("title")
            for item in articles
    }
    
    for article in articles:
        with st.container(border=True):
            st.markdown(f"**{article['title']}**")
            
            categories = article.get("categories", [])
            st.caption(" | ".join(categories))
            
            analysis = analyze_news(article)

            article_id = article.get("uuid") or article.get("url") or article.get("title")
            
            if article_id and article_id not in st.session_state.telegram_seen_articles:
                if not analysis.get("error"):
                    from modules.telegram_alerts import send_telegram_alert

                    sent, message = send_telegram_alert(article, analysis)

                    if sent:
                        st.session_state.telegram_seen_articles.add(article_id)
                        st.toast("Nueva alerta enviada a Telegram", icon="📩")
            
            with st.expander("AI MARKET ANALYSIS"):
                if analysis.get("error"):
                    st.error("AI analysis failed.")
                    st.caption(analysis["error"])
                
                else:
                    st.write("**Event:**", analysis.get("event", "N/A"))
                    st.write("**Importance:**", analysis.get("importance", "N/A"))
                    
                    st.divider()
                    st.write("**XAUUSD:**", analysis.get("gold", "N/A"))
                    st.write("**US100:**", analysis.get("us100", "N/A"))
                    st.write("**US30:**", analysis.get("us30", "N/A"))
                    
                    st.write("**Market reasoning:**", analysis.get("reason", "N/A"))
                    
                    st.divider()
                    
                    st.write("**Bullish scenario:**", analysis.get("bullish_scenario", "N/A"))
                    st.write("**Bearish scenario:**", analysis.get("bearish_scenario", "N/A"))
                    st.write("**Confidence:**", analysis.get("confidence", "LOW"))
                    st.write("**Invalidation:**", analysis.get("invalidation", "N/A"))


            st.caption(
                f"{article['source']} · "
                f"{article['published_at'] or 'Date unavailable'}"
            )
            
            st.write(article["description"])

            url = article.get("url")
            
            if url and url.startswith(("https://", "http://")):
                st.link_button(
                    "Read original article ↗",
                    url
                )

# --------------------------------
# SIDEBAR
# --------------------------------

with st.sidebar:
    st.markdown(
        '<div class="brand">GOLD <span class="gold">INTELLIGENCE</span></div>',
        unsafe_allow_html=True
    )
    st.caption("MACROECONOMIC TERMINAL")
    st.divider()

    page = st.radio(
        "NAVIGATION",
        ["Overview", "Live News", "Economic Calendar", "AI Analysis"]
    )

    st.divider()
    st.markdown("**MONITORED MARKETS**")
    st.caption("XAUUSD · US100 · US30")

    st.divider()
    st.markdown(
        '<span class="muted">SYSTEM STATUS</span>',
        unsafe_allow_html=True
    )
    st.markdown("🟢 Interface operational")
    st.markdown("🟡 Demo data only")

# --------------------------------
# HEADER
# --------------------------------

st.markdown(
    '<div class="brand">GOLD <span class="gold">INTELLIGENCE AI</span></div>',
    unsafe_allow_html=True
)

st.markdown(
    '<span class="muted">MARKET INTELLIGENCE & MACRO ANALYTICS</span>',
    unsafe_allow_html=True
)

st.write("")

st.info(
    "LIVE NEWS CONNECTED Marketaux"
    " | Market bias and economic calendar are still in DEMO mode."
)

# --------------------------------
# OVERVIEW
# --------------------------------

if page == "Overview":

    st.markdown("### Market Overview")

    cols = st.columns(3)

    for col, market in zip(cols, markets):
        with col:
            bias_class = (
                "bull" if market["bias"] == "BULLISH"
                else "bear" if market["bias"] == "BEARISH"
                else "neutral"
            )

            st.markdown(f"""
            <div class="panel">
                <div class="market-name">{market['name']}</div>
                <div class="market-symbol">{market['symbol']}</div>
                <div class="{bias_class}">{market['bias']}</div>
                <div class="muted">
                    Illustrative confidence: {market['confidence']}
                </div>
                <hr>
                <div class="muted">{market['reason']}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("### Upcoming Economic Events")
    st.dataframe(calendar, use_container_width=True, hide_index=True)

# --------------------------------
# LIVE NEWS
# --------------------------------

elif page == "Live News":

   render_live_news()

# --------------------------------
# ECONOMIC CALENDAR
# --------------------------------


elif page == "Economic Calendar":
    st.subheader("US Economic Calendar")
    st.caption("Live economic events · Panama time (UTC-5)")

    if st.button("Refresh calendar"):
        st.cache_data.clear()

    result = fetch_economic_calendar()

    if result["success"]:
        events = result["events"]

        if events:
            for event in events:
                with st.container(border=True):
                    st.markdown(f"### {event['event']}")

                    st.caption(
                        f"{event['date']} · {event['time']} · "
                        f"{event['currency']}"
                    )

                    st.write("Impact:", event["impact"])
                    st.write("Actual:", event["actual"])
                    st.write("Forecast:", event["forecast"])
                    st.write("Previous:", event["previous"])
        else:
            st.info("No economic events found for the selected period.")

    else:
        st.error("Economic calendar connection failed.")
        st.caption(result["error"])

# --------------------------------
# AI ANALYSIS
# --------------------------------

elif page == "AI Analysis":

    st.markdown("### AI Market Analysis")

    selected = st.selectbox(
        "Select market",
        ["XAUUSD", "US100", "US30"]
    )

    market = next(
        m for m in markets if m["symbol"] == selected
    )

    st.markdown(f"#### {selected}")

    st.metric(
        "Illustrative macro bias",
        market["bias"],
        market["confidence"]
    )

    st.write(market["reason"])

    st.info(
        "The AI engine is not connected yet. "
        "Real news interpretation will be implemented "
        "after connecting verified data sources."
    )

# --------------------------------
# FOOTER
# --------------------------------

st.divider()

st.caption(
    "GOLD INTELLIGENCE AI · Development build · "
    f"{datetime.now().strftime('%Y-%m-%d %H:%M')}"
)

st.caption(
    "For informational purposes only. "
    "Not a financial recommendation."
)