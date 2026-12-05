"""Create the sample datasets in ./datasets  (run once: python generate_data.py)."""
from io_utils import generate_dataset, write_dataset

for name, nodes, parcels, seed in [("small", 9, 15, 7), ("medium", 40, 120, 11), ("large", 200, 800, 21)]:
    edges, plist = generate_dataset(nodes, parcels, seed)
    write_dataset(edges, plist, f"datasets/{name}_edges.csv", f"datasets/{name}_parcels.csv")
    print(f"{name}: {nodes} nodes, {len(edges)} edges, {parcels} parcels")
