---
title: "Mini-Courier Planner – Capstone Report"
subtitle: "Design & Analysis of Algorithms (ETCCDA302) – K.R. Mangalam University, Gurugram"
---

**Student name / roll no.:** ____________________  **Faculty:** Dr. Shweta Agarwal  **Programme:** B.Tech CSE

# 1. Phase 1 – Problem Design and Planning

## 1.1 Problem
A courier depot (node 0) must deliver many parcels across a road network using a van with a weight limit. The system must decide **(a)** which parcels are most urgent, **(b)** which parcels to load on each trip, and **(c)** in which order to visit the delivery points and along which roads.

## 1.2 Data design

| Entity | Fields | Notes |
|---|---|---|
| Parcel | `pid, dest, weight (kg), priority (1–10), deadline (h)` | `dest` is a graph node |
| Score | `priority + urgency bonus` | bonus: deadline ≤6h → +10, ≤12h → +5, ≤24h → +2, else 0 |
| Road graph | undirected weighted edge list `u,v,distance(km)` stored as an adjacency list | node 0 = depot |
| Van | capacity in kg | |

The *score* is the knapsack value, so urgent and important parcels are loaded first, while the *sorted order* (deadline, then priority) is used for the priority list.

## 1.3 Algorithm selection

| Sub-problem | Algorithm | Why this one | Time | Space |
|---|---|---|---|---|
| Prioritise parcels | **Merge Sort** | Guaranteed O(n log n), stable, independent of input order | O(n log n) | O(n) |
| Fill the box | **0/1 Knapsack (DP)** | Parcels cannot be split; greedy is not optimal | O(nW) | O(nW) |
| Shortest road path | **Dijkstra (binary heap)** | Distances are non-negative | O((V+E) log V) | O(V) |
| Order of stops | **Nearest-Neighbour TSP** | TSP is NP-hard; fast approximation | O(k²) | O(k) |

## 1.4 How the parts work together

```
parcels.csv ─► Merge Sort ─► sorted parcels ─► Knapsack DP ─► trip 1, trip 2, ...
graph.csv ──────────────────────────────────────────────┐        │ (stops of a trip)
                                                         ▼        ▼
                          Dijkstra from depot + each stop ─► distance table
                                                         ▼
                                  Nearest-Neighbour TSP ─► stop order
                                                         ▼
                              expand hops with Dijkstra predecessors ─► road path
```

For each trip the stops are the destinations of the loaded parcels. Dijkstra is run from the depot and from every stop to get the true shortest road distance between each pair (the *metric closure*). Nearest-Neighbour then works on that complete table, and the final route is expanded back to real road segments.

# 2. Phase 2 – Package Prioritisation and Box Filling

**Sorting.** Parcels are sorted by key `(deadline, −priority, pid)` with Merge Sort. Output for the sample dataset (first rows): P0007, P0014, P0008 (all 4 h) then P0005 (6 h), P0002 (7 h)… (Screenshot 1).

**Knapsack.** With `dp[i][w]` = best score using the first *i* parcels and capacity *w*:

`dp[i][w] = dp[i−1][w]` if `wt_i > w`, else `max(dp[i−1][w], dp[i−1][w−wt_i] + val_i)`

The chosen set is recovered by tracing back from `dp[n][W]`. The DP table is printed by `python main.py --show-dp`.

**Result (sample data, W = 50 kg):** Trip 1 loads 8 parcels, 50/50 kg, score **117** — including every parcel with a deadline ≤ 9 h. A value/weight greedy gets only 112, so the DP is measurably better. Remaining parcels go on Trip 2 (score 20) and Trip 3 (score 2) by repeating the knapsack on what is left.

**Why Merge Sort and not the others?** Insertion sort is O(n²) (4000 parcels: 569 ms vs 8.9 ms). Quick sort is fast on average but O(n²) worst case and not stable. Merge sort has the same cost on every input and keeps equal-key parcels in their original order.

# 3. Phase 3 – Route Maker and Graph Processing

Dijkstra uses a min-heap with lazy deletion of stale entries. A predecessor array `prev` lets us rebuild any path. Nearest-Neighbour starts at the depot, repeatedly moves to the closest unvisited stop, and returns to the depot.

**Sample Trip 1** (stops 1, 2, 4, 6, 7, 9, 10):
- Delivery order: `0 → 4 → 6 → 1 → 9 → 10 → 2 → 7 → 0`
- Road path: `0 → 4 → 6 → 1 → 6 → 9 → 10 → 2 → 10 → 9 → 7 → 3 → 0`
- Route length: **73.9 km** — equal to the brute-force optimum.

Across all three sample trips, the total distance is 180.3 km. On trip 2, NN gives 80.7 km versus the optimal 76.2 km (1.06×).

# 4. Phase 4 – Testing and Performance

## 4.1 Correctness tests (`python -m unittest discover -s tests -v`, 13 tests, all pass)

