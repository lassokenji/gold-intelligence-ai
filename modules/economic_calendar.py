
import requests
import streamlit as st

from datetime import datetime
from zoneinfo import ZoneInfo


API_URL = "https://showmytrades.com/api/public/calendar/v1"


@st.cache_data(ttl=900)
def fetch_economic_calendar():

    try:
        response = requests.get(
            API_URL,
            params={
                "currency": "USD",
                "impact": "high,medium",
                "days": 7,
                "format": "json"
            },
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        events = []

        for item in data.get("events", []):

            utc_time = datetime.fromisoformat(
                item["time"].replace("Z", "+00:00")
            )

            panama_time = utc_time.astimezone(
                ZoneInfo("America/Panama")
            )

            events.append({
                "event": item.get("title", "Unknown event"),
                "date": panama_time.strftime("%d/%m/%Y"),
                "time": panama_time.strftime("%I:%M %p"),
                "currency": item.get("currency", "USD"),
                "impact": item.get("impact", "unknown").upper(),
                "actual": item.get("actual") or "Pending",
                "forecast": item.get("forecast") or "N/A",
                "previous": item.get("previous") or "N/A",
                "status": item.get("status", "scheduled")
            })

        return {
            "success": True,
            "events": events,
            "error": None
        }

    except Exception as e:

        return {
            "success": False,
            "events": [],
            "error": str(e)
        }
