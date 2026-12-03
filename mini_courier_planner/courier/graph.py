"""Phase 3: Route maker - Dijkstra shortest paths + Nearest-Neighbour TSP.

Pipeline for one trip:
  1. Run Dijkstra from the depot and from every delivery stop on the road graph
     (this gives the real shortest road distance between every pair of stops
     = the "metric closure").
  2. Run Nearest-Neighbour on that complete distance table to order the stops.
  3. Expand each hop with Dijkstra's predecessor array into the real road path.
"""
import heapq
from itertools import permutations

INF = float("inf")


def dijkstra(adj, src):
    """Binary-heap Dijkstra. O((V+E) log V). Returns (dist, prev)."""
    dist = [INF] * len(adj)
    prev = [None] * len(adj)
    dist[src] = 0.0
    pq = [(0.0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue                      # stale entry
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
    return dist, prev


def path_to(prev, src, dst):
    path, cur = [], dst
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return path if path and path[0] == src else []


def distance_table(adj, nodes):
    """Dijkstra from each node in `nodes` -> {u: (dist, prev)}."""
    return {u: dijkstra(adj, u) for u in nodes}


def nearest_neighbor_tsp(depot, stops, table):
    """Greedy TSP heuristic. O(k^2) for k stops. Returns (order, length).

    The tour starts and ends at the depot. Not optimal, but on metric
    instances it is within a factor O(log k) of optimum.
    """
    unvisited = set(stops)
    order, cur, total = [depot], depot, 0.0
    while unvisited:
        nxt = min(unvisited, key=lambda s: (table[cur][0][s], s))
        total += table[cur][0][nxt]
        order.append(nxt)
        unvisited.remove(nxt)
        cur = nxt
    total += table[cur][0][depot]
    order.append(depot)
    return order, total


def tsp_bruteforce(depot, stops, table):
    """Optimal tour by trying all permutations (k <= ~9). For evaluation only."""
    best, best_order = INF, None
    for perm in permutations(stops):
        route = (depot,) + perm + (depot,)
        length = sum(table[a][0][b] for a, b in zip(route, route[1:]))
        if length < best:
            best, best_order = length, list(route)
    return best_order, best


def expand_route(order, table):
    """Replace each hop by the actual node-by-node road path."""
    full = [order[0]]
    for a, b in zip(order, order[1:]):
        full.extend(path_to(table[a][1], a, b)[1:])
    return full
