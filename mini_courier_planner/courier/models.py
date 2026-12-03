"""Data models and dataset loading (Phase 1: data design)."""
import csv
import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Parcel:
    """A parcel to be delivered.

    pid       : unique id (e.g. P001)
    dest      : delivery node id in the road graph (1..N-1; 0 is the depot)
    weight    : weight in kg (knapsack weight)
    priority  : business importance 1..10 (see `score` for the knapsack value)
    deadline  : delivery deadline in hours from dispatch (smaller = more urgent)
    """
    pid: str
    dest: int
    weight: int
    priority: int
    deadline: int

    @property
    def score(self):
        """Knapsack value = business priority + urgency bonus.

        Urgency bonus makes tight-deadline parcels more valuable to load:
        deadline <= 6h: +10, <= 12h: +5, <= 24h: +2, otherwise 0.
        """
        if self.deadline <= 6:
            bonus = 10
        elif self.deadline <= 12:
            bonus = 5
        elif self.deadline <= 24:
            bonus = 2
        else:
            bonus = 0
        return self.priority + bonus


def load_parcels(path):
    with open(path, newline="") as f:
        return [Parcel(r["pid"], int(r["dest"]), int(r["weight"]),
                       int(r["priority"]), int(r["deadline"]))
                for r in csv.DictReader(f)]


def load_graph(path):
    """Read an undirected weighted edge list CSV (u,v,distance_km).

    Returns (n_nodes, adjacency) where adjacency[u] = [(v, w), ...].
    """
    edges = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            edges.append((int(r["u"]), int(r["v"]), float(r["distance"])))
    n = max(max(u, v) for u, v, _ in edges) + 1
    return n, build_adjacency(n, edges)


def build_adjacency(n, edges):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))
    return adj


def generate_parcels(n_parcels, n_nodes, seed=42):
    rng = random.Random(seed)
    return [Parcel(f"P{i+1:04d}", rng.randint(1, n_nodes - 1),
                   rng.randint(1, 20), rng.randint(1, 10), rng.randint(1, 48))
            for i in range(n_parcels)]


def generate_graph(n_nodes, seed=42, extra_edges_factor=2):
    """Random connected graph: a random spanning tree plus extra edges."""
    rng = random.Random(seed)
    edges, seen = [], set()
    for v in range(1, n_nodes):                       # guarantees connectivity
        u = rng.randint(0, v - 1)
        edges.append((u, v, round(rng.uniform(1, 20), 1)))
        seen.add((u, v))
    for _ in range(n_nodes * extra_edges_factor):
        u, v = rng.sample(range(n_nodes), 2)
        a, b = min(u, v), max(u, v)
        if (a, b) not in seen:
            seen.add((a, b))
            edges.append((a, b, round(rng.uniform(1, 20), 1)))
    return edges
