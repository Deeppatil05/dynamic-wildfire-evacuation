# main.py
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Read the API keys
NASA_KEY = os.getenv("NASA_FIRMS_MAP_KEY")
WEATHER_KEY = os.getenv("OPENWEATHER_API_KEY")

if not NASA_KEY or not WEATHER_KEY:
    raise ValueError("❌ Missing API keys in .env file! Please add them.")

print("✅ Environment loaded successfully!") 
print(f"NASA FIRMS key (first 10 chars): {NASA_KEY[:10]}...")
print(f"OpenWeather key (first 10 chars): {WEATHER_KEY[:10]}...")
print("\n🚀 Project setup complete. Ready for Phase 1 (Data Collection).")