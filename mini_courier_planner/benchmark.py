"""Phase 4 - performance testing. Produces results/*.csv and results/*.png.

    python benchmark.py
"""
import csv, os, random, time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from courier.models import generate_parcels, generate_graph, build_adjacency
from courier.sorting import merge_sort, quick_sort, insertion_sort
from courier.knapsack import knapsack_dp, knapsack_greedy
from courier.graph import dijkstra, distance_table, nearest_neighbor_tsp, tsp_bruteforce
from courier.planner import run_pipeline

os.makedirs("results", exist_ok=True)


def best_of(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t = time.perf_counter(); fn(); best = min(best, time.perf_counter() - t)
    return best * 1000  # ms


def save(name, header, rows):
    with open(f"results/{name}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)


def style(ax, title, xl, yl, logy=False):
    ax.set_title(title, fontsize=12, fontweight="bold"); ax.set_xlabel(xl); ax.set_ylabel(yl)
    ax.grid(alpha=.3)
    if logy: ax.set_yscale("log")
    ax.legend()


# ---- 1. sorting comparison -------------------------------------------------
sizes = [100, 500, 1000, 2000, 4000]
rows = []
for n in sizes:
    ps = generate_parcels(n, 50, 1)
    rows.append([n] + [round(best_of(lambda f=f: f(ps)), 3) for f in (merge_sort, quick_sort, insertion_sort)]
                + [round(best_of(lambda: sorted(ps, key=lambda p: (p.deadline, -p.priority, p.pid))), 3)])
save("sorting", ["n", "merge_ms", "quick_ms", "insertion_ms", "python_sorted_ms"], rows)
fig, ax = plt.subplots(figsize=(7, 4.5))
for i, (lab, m) in enumerate([("Merge sort  O(n log n)", "o-"), ("Quick sort  O(n log n) avg", "s-"),
                              ("Insertion sort  O(n^2)", "^-")], 1):
    ax.plot(sizes, [r[i] for r in rows], m, label=lab)
style(ax, "Parcel sorting runtime", "Number of parcels (n)", "Time (ms)")
fig.tight_layout(); fig.savefig("results/chart_sorting.png", dpi=150); plt.close(fig)

# ---- 2. knapsack: DP vs greedy, scaling in n and in W -----------------------
rows = []
for n in [50, 100, 200, 400, 800]:
    ps = generate_parcels(n, 50, 2); cap = 200
    dp_v = knapsack_dp(ps, cap)[0]; gr_v = knapsack_greedy(ps, cap)[0]
    rows.append([n, cap, round(best_of(lambda: knapsack_dp(ps, cap)), 3),
                 round(best_of(lambda: knapsack_greedy(ps, cap)), 3), dp_v, gr_v])
save("knapsack_vs_n", ["n", "W", "dp_ms", "greedy_ms", "dp_value", "greedy_value"], rows)
rows_w = []
for cap in [50, 100, 200, 400, 800]:
    ps = generate_parcels(200, 50, 2)
    rows_w.append([200, cap, round(best_of(lambda: knapsack_dp(ps, cap)), 3)])
save("knapsack_vs_W", ["n", "W", "dp_ms"], rows_w)

fig, axs = plt.subplots(1, 2, figsize=(12, 4.5))
axs[0].plot([r[0] for r in rows], [r[2] for r in rows], "o-", label="DP  O(nW)")
axs[0].plot([r[0] for r in rows], [r[3] for r in rows], "s-", label="Greedy  O(n log n)")
style(axs[0], "Knapsack runtime vs n (W = 200 kg)", "Parcels (n)", "Time (ms)")
axs[1].plot([r[1] for r in rows_w], [r[2] for r in rows_w], "o-", label="DP, n = 200")
style(axs[1], "Knapsack DP runtime vs capacity W", "Capacity W (kg)", "Time (ms)")
fig.tight_layout(); fig.savefig("results/chart_knapsack.png", dpi=150); plt.close(fig)

# ---- 3. graph: Dijkstra scaling + NN TSP quality -----------------------------
rows = []
for v in [100, 500, 1000, 2000, 4000]:
    adj = build_adjacency(v, generate_graph(v, 3))
    e = sum(len(a) for a in adj) // 2
    rows.append([v, e, round(best_of(lambda: dijkstra(adj, 0)), 3)])
save("dijkstra", ["V", "E", "ms"], rows)

tsp_rows = []
for k in [5, 10, 20, 40, 80, 160]:
    adj = build_adjacency(300, generate_graph(300, 4))
    stops = random.Random(k).sample(range(1, 300), k)
    table = distance_table(adj, [0] + stops)
    tsp_rows.append([k, round(best_of(lambda: distance_table(adj, [0] + stops)), 3),
                     round(best_of(lambda: nearest_neighbor_tsp(0, stops, table)), 3)])
save("tsp_scaling", ["stops", "dijkstra_all_ms", "nn_tsp_ms"], tsp_rows)

ratios = []
for seed in range(20):
    adj = build_adjacency(40, generate_graph(40, seed))
    stops = random.Random(seed).sample(range(1, 40), 8)
    table = distance_table(adj, [0] + stops)
    _, L = nearest_neighbor_tsp(0, stops, table)
    _, opt = tsp_bruteforce(0, stops, table)
    ratios.append(round(L / opt, 3))
save("tsp_quality", ["trial", "nn_over_optimal"], [[i + 1, r] for i, r in enumerate(ratios)])

fig, axs = plt.subplots(1, 3, figsize=(17, 4.5))
axs[0].plot([r[0] for r in rows], [r[2] for r in rows], "o-", label="Dijkstra (heap)")
style(axs[0], "Dijkstra runtime vs graph size", "Nodes V (E ~ 3V)", "Time (ms)")
axs[1].plot([r[0] for r in tsp_rows], [r[1] for r in tsp_rows], "o-", label="Dijkstra from every stop")
axs[1].plot([r[0] for r in tsp_rows], [r[2] for r in tsp_rows], "s-", label="Nearest-neighbour  O(k^2)")
style(axs[1], "Route building vs number of stops (V=300)", "Stops (k)", "Time (ms)", logy=True)
axs[2].bar(range(1, 21), ratios, color="#4c78a8", label="NN length / optimal")
axs[2].axhline(1, color="k", lw=1)
axs[2].set_ylim(0.9, max(ratios) + .1)
style(axs[2], f"TSP quality, 8 stops (mean {sum(ratios)/len(ratios):.3f}x)", "Random test", "Ratio")
fig.tight_layout(); fig.savefig("results/chart_graph.png", dpi=150); plt.close(fig)

# ---- 4. end-to-end pipeline: which step dominates? -----------------------------
rows = []
for n_par, n_nodes in [(50, 20), (100, 40), (200, 60), (400, 100), (800, 150)]:
    ps = generate_parcels(n_par, n_nodes, 9)
    adj = build_adjacency(n_nodes, generate_graph(n_nodes, 9))
    runs = [run_pipeline(ps, adj, 100)["times"] for _ in range(3)]
    avg = {k: sum(r[k] for r in runs) / 3 * 1000 for k in runs[0]}
    rows.append([n_par, n_nodes] + [round(avg[k], 3) for k in ("sorting", "knapsack", "dijkstra", "tsp")])
save("pipeline", ["parcels", "nodes", "sorting_ms", "knapsack_ms", "dijkstra_ms", "tsp_ms"], rows)

fig, ax = plt.subplots(figsize=(9, 5))
labels = [f"{r[0]} parcels\n{r[1]} nodes" for r in rows]
bottom = [0] * len(rows)
for j, (name, col) in enumerate([("Sorting", "#4c78a8"), ("Knapsack DP", "#f58518"),
                                 ("Dijkstra", "#54a24b"), ("NN-TSP", "#b279a2")]):
    vals = [r[2 + j] for r in rows]
    ax.bar(labels, vals, bottom=bottom, label=name, color=col)
    bottom = [b + v for b, v in zip(bottom, vals)]
style(ax, "End-to-end pipeline runtime by step (capacity 100 kg)", "Dataset size", "Time (ms)")
fig.tight_layout(); fig.savefig("results/chart_pipeline.png", dpi=150); plt.close(fig)

print("Done. See results/")
for f in sorted(os.listdir("results")):
    print(" ", f)
