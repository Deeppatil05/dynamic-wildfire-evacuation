# src/simulation/visualize_danger_grid.py
import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
import glob
import os
from datetime import datetime

def visualize_danger_grid_beautiful(region: str = "maharashtra"):
    """Much more attractive fire danger map - smooth blobs + professional style"""
    
    # Load latest danger grid
    pattern = f"data/processed/danger_grid_{region}_*.npy"
    files = glob.glob(pattern)
    if not files:
        print("❌ No danger grid found!")
        return
    
    latest_file = max(files, key=os.path.getctime)
    danger_grid = np.load(latest_file)

    # Smooth it for beautiful "fire cloud" look
    smoothed = gaussian_filter(danger_grid, sigma=2.0)

    # Create beautiful figure
    plt.figure(figsize=(14, 10), facecolor='#0a0a0a')
    ax = plt.gca()
    ax.set_facecolor('#0a0a0a')

    # Use a very attractive fire colormap
    plt.contourf(smoothed, levels=20, cmap='plasma', alpha=0.95)   # plasma looks much better than inferno
    plt.contour(smoothed, levels=8, colors='white', linewidths=0.6, alpha=0.4)

    # Colorbar
    cbar = plt.colorbar(fraction=0.046, pad=0.04)
    cbar.set_label('Fire Danger Level (0 = Safe → 1 = Burning)', color='white', fontsize=13)
    cbar.ax.yaxis.set_tick_params(color='white')
    plt.setp(plt.getp(cbar.ax.axes, 'yticklabels'), color='white')

    # Title
    plt.title(f'🔥 DYNAMIC WILDFIRE DANGER PREDICTION\n'
              f'{region.upper()} - Next 1 Hour\n'
              f'{datetime.now().strftime("%d %B %Y, %H:%M")}', 
              color='white', fontsize=18, pad=25, fontweight='bold')

    plt.xlabel('Grid X → Longitude', color='lightgray', fontsize=12)
    plt.ylabel('Grid Y → Latitude', color='lightgray', fontsize=12)

    # Glowing initial fire markers
    plt.scatter([40, 55, 30], [40, 45, 60], 
                color='#00ffff', s=300, edgecolor='white', linewidth=3, 
                label='Initial Fire Points', zorder=5)

    plt.legend(facecolor='#0a0a0a', edgecolor='white', labelcolor='white', fontsize=12, loc='upper right')

    plt.grid(True, color='white', alpha=0.15, linestyle='--')
    plt.tight_layout()
    plt.show()

    # Save high-quality version
    save_path = f"data/processed/danger_map_beautiful_{region}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    plt.savefig(save_path, dpi=400, facecolor='#0a0a0a', bbox_inches='tight')
    print(f"💾 Beautiful map saved → {save_path}")

if __name__ == "__main__":
    visualize_danger_grid_beautiful(region="maharashtra")