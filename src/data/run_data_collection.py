# src/data/run_data_collection.py
import os
from datetime import datetime
from dotenv import load_dotenv

# Import our two fetchers
from fetch_nasa_firms import fetch_nasa_firms_data
from fetch_weather import fetch_weather_data

load_dotenv()

def run_full_data_collection(
    region: str = "maharashtra",        # Change to "india" or any region
    weather_lat: float = 19.0760,       # Mumbai center (you can change)
    weather_lon: float = 72.8777
):
    """
    Runs BOTH live data sources together - exactly as per your synopsis report.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    print(f"\n🚀 Starting Full Live Data Collection - {timestamp}")
    print("=" * 60)

    # 1. Fetch NASA FIRMS live fire data
    try:
        fires_df = fetch_nasa_firms_data(region=region, days=1)
        fires_file = f"data/raw/fires_nasa_{region}_{timestamp}.csv"
        fires_df.to_csv(fires_file, index=False)
        print(f"✅ NASA Fires → {len(fires_df)} hotspots saved to {fires_file}")
    except Exception as e:
        print(f"❌ NASA fetch failed: {e}")

    # 2. Fetch OpenWeather live data
    try:
        weather_dict = fetch_weather_data(lat=weather_lat, lon=weather_lon, city_name=region.capitalize())
        weather_file = f"data/raw/weather_{region}_{timestamp}.csv"
        
        import pandas as pd
        df_weather = pd.DataFrame([weather_dict])
        df_weather.to_csv(weather_file, index=False)
        
        print(f"✅ Weather → Temp: {weather_dict['temperature_c']}°C, "
              f"Wind: {weather_dict['wind_speed_ms']} m/s saved to {weather_file}")
    except Exception as e:
        print(f"❌ Weather fetch failed: {e}")

    print("\n🎉 Full live data collection completed!")
    print(f"📁 All raw files saved in → data/raw/")
    print("=" * 60)


if __name__ == "__main__":
    # You can change region here ↓
    run_full_data_collection(region="maharashtra")
    # run_full_data_collection(region="india")