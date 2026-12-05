"""Phase 3 - Customer graph, Dijkstra's shortest path, nearest-neighbour TSP.

Graph format (edges CSV):  u,v,distance_km   (undirected, node 0 = depot)
"""
import heapq
import itertools
import math


class Graph:
    """Weighted undirected graph stored as an adjacency list."""

    def __init__(self):
        self.adj = {}

    def add_edge(self, u, v, w):
        self.adj.setdefault(u, []).append((v, w))
        self.adj.setdefault(v, []).append((u, w))

    @property
    def num_nodes(self):
        return len(self.adj)

    @property
    def num_edges(self):
        return sum(len(n) for n in self.adj.values()) // 2

    def dijkstra(self, source):
        """Single-source shortest paths. O((V + E) log V) with a binary heap.
        Returns (dist, prev) dictionaries."""
        dist = {node: math.inf for node in self.adj}
        prev = {node: None for node in self.adj}
        dist[source] = 0
        heap = [(0, source)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue                      # stale heap entry
            for v, w in self.adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(heap, (nd, v))
        return dist, prev


def path_from_prev(prev, source, target):
    """Rebuild the node list source -> target from Dijkstra's predecessor map."""
    path, node = [], target
    while node is not None:
        path.append(node)
        node = prev[node]
    path.reverse()
    return path if path and path[0] == source else []


def build_distance_table(graph, nodes):
    """Run Dijkstra from every node in `nodes` (depot + stops).
    Returns (dist[u][v], prev[u]) restricted to what the route planner needs."""
    dist, prevs = {}, {}
    for u in nodes:
        d, p = graph.dijkstra(u)
        dist[u] = d
        prevs[u] = p
    return dist, prevs


def nearest_neighbor_route(depot, stops, dist):
    """Greedy TSP approximation: always visit the closest unvisited stop,
    then return to the depot. O(k^2) for k stops. Not optimal (no guarantee
    on general graphs) but fast and usually within ~25% of optimal."""
    unvisited = set(stops)
    route, current = [depot], depot
    while unvisited:
        nxt = min(unvisited, key=lambda s: (dist[current][s], s))   # tie -> lower id
        route.append(nxt)
        unvisited.remove(nxt)
        current = nxt
    route.append(depot)
    return route


def route_length(route, dist):
    return sum(dist[a][b] for a, b in zip(route, route[1:]))


def brute_force_route(depot, stops, dist):
    """Exact TSP by trying all permutations - only for small k (<= 8).
    Used as correctness evidence to measure the approximation quality."""
    best, best_len = None, math.inf
    for perm in itertools.permutations(stops):
        r = [depot, *perm, depot]
        length = route_length(r, dist)
        if length < best_len:
            best, best_len = r, length
    return best, best_len


def expand_route(route, prevs):
    """Replace each leg of the stop sequence by the real node-by-node
    shortest path found with Dijkstra."""
    full = [route[0]]
    for a, b in zip(route, route[1:]):
        leg = path_from_prev(prevs[a], a, b)
        full.extend(leg[1:])
    return full
