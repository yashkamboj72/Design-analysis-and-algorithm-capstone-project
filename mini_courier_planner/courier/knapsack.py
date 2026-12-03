"""Phase 2b: Box filling with 0/1 Knapsack (Dynamic Programming).

Each parcel is either loaded or not (0/1). Capacity = van load limit in kg,
item weight = parcel weight, item value = parcel score (priority + urgency bonus).

    dp[i][w] = max score using the first i parcels with capacity w
    dp[i][w] = dp[i-1][w]                                   if wt_i > w
             = max(dp[i-1][w], dp[i-1][w-wt_i] + val_i)     otherwise

Time O(n*W), space O(n*W) (full table kept so the chosen set can be traced back).
"""
from itertools import combinations


def knapsack_dp(parcels, capacity):
    """Return (best_value, chosen_parcels, dp_table)."""
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        wt, val = parcels[i - 1].weight, parcels[i - 1].score
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]
            if wt <= w and dp[i - 1][w - wt] + val > dp[i][w]:
                dp[i][w] = dp[i - 1][w - wt] + val
    # traceback
    chosen, w = [], capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(parcels[i - 1])
            w -= parcels[i - 1].weight
    chosen.reverse()
    return dp[n][capacity], chosen, dp


def knapsack_greedy(parcels, capacity):
    """Value/weight greedy - fast but NOT optimal (used for comparison)."""
    total_v, total_w, chosen = 0, 0, []
    for p in sorted(parcels, key=lambda p: p.score / p.weight, reverse=True):
        if total_w + p.weight <= capacity:
            chosen.append(p); total_w += p.weight; total_v += p.score
    return total_v, chosen


def knapsack_bruteforce(parcels, capacity):
    """Exhaustive O(2^n) check used only in tests (n <= ~15)."""
    best = 0
    for r in range(len(parcels) + 1):
        for combo in combinations(parcels, r):
            if sum(p.weight for p in combo) <= capacity:
                best = max(best, sum(p.score for p in combo))
    return best


def plan_trips(sorted_parcels, capacity, max_trips=None):
    """Repeat the knapsack on the remaining parcels to build several trips.

    Parcels arrive already sorted by urgency, so on equal value the DP's
    tie-breaking (traceback prefers earlier items skipped) is deterministic.
    Parcels heavier than the van capacity can never be loaded and are returned
    in `unloadable`.
    """
    remaining = [p for p in sorted_parcels if p.weight <= capacity]
    unloadable = [p for p in sorted_parcels if p.weight > capacity]
    trips = []
    while remaining and (max_trips is None or len(trips) < max_trips):
        value, chosen, _ = knapsack_dp(remaining, capacity)
        if not chosen:
            break
        trips.append((value, chosen))
        ids = {p.pid for p in chosen}
        remaining = [p for p in remaining if p.pid not in ids]
    return trips, remaining, unloadable
