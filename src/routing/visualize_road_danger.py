# src/routing/visualize_road_danger.py
import geopandas as gpd
import matplotlib.pyplot as plt
import glob
import os
from datetime import datetime

def visualize_road_danger():
    """Beautiful colored road danger map (Green = Safe, Red = Dangerous)"""
    
    print("🗺️ Creating beautiful road danger visualization...")

    # Load latest roads with danger scores
    road_file = max(glob.glob("data/processed/roads_with_danger_pune_*.geojson"), 
                    key=os.path.getctime)
    
    roads = gpd.read_file(road_file)
    print(f"📥 Loaded {len(roads)} roads with danger scores")

    # Create figure
    fig, ax = plt.subplots(figsize=(14, 10), facecolor='black')
    ax.set_facecolor('black')

    # Plot roads colored by danger score
    roads.plot(
        column='danger_score',
        cmap='RdYlGn_r',           # Red (high) → Yellow → Green (safe)
        linewidth=0.8,
        alpha=0.9,
        ax=ax,
        legend=True,
        legend_kwds={
            'label': 'Danger Score (0 = Safe → 1 = Very Dangerous)',
            'orientation': 'horizontal',
            'shrink': 0.6,
            'pad': 0.05
        }
    )

    # Title and styling
    plt.title(f'🔥 ROAD DANGER MAP - PUNE\n'
              f'Predicted Wildfire Risk on Real Roads\n'
              f'{datetime.now().strftime("%d %B %Y, %H:%M")}', 
              color='white', fontsize=18, fontweight='bold', pad=20)

    ax.set_xlabel('Longitude', color='lightgray')
    ax.set_ylabel('Latitude', color='lightgray')
    ax.tick_params(colors='lightgray')

    # Remove axis spines for clean look
    for spine in ax.spines.values():
        spine.set_visible(False)

    plt.tight_layout()
    plt.show()

    # Save high-quality version
    save_path = f"data/processed/road_danger_map_pune_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    plt.savefig(save_path, dpi=400, facecolor='black', bbox_inches='tight')
    print(f"💾 Beautiful map saved → {save_path}")
    print("✅ Visualization complete!")

if __name__ == "__main__":
    visualize_road_danger()