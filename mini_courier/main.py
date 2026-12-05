"""Mini-Courier Planner - integrated pipeline.

Usage:
    python main.py                                  # small sample dataset
    python main.py --dataset medium --capacity 150
    python main.py --parcels my_parcels.csv --edges my_edges.csv --capacity 60
"""
import argparse
import time

from graph import (brute_force_route, build_distance_table, expand_route,
                   nearest_neighbor_route, route_length)
from io_utils import load_graph, load_parcels
from knapsack import format_dp_table, knapsack_dp
from sorting import merge_sort

DEPOT = 0


def run(parcels, graph, capacity, show_table=True):
    print("=" * 70)
    print(" MINI-COURIER PLANNER")
    print("=" * 70)
    print(f"Parcels: {len(parcels)} | Graph: {graph.num_nodes} nodes, "
          f"{graph.num_edges} edges | Vehicle capacity: {capacity} kg\n")

    # ---- Phase 2a: sort ------------------------------------------------
    t0 = time.perf_counter()
    ordered = merge_sort(parcels)
    t_sort = time.perf_counter() - t0
    print("STEP 1 - Parcels sorted by deadline (then priority) using Merge Sort")
    print(f"{'ID':<6}{'Dest':>5}{'Wt':>4}{'Pri':>4}{'Due(h)':>7}{'Value':>7}")
    for p in ordered[:20]:
        print(f"{p.parcel_id:<6}{p.destination:>5}{p.weight:>4}{p.priority:>4}"
              f"{p.deadline_hr:>7}{p.value:>7}")
    if len(ordered) > 20:
        print(f"... ({len(ordered) - 20} more)")

    # ---- Phase 2b: knapsack -------------------------------------------
    t0 = time.perf_counter()
    best, chosen, dp = knapsack_dp(ordered, capacity)
    t_knap = time.perf_counter() - t0
    print(f"\nSTEP 2 - 0/1 Knapsack (DP): best total value = {best}")
    if show_table and len(ordered) <= 20 and capacity <= 40:
        print(format_dp_table(ordered, dp))
    print(f"Selected {len(chosen)} parcels, total weight "
          f"{sum(p.weight for p in chosen)}/{capacity} kg:")
    print("  " + ", ".join(p.parcel_id for p in chosen))
    if not chosen:
        print("Nothing fits in the vehicle - no route needed.")
        return

    # ---- Phase 3: graph + route ---------------------------------------
    stops = sorted({p.destination for p in chosen})
    t0 = time.perf_counter()
    dist, prevs = build_distance_table(graph, [DEPOT, *stops])
    t_dij = time.perf_counter() - t0
    print(f"\nSTEP 3 - Dijkstra shortest distances from depot and each of "
          f"{len(stops)} stops")
    print(f"Delivery stops: {stops}")
    print("Shortest distance from depot (km): " +
          ", ".join(f"{s}: {dist[DEPOT][s]:g}" for s in stops))

    t0 = time.perf_counter()
    route = nearest_neighbor_route(DEPOT, stops, dist)
    t_tsp = time.perf_counter() - t0
    length = route_length(route, dist)
    print("\nSTEP 4 - Nearest-neighbour delivery route (TSP approximation)")
    print("Stop order : " + " -> ".join(map(str, route)))
    print("Full path  : " + " -> ".join(map(str, expand_route(route, prevs))))
    print(f"Route length: {length:g} km")
    if len(stops) <= 8:
        opt_route, opt_len = brute_force_route(DEPOT, stops, dist)
        print(f"Optimal (brute force) length: {opt_len:g} km  "
              f"-> approximation ratio {length / opt_len:.2f}")

    print("\nSTEP 5 - Runtime of each step")
    for name, t in [("Merge sort", t_sort), ("Knapsack DP", t_knap),
                    ("Dijkstra (all stops)", t_dij), ("Nearest neighbour", t_tsp)]:
        print(f"  {name:<22}{t * 1000:10.3f} ms")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="small", help="small | medium | large")
    ap.add_argument("--parcels")
    ap.add_argument("--edges")
    ap.add_argument("--capacity", type=int, default=40)
    a = ap.parse_args()
    parcels_file = a.parcels or f"datasets/{a.dataset}_parcels.csv"
    edges_file = a.edges or f"datasets/{a.dataset}_edges.csv"
    run(load_parcels(parcels_file), load_graph(edges_file), a.capacity)
