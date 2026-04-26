# src/routing/safe_routing.py
import networkx as nx
import geopandas as gpd
import glob
import os
from datetime import datetime

def get_latest_roads_file():
    files = glob.glob("data/processed/roads_with_danger_pune_*.geojson")
    return max(files, key=os.path.getctime) if files else None

def find_safest_route(start_lat: float, start_lon: float, 
                      destination_lat: float = 18.5204, destination_lon: float = 73.8567):
    """
    Finds the SAFEST route (not shortest) using danger scores
    """
    print("🛣️ Finding safest evacuation route...")

    # 1. Load latest roads with danger scores
    road_file = get_latest_roads_file()
    if not road_file:
        print("❌ No roads with danger scores found!")
        return None

    roads = gpd.read_file(road_file)
    print(f"📥 Loaded {len(roads)} roads with danger scores")

    # 2. Build graph (NetworkX)
    G = nx.Graph()

    for _, road in roads.iterrows():
        # Use road geometry to get start and end node (simplified)
        # For real accuracy we would use proper nodes, but for now we use line start/end
        u = (road.geometry.coords[0][1], road.geometry.coords[0][0])      # (lat, lon)
        v = (road.geometry.coords[-1][1], road.geometry.coords[-1][0])
        
        # Cost = danger score (higher danger = higher cost)
        cost = road['danger_score'] + 0.01  # small base cost so no zero-cost edges
        
        G.add_edge(u, v, weight=cost, geometry=road.geometry, name=road.get('name', 'Unnamed Road'))

    print(f"✅ Built graph with {G.number_of_nodes()} nodes and {G.number_of_edges()} edges")

    # 3. Find nearest nodes to start and destination
    start_node = min(G.nodes, key=lambda n: ((n[0]-start_lat)**2 + (n[1]-start_lon)**2))
    dest_node = min(G.nodes, key=lambda n: ((n[0]-destination_lat)**2 + (n[1]-destination_lon)**2))

    # 4. Run modified Dijkstra (safest path)
    try:
        path = nx.dijkstra_path(G, start_node, dest_node, weight='weight')
        total_danger = sum(G[u][v]['weight'] for u, v in zip(path[:-1], path[1:]))
        
        print(f"✅ Safest route found!")
        print(f"   Total danger cost: {total_danger:.3f}")
        print(f"   Number of road segments: {len(path)-1}")

        # Save route as GeoJSON for visualization later
        route_lines = []
        for i in range(len(path)-1):
            u = path[i]
            v = path[i+1]
            if G.has_edge(u, v):
                route_lines.append(G[u][v]['geometry'])

        route_gdf = gpd.GeoDataFrame(geometry=route_lines, crs="EPSG:4326")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        route_file = f"data/processed/safest_route_{timestamp}.geojson"
        route_gdf.to_file(route_file, driver="GeoJSON")

        print(f"💾 Safest route saved → {route_file}")
        return route_gdf, total_danger

    except nx.NetworkXNoPath:
        print("❌ No path found between start and destination")
        return None, None


if __name__ == "__main__":
    # Example: Start from a random point in Pune (you can change these coordinates)
    # Example start: near Pune Station
    start_lat, start_lon = 18.5308, 73.8478
    
    route, danger = find_safest_route(start_lat, start_lon)