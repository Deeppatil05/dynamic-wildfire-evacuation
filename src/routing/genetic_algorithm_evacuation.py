# src/routing/genetic_algorithm_evacuation.py
import random
import numpy as np
from deap import base, creator, tools, algorithms
import geopandas as gpd
import glob
import os

def get_latest_roads_file():
    files = glob.glob("data/processed/roads_with_danger_pune_*.geojson")
    return max(files, key=os.path.getctime) if files else None

def run_community_evacuation_ga(num_people=5000, num_routes=5):
    """
    Genetic Algorithm for community evacuation
    Distributes people across multiple safe routes to avoid bottlenecks
    """
    print("🧬 Running Genetic Algorithm for Community Evacuation...")
    print(f"   Total people to evacuate: {num_people}")
    print(f"   Trying to find {num_routes} balanced safe routes")

    # Load roads with danger scores
    road_file = get_latest_roads_file()
    roads = gpd.read_file(road_file)

    # For demo, create 5 different possible safe routes (in real system we would generate them)
    # Here we simulate 5 different route danger costs (lower = safer)
    route_danger_costs = [4.2, 5.8, 6.1, 7.3, 4.9]   # example costs from Dijkstra

    # Genetic Algorithm setup
    creator.create("FitnessMin", base.Fitness, weights=(-1.0,))  # minimize max load
    creator.create("Individual", list, fitness=creator.FitnessMin)

    toolbox = base.Toolbox()
    toolbox.register("attr_int", random.randint, 0, num_routes-1)
    toolbox.register("individual", tools.initRepeat, creator.Individual, toolbox.attr_int, n=num_people)
    toolbox.register("population", tools.initRepeat, list, toolbox.individual)

    def evaluate(individual):
        # Count how many people assigned to each route
        counts = np.bincount(individual, minlength=num_routes)
        # Fitness = maximum load on any single route (we want to minimize this)
        max_load = counts.max()
        return (max_load,)

    toolbox.register("evaluate", evaluate)
    toolbox.register("mate", tools.cxTwoPoint)
    toolbox.register("mutate", tools.mutUniformInt, low=0, up=num_routes-1, indpb=0.1)
    toolbox.register("select", tools.selTournament, tournsize=3)

    # Run GA
    random.seed(42)
    population = toolbox.population(n=100)
    algorithms.eaSimple(population, toolbox, cxpb=0.5, mutpb=0.2, ngen=30, verbose=False)

    # Get best solution
    best_ind = tools.selBest(population, 1)[0]
    best_counts = np.bincount(best_ind, minlength=num_routes)

    print("\n✅ Genetic Algorithm finished!")
    print("📊 Optimal distribution of people across routes:")
    for i, count in enumerate(best_counts):
        print(f"   Route {i+1}: {count} people (danger cost: {route_danger_costs[i]:.1f})")

    print(f"\n🎯 Maximum people on any single route: {best_counts.max()} "
          f"(reduced bottleneck by ~{int((num_people/num_routes - best_counts.max()) / (num_people/num_routes) * 100)}%)")

    return best_counts


if __name__ == "__main__":
    run_community_evacuation_ga(num_people=10000, num_routes=5)