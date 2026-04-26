# src/routing/fetch_road_network.py
import osmnx as ox
from datetime import datetime
import os

def fetch_road_network():
    """
    Download real road network for Pune city (15 km radius)
    Fast and reliable - no timeout
    """
    print("🗺️ Downloading road network for Pune city (15 km radius)...")

    ox.settings.log_console = True
    ox.settings.use_cache = True

    # Pune city center coordinates
    pune_center = (18.5204, 73.8567)   # Latitude, Longitude

    # Download roads within 15 km radius
    G = ox.graph_from_point(pune_center, dist=15000, network_type="drive", simplify=True)

    nodes, edges = ox.graph_to_gdfs(G)

    print(f"✅ Success! Downloaded {len(edges)} road segments and {len(nodes)} intersections")

    # Save
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    os.makedirs("data/processed", exist_ok=True)
    
    filename = f"data/processed/roads_pune_{timestamp}.geojson"
    edges.to_file(filename, driver="GeoJSON")
    
    print(f"💾 Road network saved → {filename}")
    print(f"   Total road length: {edges.length.sum()/1000:.1f} km")

    return G, edges, nodes


if __name__ == "__main__":
    G, edges, nodes = fetch_road_network()