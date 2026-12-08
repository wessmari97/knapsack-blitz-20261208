# 0/1 Knapsack Blitz - exact solver (Python 3.13, standard library only).
#
# Reads one batch file from /input/<id>.in and writes one answer per case to
# /output/<id>.out.  Input format: first line T; per case a line "N W" then
# N lines "weight value".  The answer per case is the exact maximum total
# value of a subset of the items whose total weight is at most W.
#
# Every case is guaranteed to meet at least one of four bounds, and this
# program picks, per case, a method that is fast under a bound the case
# meets:
#   * all usable items fit (total usable weight <= W): answer is the sum of
#     the usable values;
#   * n * W small: dynamic programming over capacities;
#   * n * (total usable value) small: dynamic programming over values
#     (storing the minimum weight that reaches each value);
#   * n <= 30: meet in the middle over the two halves of the item list.
# Items heavier than W can never be taken, and items of value 0 never change
# the optimum, so both are dropped before solving.

import os
import sys
from bisect import bisect_right

# The harness mounts the test's directory at /input and the answers
# directory at /output and also names both in the environment; the
# environment wins when present, the mount paths are the fallback.
INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

# Above this many DP cells a meet-in-the-middle split (only used when the
# case has at most 30 usable items) is cheaper than either DP.
MITM_CELL_LIMIT = 120000

# A DP table is only built when its dimension stays under this many cells.
# The stated bounds keep every real case at or below 2,000,000 cells, so
# this limit is a safety net, never the deciding factor on a legal case.
DP_ARRAY_LIMIT = 4000000


def solve_dp_capacity(items, cap):
    """Exact knapsack by DP over capacities.

    items is a list of (weight, value) pairs with 1 <= weight <= cap.
    dp[c] holds the best value achievable with total weight exactly c, or
    -1 when weight c cannot be formed; each item is applied against a
    snapshot of the previous row, so every item is used at most once.  The
    answer is the best entry over all weights up to cap.
    """
    dp = [-1] * (cap + 1)
    dp[0] = 0
    hi = 0  # largest total weight reachable so far
    for wi, vi in items:
        nhi = hi + wi
        if nhi > cap:
            nhi = cap
        # New row segment for weights wi..nhi: keep the old value or take
        # this item on top of the best value for the remaining weight.
        src = dp[: nhi - wi + 1]
        dst = dp[wi : nhi + 1]
        dp[wi : nhi + 1] = [
            base + vi if base >= 0 and base + vi > old else old
            for old, base in zip(dst, src)
        ]
        hi = nhi
    return max(dp)


def solve_dp_value(items, cap, total_value):
    """Exact knapsack by DP over values.

    dp[v] holds the minimum total weight achieving value exactly v (or a
    huge sentinel when v is unreachable).  The answer is the largest v with
    dp[v] <= cap.
    """
    inf = 1 << 62
    dp = [inf] * (total_value + 1)
    dp[0] = 0
    hi = 0  # largest value reachable so far
    for wi, vi in items:
        if vi == 0:
            continue
        nhi = hi + vi
        if nhi > total_value:
            nhi = total_value
        src = dp[: nhi - vi + 1]
        dst = dp[vi : nhi + 1]
        dp[vi : nhi + 1] = [
            old if old <= base + wi else base + wi
            for old, base in zip(dst, src)
        ]
        hi = nhi
    ans = hi
    while dp[ans] > cap:
        ans -= 1
    return ans


def _pareto_pairs(pairs):
    """Drop dominated (weight, value) pairs.

    After sorting by weight (ties: larger value first), a pair survives only
    when its value beats every lighter pair's value, so the survivors have
    strictly increasing weights and values.
    """
    pairs.sort(key=lambda pair: (pair[0], -pair[1]))
    kept = []
    best = -1
    for w, v in pairs:
        if v > best:
            kept.append((w, v))
            best = v
    return kept


def _subset_pairs(items, cap):
    """All nondominated (weight, value) subset sums of items within cap."""
    pairs = [(0, 0)]
    for wi, vi in items:
        pairs += [
            (w + wi, v + vi) for w, v in pairs if w + wi <= cap
        ]
    return _pareto_pairs(pairs)


