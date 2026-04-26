# src/data/fetch_weather.py
import os
import requests
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

OPENWEATHER_KEY = os.getenv("OPENWEATHER_API_KEY")

def fetch_weather_data(
    lat: float = 19.0760,   # Mumbai (center of Maharashtra)
    lon: float = 72.8777,
    city_name: str = "Maharashtra"
) -> dict:
    """
    Fetch current weather (wind speed, direction, humidity, temperature)
    Exactly what we need for Cellular Automata fire spread simulation.
    """
    url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "lat": lat,
        "lon": lon,
        "appid": OPENWEATHER_KEY,
        "units": "metric"      # Celsius + m/s for wind
    }

    print(f"🌤️ Fetching weather for {city_name} (lat={lat}, lon={lon}) ...")
    
    response = requests.get(url, params=params, timeout=15)
    
    if response.status_code != 200:
        raise Exception(f"OpenWeather API failed: {response.status_code} - {response.text}")

    data = response.json()

    # Extract only the fields we need for fire simulation
    weather = {
        "fetch_time": datetime.utcnow().isoformat(),
        "city": city_name,
        "latitude": lat,
        "longitude": lon,
        "temperature_c": data["main"]["temp"],
        "humidity_percent": data["main"]["humidity"],
        "wind_speed_ms": data["wind"]["speed"],
        "wind_direction_deg": data.get("wind", {}).get("deg", 0),
        "weather_description": data["weather"][0]["description"],
        "pressure_hpa": data["main"]["pressure"],
        "visibility_m": data.get("visibility", 10000)
    }

    print(f"✅ Weather fetched → Temp: {weather['temperature_c']}°C, "
          f"Wind: {weather['wind_speed_ms']} m/s from {weather['wind_direction_deg']}°")
    
    return weather


if __name__ == "__main__":
    # Test run
    weather_data = fetch_weather_data()
    
    # Save as CSV (one row per fetch)
    df = pd.DataFrame([weather_data])
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"data/raw/weather_{timestamp}.csv"
    df.to_csv(filename, index=False)
    print(f"💾 Saved raw weather data → {filename}")