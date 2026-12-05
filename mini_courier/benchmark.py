"""Phase 4 - Performance testing. Writes output/runtime_results.csv and charts."""
import csv
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from graph import build_distance_table, nearest_neighbor_route
from io_utils import generate_dataset
from knapsack import knapsack_dp
from graph import Graph
from sorting import insertion_sort, merge_sort, parcel_key, quick_sort

SIZES = [50, 100, 200, 400, 800, 1600]


def best_of(fn, repeats=3):
    best = float("inf")
    for _ in range(repeats):
        t0 = time.perf_counter()
        result = fn()
        best = min(best, time.perf_counter() - t0)
    return best, result


def main():
    rows = []
    for n in SIZES:
        nodes = max(10, n // 4)
        edges, parcels = generate_dataset(nodes, n, seed=n)
        g = Graph()
        for u, v, w in edges:
            g.add_edge(u, v, w)
        capacity = n // 2

        t_merge, ordered = best_of(lambda: merge_sort(parcels))
        t_quick, _ = best_of(lambda: quick_sort(parcels))
        t_ins, _ = best_of(lambda: insertion_sort(parcels))
        t_builtin, _ = best_of(lambda: sorted(parcels, key=parcel_key))
        t_knap, (val, chosen, _) = best_of(lambda: knapsack_dp(ordered, capacity), 1)
        stops = sorted({p.destination for p in chosen})
        t_dij, (dist, _) = best_of(lambda: build_distance_table(g, [0, *stops]), 1)
        t_tsp, route = best_of(lambda: nearest_neighbor_route(0, stops, dist))

        assert [parcel_key(p) for p in ordered] == [parcel_key(p) for p in sorted(parcels, key=parcel_key)]
        rows.append(dict(parcels=n, nodes=nodes, stops=len(stops), capacity=capacity,
                         merge_ms=t_merge * 1e3, quick_ms=t_quick * 1e3,
                         insertion_ms=t_ins * 1e3, builtin_ms=t_builtin * 1e3,
                         knapsack_ms=t_knap * 1e3, dijkstra_ms=t_dij * 1e3,
                         nn_tsp_ms=t_tsp * 1e3))
        print(f"n={n:5d} done  (stops={len(stops)})")

    with open("output/runtime_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()} for r in rows)

    xs = [r["parcels"] for r in rows]
    fig, ax = plt.subplots(1, 2, figsize=(13, 5))
    for key, label in [("insertion_ms", "Insertion sort O(n²)"), ("quick_ms", "Quick sort"),
                       ("merge_ms", "Merge sort O(n log n)")]:
        ax[0].plot(xs, [r[key] for r in rows], marker="o", label=label)
    ax[0].set(title="Sorting algorithms", xlabel="Number of parcels", ylabel="Time (ms)")
    ax[0].legend(); ax[0].grid(alpha=.3)
    for key, label in [("merge_ms", "Merge sort"), ("knapsack_ms", "Knapsack DP"),
                       ("dijkstra_ms", "Dijkstra (all stops)"), ("nn_tsp_ms", "Nearest neighbour")]:
        ax[1].plot(xs, [r[key] for r in rows], marker="o", label=label)
    ax[1].set(title="Pipeline steps (log scale)", xlabel="Number of parcels",
              ylabel="Time (ms)", yscale="log")
    ax[1].legend(); ax[1].grid(alpha=.3, which="both")
    fig.suptitle("Mini-Courier Planner - runtime performance")
    fig.tight_layout()
    fig.savefig("output/runtime_chart.png", dpi=150)
    print("Saved output/runtime_results.csv and output/runtime_chart.png")


if __name__ == "__main__":
    main()
