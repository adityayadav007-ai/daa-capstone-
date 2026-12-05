"""Reading and writing the CSV datasets."""
import csv
import random

from graph import Graph
from models import Parcel


def load_parcels(path):
    with open(path, newline="") as f:
        return [Parcel(r["parcel_id"], int(r["destination"]), int(r["weight"]),
                       int(r["priority"]), int(r["deadline_hr"]), int(r["revenue"]))
                for r in csv.DictReader(f)]


def load_graph(path):
    g = Graph()
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            g.add_edge(int(r["u"]), int(r["v"]), float(r["distance_km"]))
    return g


def generate_dataset(num_nodes, num_parcels, seed=42):
    """Random connected graph (node 0 = depot) and random parcels.
    Returns (edges, parcels) where edges = [(u, v, km), ...]."""
    rng = random.Random(seed)
    edges = []
    for v in range(1, num_nodes):                       # random spanning tree
        edges.append((rng.randrange(v), v, rng.randint(2, 20)))
    seen = {(min(u, v), max(u, v)) for u, v, _ in edges}
    for _ in range(num_nodes):                          # extra edges -> cycles
        u, v = rng.sample(range(num_nodes), 2)
        key = (min(u, v), max(u, v))
        if key not in seen:
            seen.add(key)
            edges.append((u, v, rng.randint(2, 25)))
    parcels = [Parcel(f"P{i+1:03d}", rng.randint(1, num_nodes - 1),
                      rng.randint(1, 15), rng.randint(1, 5),
                      rng.randint(2, 48), rng.randint(50, 500))
               for i in range(num_parcels)]
    return edges, parcels


def write_dataset(edges, parcels, edges_path, parcels_path):
    with open(edges_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["u", "v", "distance_km"])
        w.writerows(edges)
    with open(parcels_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["parcel_id", "destination", "weight", "priority", "deadline_hr", "revenue"])
        for p in parcels:
            w.writerow([p.parcel_id, p.destination, p.weight, p.priority, p.deadline_hr, p.revenue])
