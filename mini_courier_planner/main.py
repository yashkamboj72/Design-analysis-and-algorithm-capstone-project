"""Mini-Courier Planner - command line demo.

Usage:
    python main.py                                  # small sample dataset
    python main.py --dataset large --capacity 100   # larger dataset
    python main.py --parcels my_p.csv --graph my_g.csv --capacity 60
"""
import argparse
from courier.models import load_parcels, load_graph
from courier.planner import run_pipeline
from courier.knapsack import knapsack_greedy, knapsack_dp
from courier.graph import distance_table, tsp_bruteforce


def line(ch="=", n=72):
    print(ch * n)


def main():
    ap = argparse.ArgumentParser(description="Mini-Courier Planner")
    ap.add_argument("--dataset", choices=["sample", "large"], default="sample")
    ap.add_argument("--parcels"); ap.add_argument("--graph")
    ap.add_argument("--capacity", type=int, default=50, help="van capacity (kg)")
    ap.add_argument("--depot", type=int, default=0)
    ap.add_argument("--max-trips", type=int, default=None)
    ap.add_argument("--show-dp", action="store_true", help="print DP table (trip 1)")
    a = ap.parse_args()

    pf = a.parcels or f"data/{a.dataset}_parcels.csv"
    gf = a.graph or f"data/{a.dataset}_graph.csv"
    parcels = load_parcels(pf)
    n, adj = load_graph(gf)

    line(); print(" MINI-COURIER PLANNER"); line()
    print(f"Parcels: {len(parcels)} | Graph nodes: {n} | "
          f"Depot: {a.depot} | Van capacity: {a.capacity} kg")

    res = run_pipeline(parcels, adj, a.capacity, a.depot, a.max_trips)

    line("-"); print("PHASE 2a - PARCELS SORTED BY URGENCY (Merge Sort)"); line("-")
    print(f"{'#':>3} {'Parcel':<7} {'Dest':>4} {'Wt(kg)':>6} {'Prio':>4} {'Score':>5} {'Deadline(h)':>11}")
    for i, p in enumerate(res["sorted"][:15], 1):
        print(f"{i:>3} {p.pid:<7} {p.dest:>4} {p.weight:>6} {p.priority:>4} {p.score:>5} {p.deadline:>11}")
    if len(res["sorted"]) > 15:
        print(f"    ... {len(res['sorted']) - 15} more")

    line("-"); print("PHASE 2b - PACKING PLAN (0/1 Knapsack DP)"); line("-")
    for i, t in enumerate(res["trips"], 1):
        print(f"Trip {i}: {len(t['parcels'])} parcels, weight {t['weight']}/{a.capacity} kg, "
              f"total score {t['value']}")
        print("   " + ", ".join(p.pid for p in t["parcels"]))
    if res["left"]:
        print(f"Not scheduled (max-trips reached): {len(res['left'])} parcels")
    if res["unloadable"]:
        print("Too heavy for van:", ", ".join(p.pid for p in res["unloadable"]))

    if res["trips"]:
        first = res["trips"][0]
        sp = [p for p in res["sorted"] if p.weight <= a.capacity]
        g_val, _ = knapsack_greedy(sp, a.capacity)
        print(f"\nTrip-1 check: DP score = {first['value']}  vs  greedy = {g_val}"
              f"  (DP is always >= greedy)")
        if a.show_dp:
            _, _, dp = knapsack_dp(sp, a.capacity)
            print("\nDP table (rows = first i parcels, cols = capacity 0..{}, step 5):".format(a.capacity))
            cols = list(range(0, a.capacity + 1, 5))
            print("      " + " ".join(f"{c:>3}" for c in cols))
            for i in range(min(len(dp), 11)):
                print(f"i={i:<3} " + " ".join(f"{dp[i][c]:>3}" for c in cols))

    line("-"); print("PHASE 3 - ROUTES (Dijkstra + Nearest-Neighbour TSP)"); line("-")
    for i, t in enumerate(res["trips"], 1):
        print(f"Trip {i}: stops = {t['stops']}")
        print("   Delivery order : " + " -> ".join(map(str, t["order"])))
        print("   Road path      : " + " -> ".join(map(str, t["full_path"])))
        print(f"   Route length   : {t['length']:.1f} km")
        if len(t["stops"]) <= 8:
            table = distance_table(adj, [a.depot] + t["stops"])
            _, opt = tsp_bruteforce(a.depot, t["stops"], table)
            print(f"   Optimal (brute force): {opt:.1f} km -> NN is "
                  f"{t['length']/opt:.2f}x optimal")
    total = sum(t["length"] for t in res["trips"])
    print(f"\nTotal distance, all trips: {total:.1f} km")

    line("-"); print("PHASE 4 - RUNTIME OF MAJOR STEPS"); line("-")
    for k, v in res["times"].items():
        print(f"  {k:<10} {v*1000:9.3f} ms")
    line()


if __name__ == "__main__":
    main()
