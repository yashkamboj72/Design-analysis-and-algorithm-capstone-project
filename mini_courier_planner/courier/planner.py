"""Integration layer: sort -> knapsack -> Dijkstra -> TSP, with timing."""
import time
from .sorting import merge_sort
from .knapsack import plan_trips
from .graph import distance_table, nearest_neighbor_tsp, expand_route


def timed(fn, *a, **k):
    t = time.perf_counter()
    r = fn(*a, **k)
    return r, time.perf_counter() - t


def run_pipeline(parcels, adj, capacity, depot=0, max_trips=None):
    """Full planner. Returns a dict with trips, route info and step runtimes."""
    times = {}
    sorted_parcels, times["sorting"] = timed(merge_sort, parcels)
    (trips, left, unloadable), times["knapsack"] = timed(
        plan_trips, sorted_parcels, capacity, max_trips)

    result_trips, t_dij, t_tsp = [], 0.0, 0.0
    for value, chosen in trips:
        stops = sorted({p.dest for p in chosen} - {depot})
        table, dt = timed(distance_table, adj, [depot] + stops)
        (order, length), tt = timed(nearest_neighbor_tsp, depot, stops, table)
        t_dij += dt; t_tsp += tt
        result_trips.append({
            "value": value, "parcels": chosen,
            "weight": sum(p.weight for p in chosen),
            "stops": stops, "order": order, "length": length,
            "full_path": expand_route(order, table),
        })
    times["dijkstra"], times["tsp"] = t_dij, t_tsp
    return {"sorted": sorted_parcels, "trips": result_trips,
            "left": left, "unloadable": unloadable, "times": times}
