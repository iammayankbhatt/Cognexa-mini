---
id: divide_and_conquer
name: Divide and Conquer
reviewed: false
---

## Overview

Divide and conquer is a strategy for designing algorithms in three steps: divide the problem
into smaller independent subproblems, conquer each subproblem recursively, and combine their
answers. Merge sort, quick sort, binary search, fast exponentiation and closest-pair algorithms
all follow it. It often turns an O(n^2) approach into O(n log n).

## How It Works

The divide step splits the input, usually in half. The conquer step calls the same algorithm on
each part until reaching a base case small enough to solve directly, such as a single element.
The combine step merges the partial answers; its cost often dominates the analysis.

The key requirement is independence: the subproblems must not overlap, so each piece is solved
once. If the same subproblems repeat, dynamic programming is the better fit. To analyse a divide
and conquer algorithm, write its recurrence: `a` subproblems of size `n / b` plus `f(n)` combine
work gives T(n) = aT(n/b) + f(n), which the master theorem solves. Splitting in half with linear
combine work gives O(n log n); splitting in half with constant work and only one recursive call
gives O(log n).

## Example

```python
def max_subarray(a, lo, hi):          # maximum sum of a contiguous slice
    if lo == hi:
        return a[lo]                   # base case: one element
    mid = (lo + hi) // 2
    left = max_subarray(a, lo, mid)    # conquer left half
    right = max_subarray(a, mid + 1, hi)
    best_l, s = float("-inf"), 0       # combine: best sum crossing mid
    for i in range(mid, lo - 1, -1):
        s += a[i]
        best_l = max(best_l, s)
    best_r, s = float("-inf"), 0
    for i in range(mid + 1, hi + 1):
        s += a[i]
        best_r = max(best_r, s)
    return max(left, right, best_l + best_r)

data = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
assert max_subarray(data, 0, len(data) - 1) == 6
print(max_subarray(data, 0, len(data) - 1))
```

## Common Mistakes

- Forgetting the base case or splitting so one side is empty forever:

```text
RecursionError: maximum recursion depth exceeded
```

- Ignoring answers that cross the split, like the middle-crossing subarray above.
- Using divide and conquer on overlapping subproblems and getting exponential time.

## Builds On

Divide and conquer builds on **recursion** and **recurrence relations**. Recursion is the
mechanism for the conquer step: each half is solved by calling the same function with a smaller
range, and the base case `lo == hi` stops it. Recurrence relations are how you predict the cost:
`max_subarray` is T(n) = 2T(n/2) + O(n), which solves to O(n log n).
