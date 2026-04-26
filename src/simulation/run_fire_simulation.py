# src/simulation/run_fire_simulation.py
import os
import glob
import pandas as pd
import numpy as np
from datetime import datetime
from cellular_automata import WildfireCellularAutomata

def get_latest_file(pattern: str):
    """Find the most recent CSV file matching the pattern"""
    files = glob.glob(pattern)
    if not files:
        return None
    return max(files, key=os.path.getctime)

def run_fire_spread_simulation(region: str = "maharashtra"):
    """
    Full pipeline: Live data → Cellular Automata → 1-hour fire spread prediction
    """
    print(f"\n🔥 Starting Fire Spread Simulation for {region.upper()}")
    print("=" * 70)

    # 1. Load latest fire data
    fire_pattern = f"data/raw/fires_nasa_{region}_*.csv"
    latest_fire_file = get_latest_file(fire_pattern)
    
    if not latest_fire_file:
        print("❌ No fire data found. Run data collection first!")
        return

    fires_df = pd.read_csv(latest_fire_file)
    print(f"📥 Loaded {len(fires_df)} fire hotspots from {latest_fire_file}")

    # 2. Load latest weather data
    weather_pattern = f"data/raw/weather_{region}_*.csv"
    latest_weather_file = get_latest_file(weather_pattern)
    
    if not latest_weather_file:
        print("❌ No weather data found. Run data collection first!")
        return

    weather_df = pd.read_csv(latest_weather_file)
    weather = weather_df.iloc[0].to_dict()
    print(f"🌤️ Loaded weather: {weather['temperature_c']}°C, Wind {weather['wind_speed_ms']} m/s")

    # 3. Initialize Cellular Automata
    ca = WildfireCellularAutomata(grid_size=120)   # slightly higher resolution

    # 4. Load initial fires
    bbox = (72.0, 15.5, 80.9, 22.1) if region == "maharashtra" else (68.0, 6.0, 97.4, 37.0)
    ca.load_initial_fires(fires_df, bbox=bbox)

    # 5. Set weather conditions (used in future spread rules)
    ca.set_weather_conditions(
        wind_speed_ms=weather.get('wind_speed_ms', 3.0),
        wind_direction_deg=weather.get('wind_direction_deg', 270),
        humidity_percent=weather.get('humidity_percent', 40)
    )

    # 6. Run 4-step simulation (1 hour)
    danger_grid = ca.run_simulation(steps=4)

    # 7. Save prediction
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    np.save(f"data/processed/danger_grid_{region}_{timestamp}.npy", danger_grid)
    
    # Simple summary
    burning_cells = (danger_grid > 0.3).sum()
    total_cells = danger_grid.size
    print(f"\n📊 Prediction Summary:")
    print(f"   Burning / High-risk cells: {burning_cells} / {total_cells} "
          f"({burning_cells/total_cells*100:.1f}%)")
    print(f"💾 Danger grid saved → data/processed/danger_grid_{region}_{timestamp}.npy")
    print("✅ 1-hour fire spread prediction completed!")

    return danger_grid


if __name__ == "__main__":
    # Change region if you want
    run_fire_spread_simulation(region="maharashtra")
    # run_fire_spread_simulation(region="india")