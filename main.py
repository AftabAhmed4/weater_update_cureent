import streamlit as st
import requests
from datetime import datetime, timedelta
from typing import Tuple, Optional

# ---------------- Weather Map ----------------
WEATHER_MAP = {
    0: "Clear sky 🌞", 1: "Mainly clear 🌤️", 2: "Partly cloudy ⛅", 3: "Overcast ☁️",
    45: "Fog 🌫️", 48: "Depositing rime fog 🌫️",
    51: "Drizzle: Light 🌦️", 53: "Drizzle: Moderate 🌦️", 55: "Drizzle: Dense 🌧️",
    61: "Rain: Slight 🌧️", 63: "Rain: Moderate 🌧️", 65: "Rain: Heavy 🌧️",
    71: "Snow: Slight ❄️", 73: "Snow: Moderate ❄️", 75: "Snow: Heavy ❄️",
    80: "Rain showers: Slight 🌦️", 81: "Rain showers: Moderate 🌦️", 82: "Rain showers: Violent 🌧️",
    95: "Thunderstorm 🌩️", 96: "Thunderstorm with hail ⛈️", 99: "Thunderstorm with heavy hail ⛈️"
}

# ---------------- Day Period ----------------
def get_day_period(hour: int) -> str:
    if 5 <= hour < 12: return "Morning 🌅"
    elif 12 <= hour < 17: return "Afternoon 🌞"
    elif 17 <= hour < 20: return "Evening 🌇"
    else: return "Night 🌙"

# ---------------- Weather Fetch ----------------
def get_weather(city: str, hours_ahead: int = 3) -> Tuple[Optional[str], str]:
    try:
        geo_res = requests.get(
            f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1"
        ).json()
        if not geo_res.get("results"):
            return None, f"❌ City '{city}' not found."
        city_data = geo_res["results"][0]
        lat, lon = city_data["latitude"], city_data["longitude"]
        country = city_data.get("country", "Unknown")
        tz = city_data.get("timezone", "UTC")
        url = (
            f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
            f"&current_weather=true&hourly=temperature_2m,weathercode&timezone={tz}"
        )
        data = requests.get(url).json()
        cur = data.get("current_weather", {})
        now = datetime.fromisoformat(cur["time"])
        condition_now = WEATHER_MAP.get(cur["weathercode"], "Unknown 🌤️")
        current_text = (
            f"📍 {city}, {country}\n"
            f"Condition: {condition_now}\n"
            f"Temperature: {cur['temperature']}°C\n"
            f"Wind: {cur['windspeed']} km/h\n"
            f"Local Time: {now.strftime('%I:%M %p')} ({get_day_period(now.hour)})"
        )
        hourly_times = [datetime.fromisoformat(t) for t in data["hourly"]["time"]]
        target_time = now + timedelta(hours=hours_ahead)
        idx = min(range(len(hourly_times)), key=lambda i: abs(hourly_times[i] - target_time))
        temp_future = data["hourly"]["temperature_2m"][idx]
        code_future = data["hourly"]["weathercode"][idx]
        cond_future = WEATHER_MAP.get(code_future, "Unknown 🌤️")
        time_future = hourly_times[idx].strftime("%I:%M %p")
        future_text = (
            f"⏳ Forecast after {hours_ahead} hours ({time_future}):\n"
            f"Condition: {cond_future}\n"
            f"Temperature: {temp_future}°C"
        )
        return current_text, future_text
    except Exception as e:
        return None, f"❌ Error fetching weather: {e}"

# ---------------- Streamlit UI ----------------
st.set_page_config(page_title="Weather App 🌤️", page_icon="🌤️", layout="centered")
st.title("🌤️ Global Weather App")
st.markdown("Check current weather and forecast anywhere in the world 🌎")

# Input Section
with st.container():
    city = st.text_input("Enter City (e.g., 'New York, USA'):", placeholder="City, Country")
    hours = st.slider("Select hours ahead for forecast:", 1, 24, 3)

# Weather Display
if city.strip():
    current_weather, forecast = get_weather(city.strip(), hours)
    if current_weather:
        # Professional card style
        st.markdown(
            f"""
            <div style="padding:20px; border-radius:15px; background: #f0f4f8; box-shadow: 2px 2px 10px #ccc;">
                <h3>🌟 Current Weather</h3>
                <pre style="font-size:16px;">{current_weather}</pre>
            </div>
            """, unsafe_allow_html=True
        )
        st.markdown(
            f"""
            <div style="padding:20px; border-radius:15px; background: #e8f0fe; box-shadow: 2px 2px 10px #ccc; margin-top:20px;">
                <h3>⏳ Forecast After {hours} Hours</h3>
                <pre style="font-size:16px;">{forecast}</pre>
            </div>
            """, unsafe_allow_html=True
        )
    else:
        st.error(forecast)
else:
    st.info("⚠️ Please enter a valid city name (e.g., 'London, karachi , New York ,United State').")


#======================python -m streamlit run main.py================