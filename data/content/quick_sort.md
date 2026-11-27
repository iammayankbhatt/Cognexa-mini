---
id: quick_sort
name: Quick Sort
reviewed: false
---

## Overview

Quick sort is a divide-and-conquer sort that partitions the array around a pivot: everything
smaller goes to the left, everything larger to the right, and then each side is sorted
recursively. It runs in O(n log n) on average, sorts in place, and is usually the fastest
comparison sort in practice, but a bad pivot choice degrades it to O(n^2).

## How It Works

Choose a pivot. Partition so that the pivot ends up in its final sorted position with smaller
elements before it and larger elements after it. Recursively sort the two sides. No combine step
is needed because partitioning already placed everything correctly relative to the pivot.

The Lomuto partition scheme keeps a boundary index `i`: scanning `j` from left to right, every
element smaller than the pivot is swapped to position `i`, which then advances. Finally the pivot
is swapped into `i`. If pivots split the array roughly in half, the recursion is log n deep and
the total cost is O(n log n). If the pivot is always the smallest or largest element, as happens
when choosing the last element of already sorted data, one side is empty every time and the cost
becomes O(n^2). Picking a random pivot makes that worst case very unlikely.

## Example

```python
import random

def partition(a, lo, hi):
    p = random.randint(lo, hi)
    a[p], a[hi] = a[hi], a[p]         # random pivot moved to the end
    pivot, i = a[hi], lo
    for j in range(lo, hi):
        if a[j] < pivot:
            a[i], a[j] = a[j], a[i]
            i += 1
    a[i], a[hi] = a[hi], a[i]         # pivot lands in final position
    return i

def quick_sort(a, lo=0, hi=None):
    if hi is None:
        hi = len(a) - 1
    if lo < hi:
        p = partition(a, lo, hi)
        quick_sort(a, lo, p - 1)
        quick_sort(a, p + 1, hi)
    return a

data = [9, 4, 7, 1, 8, 2, 2]
assert quick_sort(data[:]) == sorted(data)
assert quick_sort(list(range(500))) == list(range(500))
print(quick_sort(data[:]))
```

## Common Mistakes

- Always using the last element as pivot on sorted input, giving O(n^2) time and recursion depth
  n, which can crash:

```text
RecursionError: maximum recursion depth exceeded in comparison
```

- Recursing on `(lo, p)` instead of `(lo, p - 1)`, so the pivot is re-sorted forever.
- Expecting quick sort to be stable; partition swaps reorder equal elements.

## Builds On

Quick sort builds on **divide and conquer** and **elementary sorts**. Divide and conquer explains
the recursion on two sides and why balanced splits give O(n log n) while lopsided splits give
O(n^2). Elementary sorts contribute the swap-based, in-place style and the stability concept. The
partition loop itself is a two-pointer scan, which is why the two techniques are related.
