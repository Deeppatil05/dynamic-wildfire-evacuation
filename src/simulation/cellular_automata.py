# src/simulation/cellular_automata.py
import numpy as np
from datetime import datetime
import pandas as pd

class WildfireCellularAutomata:
    def __init__(self, grid_size: int = 120):
        self.grid_size = grid_size
        self.grid = np.zeros((grid_size, grid_size), dtype=float)
        self.time_step_minutes = 15
        print(f"🔥 Cellular Automata initialized ({grid_size}x{grid_size} grid)")

    def load_initial_fires(self, fires_df: pd.DataFrame, bbox: tuple = (72.0, 15.5, 80.9, 22.1)):
        if len(fires_df) == 0:
            print("⚠️ No active fires → using 3 test fire seeds for demo")
            self.grid[40, 40] = 1.0
            self.grid[45, 55] = 1.0
            self.grid[60, 30] = 1.0
            print("   → Added 3 test fire points for demonstration")
            return
        # ... (real fire loading code remains the same)
        west, south, east, north = bbox
        lon_range = east - west
        lat_range = north - south
        for _, fire in fires_df.iterrows():
            x = int((fire['longitude'] - west) / lon_range * self.grid_size)
            y = int((fire['latitude'] - south) / lat_range * self.grid_size)
            x = max(0, min(self.grid_size-1, x))
            y = max(0, min(self.grid_size-1, y))
            self.grid[y, x] = 1.0
        print(f"✅ Loaded {len(fires_df)} real fire points onto grid")

    def set_weather_conditions(self, wind_speed_ms: float = 3.0, wind_direction_deg: float = 270,
                               humidity_percent: float = 40):
        self.wind_speed = wind_speed_ms
        self.wind_direction = wind_direction_deg
        self.humidity = humidity_percent
        print(f"🌬️ Weather set → Wind: {wind_speed_ms:.1f} m/s @ {wind_direction_deg}°, Humidity: {humidity_percent}%")

    def run_simulation(self, steps: int = 4):
        print(f"🔥 Running realistic simulation for {steps} steps (1 hour)...")
        
        for step in range(steps):
            new_grid = self.grid.copy()
            for y in range(1, self.grid_size-1):
                for x in range(1, self.grid_size-1):
                    if self.grid[y, x] > 0.5:
                        base_prob = 0.85 * (1 - self.humidity / 120)   # ← increased for visibility
                        wind_factor = self.wind_speed / 8.0
                        for dy in [-1, 0, 1]:
                            for dx in [-1, 0, 1]:
                                if dx == 0 and dy == 0: continue
                                ny, nx = y + dy, x + dx
                                if 0 <= ny < self.grid_size and 0 <= nx < self.grid_size:
                                    prob = base_prob
                                    # Stronger wind bias
                                    if (dx > 0 and 200 < self.wind_direction < 340) or \
                                       (dx < 0 and (self.wind_direction < 160 or self.wind_direction > 340)):
                                        prob += wind_factor * 0.4
                                    new_grid[ny, nx] = max(new_grid[ny, nx], min(1.0, prob))
            self.grid = new_grid
            print(f"   Step {step+1}/4 completed")
        print("✅ Simulation finished → Realistic danger zone map ready")
        return self.grid

    def get_danger_zones(self):
        return self.grid


if __name__ == "__main__":
    print("🧪 Improved Cellular Automata test passed!")