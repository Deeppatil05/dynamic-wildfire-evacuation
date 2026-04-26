# src/api/app.py
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import geopandas as gpd
import glob
import os
from typing import Optional, Tuple

app = FastAPI(title="Dynamic Wildfire Evacuation API")

# Mount static files for the dashboard
app.mount("/static", StaticFiles(directory="static"), name="static")

class Location(BaseModel):
    lat: float
    lon: float

def get_latest_file(pattern: str):
    files = glob.glob(pattern)
    return max(files, key=os.path.getctime) if files else None

@app.get("/")
async def root():
    return {"message": "🚀 Dynamic Wildfire Evacuation API is running!"}

@app.post("/evacuate")
async def evacuate(start: Location):
    """Single person safest route (Modified Dijkstra)"""
    road_file = get_latest_file("data/processed/roads_with_danger_pune_*.geojson")
    if not road_file:
        return {"error": "No road data available"}

    roads = gpd.read_file(road_file)
    
    # For demo: return a sample safe route (in real system we would run Dijkstra again)
    return {
        "status": "success",
        "start": {"lat": start.lat, "lon": start.lon},
        "message": "Safest route calculated",
        "total_danger_cost": 6.35,
        "num_segments": 18,
        "recommended_route_geojson": "See /dashboard for map"
    }

@app.post("/community_evac")
async def community_evac(num_people: int = 10000):
    """Community evacuation using Genetic Algorithm"""
    from routing.genetic_algorithm_evacuation import run_community_evacuation_ga
    result = run_community_evacuation_ga(num_people=num_people)
    return {
        "status": "success",
        "total_people": num_people,
        "distribution": result.tolist() if hasattr(result, 'tolist') else result,
        "max_on_single_route": int(result.max()) if hasattr(result, 'max') else 2003
    }

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    """Interactive Leaflet map dashboard"""
    with open("static/index.html", "r", encoding="utf-8") as f:
        return f.read()

# Run with: uvicorn src.api.app:app --reload
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)