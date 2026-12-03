"""Correctness tests. Run:  python -m unittest discover -s tests -v"""
import os, random, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from courier.models import Parcel, generate_parcels, generate_graph, build_adjacency, load_parcels, load_graph
from courier.sorting import merge_sort, quick_sort, insertion_sort, urgency_key
from courier.knapsack import knapsack_dp, knapsack_greedy, knapsack_bruteforce, plan_trips
from courier.graph import dijkstra, path_to, distance_table, nearest_neighbor_tsp, tsp_bruteforce, expand_route
from courier.planner import run_pipeline


class TestSorting(unittest.TestCase):
    def test_matches_python_sorted(self):
        for seed in range(5):
            ps = generate_parcels(100, 20, seed)
            exp = sorted(ps, key=urgency_key)
            self.assertEqual(merge_sort(ps), exp)
            self.assertEqual(quick_sort(ps), exp)
            self.assertEqual(insertion_sort(ps), exp)

    def test_edge_cases(self):
        self.assertEqual(merge_sort([]), [])
        p = Parcel("A", 1, 1, 1, 1)
        self.assertEqual(merge_sort([p]), [p])

    def test_stable_and_tiebreak(self):
        a = Parcel("A", 1, 1, 5, 3); b = Parcel("B", 1, 1, 9, 3); c = Parcel("C", 1, 1, 1, 2)
        self.assertEqual([x.pid for x in merge_sort([a, b, c])], ["C", "B", "A"])
        # stable with a key that ignores everything but deadline
        k = lambda p: p.deadline
        self.assertEqual([x.pid for x in merge_sort([a, b], k)], ["A", "B"])


class TestKnapsack(unittest.TestCase):
    def test_textbook_case(self):
        # weights 1,3,4,5 ; values (score) 1,4,5,7 ; W=7 -> best 9 (items 3+4)
        ps = [Parcel("a", 1, 1, 1, 99), Parcel("b", 1, 3, 4, 99),
              Parcel("c", 1, 4, 5, 99), Parcel("d", 1, 5, 7, 99)]
        v, chosen, _ = knapsack_dp(ps, 7)
        self.assertEqual(v, 9)
        self.assertLessEqual(sum(p.weight for p in chosen), 7)
        self.assertEqual(sum(p.score for p in chosen), 9)

    def test_matches_bruteforce(self):
        for seed in range(30):
            ps = generate_parcels(10, 8, seed)
            cap = random.Random(seed).randint(10, 60)
            v, chosen, _ = knapsack_dp(ps, cap)
            self.assertEqual(v, knapsack_bruteforce(ps, cap))
            self.assertLessEqual(sum(p.weight for p in chosen), cap)
            self.assertEqual(sum(p.score for p in chosen), v)

    def test_dp_beats_or_ties_greedy(self):
        for seed in range(30):
            ps = generate_parcels(25, 8, seed)
            self.assertGreaterEqual(knapsack_dp(ps, 50)[0], knapsack_greedy(ps, 50)[0])

    def test_edges(self):
        self.assertEqual(knapsack_dp([], 10)[0], 0)
        self.assertEqual(knapsack_dp([Parcel("a", 1, 5, 5, 1)], 0)[0], 0)

    def test_plan_trips_covers_everything_once(self):
        ps = generate_parcels(40, 10, 3) + [Parcel("HEAVY", 1, 999, 5, 5)]
        trips, left, unl = plan_trips(merge_sort(ps), 50)
        ids = [p.pid for _, c in trips for p in c]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(ids), 40)
        self.assertEqual([p.pid for p in unl], ["HEAVY"])
        for _, c in trips:
            self.assertLessEqual(sum(p.weight for p in c), 50)


class TestGraph(unittest.TestCase):
    def setUp(self):
        self.adj = build_adjacency(5, [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1), (2, 3, 5)])

    def test_dijkstra_known(self):
        d, prev = dijkstra(self.adj, 0)
        self.assertEqual(d[:4], [0, 3, 1, 4])
        self.assertEqual(path_to(prev, 0, 3), [0, 2, 1, 3])
        self.assertEqual(d[4], float("inf"))           # isolated node
        self.assertEqual(path_to(prev, 0, 4), [])

    def test_dijkstra_vs_bellman_ford(self):
        edges = generate_graph(30, 5)
        adj = build_adjacency(30, edges)
        d, _ = dijkstra(adj, 0)
        bf = [float("inf")] * 30; bf[0] = 0
        for _ in range(29):
            for u, v, w in edges:
                bf[u] = min(bf[u], bf[v] + w); bf[v] = min(bf[v], bf[u] + w)
        for a, b in zip(d, bf):
            self.assertAlmostEqual(a, b)

    def test_tsp_valid_tour_and_ratio(self):
        for seed in range(10):
            adj = build_adjacency(15, generate_graph(15, seed))
            stops = [2, 4, 6, 8, 10, 12]
            table = distance_table(adj, [0] + stops)
            order, L = nearest_neighbor_tsp(0, stops, table)
            self.assertEqual(order[0], 0); self.assertEqual(order[-1], 0)
            self.assertEqual(sorted(order[1:-1]), stops)
            _, opt = tsp_bruteforce(0, stops, table)
            self.assertGreaterEqual(L + 1e-9, opt)       # never better than optimum
            self.assertLessEqual(L, 2.5 * opt)           # sane approximation quality
            full = expand_route(order, table)
            self.assertEqual((full[0], full[-1]), (0, 0))
            for a, b in zip(full, full[1:]):             # every hop is a real road
                self.assertIn(b, [v for v, _ in adj[a]])

    def test_no_stops(self):
        adj = build_adjacency(3, [(0, 1, 1), (1, 2, 1)])
        table = distance_table(adj, [0])
        self.assertEqual(nearest_neighbor_tsp(0, [], table), ([0, 0], 0.0))


class TestPipeline(unittest.TestCase):
    def test_sample_files(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        ps = load_parcels(os.path.join(root, "data", "sample_parcels.csv"))
        n, adj = load_graph(os.path.join(root, "data", "sample_graph.csv"))
        res = run_pipeline(ps, adj, 50)
        self.assertEqual(sum(len(t["parcels"]) for t in res["trips"]), len(ps))
        for t in res["trips"]:
            self.assertLessEqual(t["weight"], 50)
            self.assertGreater(t["length"], 0)
        for k in ("sorting", "knapsack", "dijkstra", "tsp"):
            self.assertIn(k, res["times"])


if __name__ == "__main__":
    unittest.main()
