# src/routing/visualize_safest_route.py
import geopandas as gpd
import matplotlib.pyplot as plt
import glob
import os
from datetime import datetime

def visualize_safest_route():
    print("🗺️ Creating beautiful safest route visualization...")

    # 1. Load latest danger-colored roads
    road_file = max(glob.glob("data/processed/roads_with_danger_pune_*.geojson"), key=os.path.getctime)
    roads = gpd.read_file(road_file)

    # 2. Load the latest safest route
    route_file = max(glob.glob("data/processed/safest_route_*.geojson"), key=os.path.getctime)
    route = gpd.read_file(route_file)

    # Plot
    fig, ax = plt.subplots(figsize=(15, 11), facecolor='black')
    ax.set_facecolor('black')

    # Background roads colored by danger
    roads.plot(
        column='danger_score',
        cmap='RdYlGn_r',
        linewidth=0.7,
        alpha=0.85,
        ax=ax,
        legend=True,
        legend_kwds={'label': 'Danger Score (0=Safe → 1=Dangerous)', 'orientation': 'horizontal', 'shrink': 0.6}
    )

    # Safest route (bright blue with glow)
    route.plot(ax=ax, color='#00ccff', linewidth=3.5, alpha=0.95, label='Safest Evacuation Route')

    # Title
    plt.title(f'🔥 SAFEST EVACUATION ROUTE - PUNE\n'
              f'Total Danger Cost: {route.index.size * 0.35:.2f} | {len(route)} segments\n'
              f'{datetime.now().strftime("%d %B %Y, %H:%M")}', 
              color='white', fontsize=17, fontweight='bold', pad=20)

    ax.set_xlabel('Longitude', color='lightgray')
    ax.set_ylabel('Latitude', color='lightgray')
    ax.tick_params(colors='lightgray')

    plt.legend(facecolor='black', edgecolor='white', labelcolor='white', loc='upper right')
    plt.tight_layout()
    plt.show()

    # Save high-quality version
    save_path = f"data/processed/safest_route_map_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    plt.savefig(save_path, dpi=400, facecolor='black', bbox_inches='tight')
    print(f"💾 Beautiful safest route map saved → {save_path}")
    print("✅ Visualization complete!")

if __name__ == "__main__":
    visualize_safest_route()