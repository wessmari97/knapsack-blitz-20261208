# knapsack-blitz-20261208

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/wessmari97/knapsack-blitz-20261208/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/wessmari97/knapsack-blitz-20261208/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in Python 3.13 (standard library only), built for make.fun's "0/1 Knapsack Blitz: Fastest Solver Wins" bounty. It reads a batch of cases from `/input/<id>.in` — first line T, then per case a line `N W` and N lines of `weight value` — and writes the exact maximum total value per case to `/output/<id>.out`.

Every case is guaranteed to meet at least one of four bounds, and the solver picks a fast exact method per case:

- **Everything fits** — the usable items' total weight is at most W: the answer is their total value.
- **DP over capacities** — when n × W is small: a one-row DP with exact-weight semantics, applied item by item against a snapshot of the previous row in a single list comprehension per item.
- **DP over values** — when n × (total value) is small: minimum weight per achievable value, same snapshot technique.
- **Meet in the middle** — when n ≤ 30 and both DPs are expensive: nondominated subset sums of each half, combined by binary search.
- A nondominated pair-list frontier method remains as an exact fallback for shapes outside the stated bounds.

Items heavier than the capacity and items of value 0 are dropped before solving; parsing is a single `map(int, data.split())` pass over the whole file.

## Run it

```sh
mkdir -p /input /output   # place a batch file at /input/<id>.in
python3 main.py           # writes /output/<id>.out
```

---

<sub>Entered on [make.fun](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
