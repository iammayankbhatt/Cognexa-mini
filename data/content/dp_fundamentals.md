---
id: dp_fundamentals
name: Dynamic Programming Fundamentals
reviewed: false
---

## Overview

Dynamic programming (DP) solves problems whose recursive solution keeps solving the same
subproblems again. It stores each subproblem's answer the first time and reuses it, often turning
exponential time into polynomial time. Classic DP problems include Fibonacci, climbing stairs,
coin change, longest common subsequence, edit distance and knapsack.

## How It Works

DP applies when a problem has optimal substructure (the answer is built from answers to smaller
subproblems) and overlapping subproblems (the same smaller subproblems recur). Start by writing
the recursive relation, for example `ways(n) = ways(n - 1) + ways(n - 2)` for climbing stairs.

Top-down DP, or memoisation, keeps that recursive function but caches results in a dict or with
`functools.lru_cache`, so each subproblem is computed once. Bottom-up DP, or tabulation, fills an
array from the smallest subproblems upward, so there is no recursion and no depth limit. The time
is roughly the number of subproblems times the work per subproblem; naive Fibonacci drops from
O(2^n) to O(n). When each entry only depends on the last few, you can keep just those values and
cut space to O(1).

## Example

```python
from functools import lru_cache

@lru_cache(maxsize=None)
def fib_memo(n):                      # top-down
    return n if n < 2 else fib_memo(n - 1) + fib_memo(n - 2)

def min_coins(coins, amount):         # bottom-up table
    INF = float("inf")
    best = [0] + [INF] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and best[a - c] + 1 < best[a]:
                best[a] = best[a - c] + 1
    return best[amount] if best[amount] != INF else -1

assert fib_memo(80) == 23416728348467685
assert min_coins([1, 3, 4], 6) == 2           # 3 + 3, where greedy gives 3 coins
assert min_coins([2], 3) == -1
print(fib_memo(80), min_coins([1, 3, 4], 6))
```

## Common Mistakes

- Memoising with a mutable default dict shared across unrelated calls, or caching on arguments
  that are lists: `TypeError: unhashable type: 'list'`.
- Deep top-down recursion on large `n`:

```text
RecursionError: maximum recursion depth exceeded
```

  Switch to a bottom-up table.
- Wrong table size or base case, such as `[INF] * amount`, causing `IndexError`.

## Builds On

DP builds on **recursion** and **dynamic arrays**. The recurrence is a recursive definition, and
top-down DP is literally a recursive function with a cache, so recursion and its depth limit come
first. Bottom-up DP stores answers in a table, a dynamic array such as `best` indexed by
subproblem, and relies on O(1) indexing to read earlier answers.
