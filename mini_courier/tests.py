"""Correctness tests: python -m unittest tests -v"""
import itertools
import random
import unittest

from graph import (Graph, brute_force_route, build_distance_table,
                   nearest_neighbor_route, path_from_prev, route_length)
from io_utils import generate_dataset
from knapsack import knapsack_dp
from models import Parcel
from sorting import insertion_sort, merge_sort, parcel_key, quick_sort


class TestSorting(unittest.TestCase):
    def test_all_sorts_match_builtin(self):
        _, parcels = generate_dataset(20, 200, seed=1)
        expected = [parcel_key(p) for p in sorted(parcels, key=parcel_key)]
        for fn in (merge_sort, quick_sort, insertion_sort):
            self.assertEqual([parcel_key(p) for p in fn(parcels)], expected, fn.__name__)

    def test_merge_sort_is_stable(self):
        a = Parcel("A", 1, 1, 3, 5, 10)
        b = Parcel("B", 2, 1, 3, 5, 10)
        self.assertEqual([p.parcel_id for p in merge_sort([a, b])], ["A", "B"])

    def test_empty_and_single(self):
        self.assertEqual(merge_sort([]), [])


class TestKnapsack(unittest.TestCase):
    def test_matches_brute_force(self):
        for seed in range(5):
            _, parcels = generate_dataset(10, 12, seed=seed)
            cap = 30
            best, chosen, _ = knapsack_dp(parcels, cap)
            brute = max(sum(p.value for p in c)
                        for r in range(len(parcels) + 1)
                        for c in itertools.combinations(parcels, r)
                        if sum(p.weight for p in c) <= cap)
            self.assertEqual(best, brute)
            self.assertLessEqual(sum(p.weight for p in chosen), cap)
            self.assertEqual(sum(p.value for p in chosen), best)

    def test_nothing_fits(self):
        p = Parcel("X", 1, 10, 1, 1, 100)
        self.assertEqual(knapsack_dp([p], 5)[0], 0)


class TestGraph(unittest.TestCase):
    def setUp(self):
        self.g = Graph()
        for u, v, w in [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 5), (2, 3, 8)]:
            self.g.add_edge(u, v, w)

    def test_dijkstra_known_answer(self):
        dist, prev = self.g.dijkstra(0)
        self.assertEqual(dist, {0: 0, 1: 3, 2: 1, 3: 8})
        self.assertEqual(path_from_prev(prev, 0, 3), [0, 2, 1, 3])

    def test_nn_not_better_than_optimal_and_valid(self):
        edges, _ = generate_dataset(12, 1, seed=3)
        g = Graph()
        for u, v, w in edges:
            g.add_edge(u, v, w)
        stops = [2, 4, 6, 8, 10]
        dist, _ = build_distance_table(g, [0, *stops])
        nn = nearest_neighbor_route(0, stops, dist)
        _, opt = brute_force_route(0, stops, dist)
        self.assertEqual(sorted(nn[1:-1]), stops)       # visits every stop once
        self.assertEqual(nn[0], nn[-1])                   # returns to depot
        self.assertGreaterEqual(route_length(nn, dist), opt)


if __name__ == "__main__":
    unittest.main()
