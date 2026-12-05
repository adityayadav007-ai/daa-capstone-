"""Phase 2b - Box filling with 0/1 Knapsack (Dynamic Programming).

Choose the set of parcels that maximises total value without exceeding
the vehicle capacity. Each parcel is taken whole or not at all.

Time  : O(n * W)      n = parcels, W = capacity
Space : O(n * W)      full table kept so we can trace back the chosen parcels
"""


def knapsack_dp(parcels, capacity):
    """Return (best_value, selected_parcels, dp_table).

    dp[i][w] = best value using the first i parcels with capacity w.
    """
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        p = parcels[i - 1]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]                       # skip parcel i
            if p.weight <= w:                              # or take it
                dp[i][w] = max(dp[i][w], dp[i - 1][w - p.weight] + p.value)

    # Trace back to find which parcels were taken
    selected, w = [], capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            p = parcels[i - 1]
            selected.append(p)
            w -= p.weight
    selected.reverse()
    return dp[n][capacity], selected, dp


def format_dp_table(parcels, dp, max_cols=None):
    """Pretty-print the DP table (rows = parcels, columns = capacity)."""
    cols = len(dp[0]) if max_cols is None else min(len(dp[0]), max_cols)
    header = "parcel  \\ cap " + " ".join(f"{w:4d}" for w in range(cols))
    lines = [header, "-" * len(header)]
    for i, row in enumerate(dp):
        label = "(none)  " if i == 0 else f"{parcels[i-1].parcel_id:<8}"
        lines.append(f"{label}      " + " ".join(f"{v:4d}" for v in row[:cols]))
    return "\n".join(lines)
