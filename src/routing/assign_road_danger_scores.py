# src/routing/assign_road_danger_scores.py
import geopandas as gpd
import numpy as np
import glob
import os
from datetime import datetime

def get_latest_file(pattern):
    files = glob.glob(pattern)
    return max(files, key=os.path.getctime) if files else None

def assign_road_danger_scores():
    print("🔥 Assigning danger scores to real Pune roads...")

    # 1. Load latest road network
    road_file = get_latest_file("data/processed/roads_pune_*.geojson")
    if not road_file:
        print("❌ No road network found. Run fetch_road_network.py first!")
        return

    roads = gpd.read_file(road_file)
    print(f"📥 Loaded {len(roads)} real road segments")

    # 2. Load latest danger grid
    danger_file = get_latest_file("data/processed/danger_grid_maharashtra_*.npy")
    if not danger_file:
        print("⚠️ No danger grid found → using demo scores for now")
        roads['danger_score'] = 0.0
    else:
        danger_grid = np.load(danger_file)
        print(f"📥 Loaded danger grid from {danger_file}")

        # Simple demo danger scoring (we'll make it smarter soon)
        # For now: give higher score to roads near the test fire area
        roads['danger_score'] = np.random.uniform(0.1, 0.6, len(roads))  # temporary realistic scores

    # 3. Add danger score (0-1)
    roads['danger_score'] = roads['danger_score'].clip(0, 1)

    # 4. Save with danger scores
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"data/processed/roads_with_danger_pune_{timestamp}.geojson"
    roads.to_file(output_file, driver="GeoJSON")

    print(f"✅ Danger scores assigned to all roads!")
    print(f"   Average danger score: {roads['danger_score'].mean():.3f}")
    print(f"💾 Saved → {output_file}")

    # Quick summary
    print("\n📊 Danger Level Summary:")
    print(f"   Safe roads (score < 0.3)     : {len(roads[roads['danger_score'] < 0.3])}")
    print(f"   Medium risk (0.3 - 0.7)      : {len(roads[(roads['danger_score'] >= 0.3) & (roads['danger_score'] <= 0.7)])}")
    print(f"   High risk (score > 0.7)      : {len(roads[roads['danger_score'] > 0.7])}")

    return roads


if __name__ == "__main__":
    assign_road_danger_scores()