def solve_meet_in_the_middle(items, cap):
    """Exact knapsack by splitting the items in two halves.

    Every subset of the second half is summarised by its nondominated
    (weight, value) pairs; for each subset of the first half, the best
    partner in the second half is found by binary search on weight.
    """
    half = len(items) // 2
    left = _subset_pairs(items[:half], cap)
    right = _subset_pairs(items[half:], cap)
    right_weights = [w for w, _ in right]
    best = 0
    for w, v in left:
        room = cap - w
        idx = bisect_right(right_weights, room) - 1
        if idx >= 0:
            total = v + right[idx][1]
            if total > best:
                best = total
    return best


def solve_pair_list(items, cap):
    """Exact knapsack by maintaining the nondominated (weight, value)
    frontier of all subset sums, item by item.  Used only as a fallback for
    shapes outside the four stated bounds, where its frontier stays small;
    the frontier's last pair carries the optimum."""
    pairs = [(0, 0)]
    for wi, vi in items:
        grown = [(w + wi, v + vi) for w, v in pairs if w + wi <= cap]
        pairs = _pareto_pairs(pairs + grown)
    return pairs[-1][1]


def solve_case(items, cap):
    """Solve one case.  items holds only usable items (weight <= cap) with
    value > 0; the caller has already handled the empty case."""
    n = len(items)
    total_weight = 0
    total_value = 0
    for wi, vi in items:
        total_weight += wi
        total_value += vi
    # Bound (4): everything usable fits, so take it all.
    if total_weight <= cap:
        return total_value
    cap_cost = n * (cap + 1)
    val_cost = n * (total_value + 1)
    # Bound (3): few items and both DPs expensive -> meet in the middle.
    if n <= 30 and cap_cost > MITM_CELL_LIMIT and val_cost > MITM_CELL_LIMIT:
        return solve_meet_in_the_middle(items, cap)
    # Bounds (1) and (2): run the cheaper DP whose table fits the limit.
    # (cap_cost <= val_cost means cap <= total_value, so when the cheaper
    # table is over the limit the other one is too.)
    if cap_cost <= val_cost and cap <= DP_ARRAY_LIMIT:
        return solve_dp_capacity(items, cap)
    if val_cost < cap_cost and total_value <= DP_ARRAY_LIMIT:
        return solve_dp_value(items, cap, total_value)
    # Out-of-spec shapes (no stated bound met) still get an exact answer:
    # meet in the middle while the item count allows it, else the pair-list
    # method below, whose frontier stays small on structured inputs.
    if n <= 40:
        return solve_meet_in_the_middle(items, cap)
    if cap <= DP_ARRAY_LIMIT:
        return solve_dp_capacity(items, cap)
    if total_value <= DP_ARRAY_LIMIT:
        return solve_dp_value(items, cap, total_value)
    return solve_pair_list(items, cap)


def main():
    names = [name for name in os.listdir(INPUT_DIR) if name.endswith(".in")]
    if not names:
        return
    in_name = names[0]
    test_id = in_name[:-3]
    with open(os.path.join(INPUT_DIR, in_name), "rb") as fh:
        numbers = list(map(int, fh.read().split()))
    pos = 0
    t = numbers[pos]
    pos += 1
    answers = []
    for _ in range(t):
        n_items = numbers[pos]
        cap = numbers[pos + 1]
        pos += 2
        items = []
        total_value_all = 0
        for _ in range(n_items):
            wi = numbers[pos]
            vi = numbers[pos + 1]
            pos += 2
            if wi <= cap and vi > 0:
                items.append((wi, vi))
        if not items:
            answers.append("0")
        else:
            answers.append(str(solve_case(items, cap)))
    out_path = os.path.join(OUTPUT_DIR, test_id + ".out")
    with open(out_path, "w") as fh:
        fh.write("\n".join(answers))
        fh.write("\n")


if __name__ == "__main__":
    main()