| Area | What is checked |
|---|---|
| Sorting | Merge/Quick/Insertion all equal Python's `sorted` on 5 random sets; empty and 1-element input; stability and tie-breaking |
| Knapsack | Textbook case (answer 9); DP = brute force on 30 random instances; DP ≥ greedy; capacity 0 and no items; multi-trip plan covers each parcel exactly once, respects capacity, flags over-weight parcels |
| Dijkstra | Hand-computed graph; matches Bellman-Ford on a random 30-node graph; unreachable node → ∞ |
| TSP | Valid tour (starts/ends at depot, visits every stop once); never shorter than brute-force optimum; every hop of expanded path is a real road; no-stop edge case |
| Pipeline | Runs on `sample_*.csv`; every parcel delivered; trip weights ≤ capacity |

## 4.2 Runtime results (`python benchmark.py`; best of 3 runs, ms; raw data in `results/*.csv`)

**Sorting**

| n | Merge | Quick | Insertion |
|---|---|---|---|
| 500 | 0.85 | 1.37 | 8.4 |
| 1000 | 1.87 | 3.18 | 34.6 |
| 2000 | 4.10 | 6.74 | 133.4 |
| 4000 | 8.91 | 14.48 | 569.2 |

Doubling n roughly doubles Merge/Quick but ×4 for Insertion — consistent with O(n log n) vs O(n²).

![Sorting runtime](../results/chart_sorting.png){width=70%}

**Knapsack** – DP time grows linearly in both n (3.3 ms at n=200 → 13.9 ms at n=800) and W (0.75 ms at W=50 → 17.3 ms at W=800), matching O(nW). Greedy is ~100× faster but can give a worse load (112 vs 117 on the sample).

![Knapsack runtime](../results/chart_knapsack.png)

**Graph / route**

| | Result |
|---|---|
| Dijkstra, V=4000, E≈12,000 | 5.4 ms (0.06 ms at V=100) – near-linear growth |
| Distance table + NN, k=160 stops | Dijkstra-from-every-stop 33 ms vs NN 1.0 ms |
| NN quality on 20 random 8-stop instances | mean **1.09×** optimal, worst 1.26× |

![Graph and route runtime](../results/chart_graph.png)

**End-to-end** (capacity 100 kg): from 50 parcels / 20 nodes (≈3 ms) to 800 parcels / 150 nodes (≈297 ms). Knapsack DP dominates (≈203 ms at the largest size), followed by Dijkstra (≈91 ms). Sorting (2 ms) and TSP (<1 ms) are negligible.

![Pipeline runtime](../results/chart_pipeline.png){width=75%}

## 4.3 Optimisation suggestions
1. **Knapsack** is the bottleneck. Use a 1-D rolling array (O(W) memory) when only the value is needed; use NumPy vectorisation for the inner loop; repeated trips could avoid rebuilding the table from scratch.
2. **Dijkstra from every stop** repeats work. Stop early once all stops of the trip are settled, or cache distances between trips (all-pairs for a fixed city map).
3. **Better TSP:** add 2-opt improvement after Nearest-Neighbour, or Christofides (1.5× guarantee) for larger trips.
4. **Deadlines in the route:** the route currently minimises distance only. A time-window variant would check arrival times against deadlines.
5. **Smarter packing:** multi-trip planning is greedy per trip; clustering parcels by region before packing would shorten routes.

# 5. Phase 5 – Demonstration and Result Explanation

Screenshots (in `docs/screenshots/`):

![Screenshot 1 – sample run with DP table](screenshots/01_sample_run.png){width=85%}

![Screenshot 2 – large dataset (200 parcels, 60 nodes)](screenshots/02_large_run.png){width=85%}

![Screenshot 3 – unit tests](screenshots/03_unit_tests.png){width=85%}

**Explanation.** For the sample data, the planner decides that 8 parcels (all the urgent ones) go in the first van load, using the entire 50 kg capacity for the maximum score of 117. It then visits the 7 delivery points in a 73.9 km loop that happens to be optimal. The two remaining loads are packed and routed the same way. Over all 15 parcels the van drives 180.3 km in 3 trips.

# 6. Complexity summary and limitations

| Step | Time | Space |
|---|---|---|
| Merge sort | O(n log n) | O(n) |
| Knapsack DP (per trip) | O(nW) | O(nW) |
| Dijkstra (per source) | O((V+E) log V) | O(V) |
| Distance table for k stops | O(k (V+E) log V) | O(kV) |
| Nearest-Neighbour | O(k²) | O(k) |

**Limitations:** weights and capacity are integers (needed for the DP table); Nearest-Neighbour has no fixed approximation factor for all inputs (measured mean 1.09×); the graph is assumed undirected and connected; deadlines influence the packing through the score, not as hard constraints.

# 7. How to run
See `README.md`. Quick start: `pip install matplotlib`, `python main.py --show-dp`, `python -m unittest discover -s tests -v`, `python benchmark.py`.
