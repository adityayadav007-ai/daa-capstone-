# Mini-Courier Planner
**Course:** Design & Analysis of Algorithms (ETCCDA302) – Capstone Assignment
**Student:** _<your name, roll no.>_  **Faculty:** Dr. Shweta Agarwal

A Python prototype that takes a list of parcels and a road network and produces
(1) a priority order, (2) the best set of parcels for one vehicle trip, and
(3) an ordered delivery route with its length.

---
## Phase 1 – Problem Design and Planning

**Problem.** A courier has a vehicle with a weight limit. Many parcels are waiting, each going to a
customer location. Pick which parcels to carry, then decide in which order to visit the customers
so the trip is short.

**Parcel attributes** (`datasets/*_parcels.csv`)

| Field | Meaning |
|---|---|
| parcel_id | unique id (P001…) |
| destination | graph node of the customer (node 0 is the depot) |
| weight | integer kg |
| priority | 1 (low) – 5 (urgent) |
| deadline_hr | hours left to deliver |
| revenue | money earned |

Knapsack **value** = `revenue + 10 × priority` (urgent parcels are worth more).

**Graph format** (`datasets/*_edges.csv`): `u,v,distance_km`. Undirected, weighted, connected;
stored as an adjacency list.

**How the algorithms work together**

```
parcels.csv ──► Merge Sort ──► 0/1 Knapsack (DP) ──► selected parcels
                (deadline,      (maximise value        │
                 priority)       within capacity)      ▼ unique destinations = stops
edges.csv ───► Graph ──► Dijkstra from depot + every stop ──► distance table
                                                              │
                                  Nearest-Neighbour TSP ◄─────┘
                                        │
                                        ▼
              stop order  ──► expand with Dijkstra paths ──► final route + length
```

| Task | Algorithm | Why chosen | Time | Space |
|---|---|---|---|---|
| Prioritise parcels | Merge Sort | Stable, O(n log n) in worst case too | O(n log n) | O(n) |
| Choose parcels | 0/1 Knapsack DP | A parcel cannot be split; greedy is not always optimal | O(nW) | O(nW) |
| Shortest paths | Dijkstra (binary heap) | Non-negative road distances | O((V+E) log V) per source | O(V) |
| Visiting order | Nearest-Neighbour | TSP is NP-hard; exact is infeasible for many stops | O(k²) | O(k) |

---
## Phase 2 – Package Prioritisation and Box Filling
Files: `sorting.py`, `knapsack.py`

* Parcels are sorted by **earliest deadline first**, ties broken by **higher priority first**.
  Merge Sort is used by the planner; Quick Sort and Insertion Sort are implemented for comparison.
* `dp[i][w]` = best value using the first `i` parcels with capacity `w`.
  `dp[i][w] = max(dp[i-1][w], dp[i-1][w-wt_i] + val_i)`. The chosen parcels are recovered by
  tracing back through the table.

Sample result (`output/sample_run_small.txt`, capacity 40 kg): best value **3614**, 10 parcels
selected, 38/40 kg used. The full DP table is printed in the output file.

---
## Phase 3 – Route Maker and Graph Processing
File: `graph.py`

1. Graph is loaded from CSV into an adjacency list.
2. Dijkstra runs from the depot and from every delivery stop, giving a distance table.
3. Nearest-Neighbour starts at the depot, repeatedly goes to the closest unvisited stop, then
   returns to the depot.
4. The stop order is expanded into the real node-by-node path using Dijkstra's predecessor maps.

Sample result (small dataset): stops `[1,2,4,5,6,7,8]`, route
`0 → 7 → 1 → 2 → 6 → 4 → 5 → 8 → 0`, length **96 km**. Brute force gives the optimal **92 km**,
so the approximation ratio is **1.04**.

---
## Phase 4 – Performance Testing and Optimisation
Files: `benchmark.py`, `tests.py`, `output/runtime_results.csv`, `output/runtime_chart.png`

**Correctness tests** (`python -m unittest tests -v`, 7 tests): all three sorts match Python's
`sorted`; Merge Sort is stable; Knapsack equals brute force on random instances; Dijkstra matches a
hand-computed example; Nearest-Neighbour visits every stop once, returns to the depot, and is never
shorter than the brute-force optimum.

**Runtime (ms, best of 3, from `runtime_results.csv`)**

| Parcels | Merge | Quick | Insertion | Knapsack | Dijkstra (all stops) | NN-TSP |
|---|---|---|---|---|---|---|
| 50 | 0.06 | 0.07 | 0.10 | 0.24 | 0.06 | 0.004 |
| 200 | 0.30 | 0.39 | 1.21 | 3.94 | 0.81 | 0.04 |
| 800 | 1.51 | 1.58 | 22.04 | 75.08 | 15.48 | 0.57 |
| 1600 | 3.26 | 3.17 | 86.29 | 336.30 | 83.58 | 2.84 |

![runtime chart](output/runtime_chart.png)

**Observations**
* Insertion Sort grows quadratically (1600 parcels: ~26× slower than Merge Sort); Merge and Quick
  Sort stay almost flat. Doubling n roughly quadruples Insertion Sort time but only ~2× for Merge Sort.
* Knapsack is the most expensive step because the capacity grows with n in this test, so O(nW)
  behaves like O(n²).
* Dijkstra cost grows because more stops means more Dijkstra runs (k runs).
* Nearest-Neighbour is negligible (O(k²) on a small k).

**Suggested improvements**
1. Knapsack: keep only two rows if the table is not needed (space O(W)), or use NumPy.
2. Dijkstra: stop early when all stops are settled, or run Floyd–Warshall once for dense small graphs.
3. Route quality: apply **2-opt** local search after Nearest-Neighbour, or use Christofides
   (guaranteed 1.5× optimal on metric graphs).
4. Real deployments: handle multiple trips/vehicles, time windows, and one-way roads (directed graph).

---
## Phase 5 – How to Run and Demonstrate

Requires Python 3.8+. Only `matplotlib` is needed (for the chart).

```bash
python generate_data.py                      # (optional) regenerate sample datasets
python main.py                               # small dataset, shows DP table + route
python main.py --dataset medium --capacity 150
python main.py --parcels my_parcels.csv --edges my_edges.csv --capacity 60   # unseen data
python -m unittest tests -v                  # correctness tests
python benchmark.py                          # runtime table + chart
```

**Project structure**

```
models.py        Parcel data class          sorting.py    merge / quick / insertion sort
knapsack.py      0/1 knapsack DP            graph.py      graph, Dijkstra, NN-TSP, brute force
io_utils.py      CSV I/O + data generator   main.py       integrated pipeline
benchmark.py     Phase 4 experiments        tests.py      unit tests
datasets/        small, medium, large       output/       sample runs, runtime CSV + chart
```

**Screenshots:** run `python main.py` and `python benchmark.py` and add your own terminal
screenshots in a `screenshots/` folder. The text traces in `output/` serve as backup evidence.

**Limitations.** Nearest-Neighbour is a heuristic (no optimality guarantee); the model handles one
vehicle and one trip; weights must be integers for the DP table.
