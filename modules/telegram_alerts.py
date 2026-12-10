
import os
import requests
import streamlit as st


def get_telegram_config():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token:
        token = st.secrets.get("TELEGRAM_BOT_TOKEN", "")

    if not chat_id:
        chat_id = st.secrets.get("TELEGRAM_CHAT_ID", "")

    return token, chat_id


def send_telegram_alert(article, analysis):

    token, chat_id = get_telegram_config()

    if not token or not chat_id:
        return False, "Telegram credentials missing"

    title = article.get("title", "Nueva noticia")
    source = article.get("source", "Fuente desconocida")

    if isinstance(source, dict):
        source = source.get("name", "Fuente desconocida")

    category = article.get("category", "General")

    gold = analysis.get("gold", "Sin datos")
    us100 = analysis.get("us100", "Sin datos")
    us30 = analysis.get("us30", "Sin datos")
    reason = analysis.get("reason", "Sin explicación")
    confidence = analysis.get("confidence", "No disponible")
    importance = analysis.get("importance", "No especificada")

    message = f"""
🟡 GOLD INTELLIGENCE AI
━━━━━━━━━━━━━━━━━━

📰 NUEVA NOTICIA
{title}

📡 Fuente: {source}
📂 Categoría: {category}
⚠️ Importancia: {importance}

━━━━━━━━━━━━━━━━━━
📊 IMPACTO EN EL SESGO

🥇 GOLD: {gold}
📈 US100: {us100}
📉 US30: {us30}

🧠 ANÁLISIS IA
{reason}

🎯 Confianza: {confidence}

━━━━━━━━━━━━━━━━━━
Análisis informativo. No constituye una señal de entrada.
"""

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    try:
        response = requests.post(
            url,
            json={
                "chat_id": chat_id,
                "text": message
            },
            timeout=15
        )

        data = response.json()

        if data.get("ok"):
            return True, "Alert sent"

        return False, data.get("description", "Telegram error")

    except Exception as e:
        return False, str(e)
