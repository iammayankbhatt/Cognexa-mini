---
id: recurrence_relations
name: Recurrence Relations
reviewed: false
---

## Overview

A recurrence relation expresses the running time of a recursive algorithm in terms of its
running time on smaller inputs. Merge sort satisfies T(n) = 2T(n/2) + O(n): two half-size
subproblems plus linear merging work. Solving a recurrence turns that self-referential
description into a closed form like O(n log n), which is how we analyse every recursive and
divide-and-conquer algorithm.

## How It Works

Write one term per recursive call and one term for the work done outside the calls. Then
solve it. The recursion tree method draws the calls as a tree and sums the work level by level:
for 2T(n/2) + n every level does n work and there are log2(n) levels, so the total is n log n.

The master theorem handles T(n) = aT(n/b) + O(n^d) directly. If d > log_b(a) the top level
dominates: O(n^d). If d = log_b(a) every level is equal: O(n^d log n). If d < log_b(a) the
leaves dominate: O(n^(log_b a)). Linear recurrences need a different approach: T(n) = T(n-1) +
O(1) is O(n), and T(n) = 2T(n-1) + O(1), the shape of naive Fibonacci, is O(2^n).

## Example

```python
calls = 0

def fib(n):                  # T(n) = T(n-1) + T(n-2) + O(1): exponential
    global calls
    calls += 1
    return n if n < 2 else fib(n - 1) + fib(n - 2)

def binary_search(a, t, lo, hi):   # T(n) = T(n/2) + O(1): O(log n)
    if lo > hi:
        return -1
    mid = (lo + hi) // 2
    if a[mid] == t:
        return mid
    if a[mid] < t:
        return binary_search(a, t, mid + 1, hi)
    return binary_search(a, t, lo, mid - 1)

assert fib(20) == 6765 and calls == 21891
a = list(range(0, 100, 3))
assert binary_search(a, 27, 0, len(a) - 1) == 9
print(calls)
```

## Common Mistakes

- Writing T(n) = T(n/2) + n for merge sort instead of 2T(n/2) + n, which drops a recursive call.
- Applying the master theorem to subtract-style recurrences like T(n) = T(n-1) + n; it only
  covers division by a constant `b`.
- Forgetting the cost of slicing, which adds O(n) to each level.

```text
fib(40) takes many seconds: about 3.3 * 10^8 calls
```

## Builds On

Recurrence relations build on **recursion** and **time complexity**. Recursion supplies the
structure: each recursive call in the code becomes a T(...) term, and the base case becomes the
starting value. Time complexity supplies the cost of the non-recursive work and the Big-O rules
used to simplify the final sum.
