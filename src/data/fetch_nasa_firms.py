# src/data/fetch_nasa_firms.py
import os
import requests
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

NASA_MAP_KEY = os.getenv("NASA_FIRMS_MAP_KEY")

# Pre-defined regions (you can add more anytime)
REGIONS = {
    "india":         "68.0,6.0,97.4,37.0",
    "maharashtra":   "72.0,15.5,80.9,22.1",
    "karnataka":     "74.0,11.5,78.5,18.5",
    "rajasthan":     "69.5,23.0,78.0,30.5",
    "madhya_pradesh":"74.0,21.0,83.0,26.5",
    "california":    "-124.5,32.5,-114.0,42.0",
    "australia":     "113.0,-44.0,154.0,-10.0",
}

def fetch_nasa_firms_data(
    region: str = "maharashtra",   # ← Change this line to any key above
    days: int = 1
) -> pd.DataFrame:
    """
    Fetch live fire data for any region in the world.
    """
    if region not in REGIONS:
        raise ValueError(f"Unknown region '{region}'. Available: {list(REGIONS.keys())}")

    bbox = REGIONS[region]
    source = "VIIRS_SNPP_NRT"

    url = f"https://firms.modaps.eosdis.nasa.gov/api/area/csv/{NASA_MAP_KEY}/{source}/{bbox}/{days}"

    print(f"🌍 Fetching NASA FIRMS fire data for **{region.upper()}** (bbox: {bbox}) ...")
    
    response = requests.get(url, timeout=30)
    
    if response.status_code != 200:
        raise Exception(f"NASA FIRMS API failed: {response.status_code} - {response.text}")

    from io import StringIO
    df = pd.read_csv(StringIO(response.text))

    df["fetch_time"] = datetime.now().isoformat()   # fixed deprecation warning
    df["region"] = region

    print(f"✅ Fetched {len(df)} active fire hotspots in {region}")
    return df


if __name__ == "__main__":
    # Example: change "maharashtra" to "india" or any other key
    fires_df = fetch_nasa_firms_data(region="maharashtra")   # ← CHANGE HERE
    print(fires_df.head())

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"data/raw/fires_nasa_{timestamp}.csv"
    fires_df.to_csv(filename, index=False)
    print(f"💾 Saved → {filename}")