---
id: binary_search
name: Binary Search
reviewed: false
---

## Overview

Binary search finds a target in a sorted array by repeatedly comparing it with the middle
element and discarding the half that cannot contain it. Each comparison halves the search
range, so it needs only O(log n) steps: about 20 comparisons for a million elements. Beyond
plain lookup, the same idea finds insertion points, first and last occurrences, and answers
"smallest value that works" questions.

## How It Works

Keep two indices, `lo` and `hi`, marking the range that may still contain the target. While
`lo <= hi`, compute `mid = (lo + hi) // 2`. If `a[mid]` equals the target, you are done. If it
is smaller, the target can only be to the right, so set `lo = mid + 1`; otherwise set
`hi = mid - 1`. When `lo > hi` the range is empty and the target is absent.

Correctness rests on an invariant: if the target exists, it is always inside `[lo, hi]`. The
`+ 1` and `- 1` matter: they guarantee the range shrinks every iteration. The input must be
sorted; on unsorted data binary search silently returns wrong answers. Python's `bisect` module
provides tested versions, such as `bisect_left` for the first position where a value could be
inserted.

## Example

```python
import bisect

def binary_search(a, target):
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] == target:
            return mid
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1

a = [2, 5, 8, 12, 16, 23, 38]
assert binary_search(a, 23) == 5
assert binary_search(a, 7) == -1
assert bisect.bisect_left(a, 12) == 3
print(binary_search(a, 23))
```

## Common Mistakes

- Writing `lo = mid` or `hi = mid` with a `lo <= hi` loop: when `lo == hi` the range never
  shrinks and the program hangs until interrupted with `KeyboardInterrupt`.
- Using `hi = len(a)` with `while lo <= hi`, which reads one past the end:

```text
IndexError: list index out of range
```

- Running binary search on unsorted data.
- Returning `mid` from the wrong branch when searching for a first occurrence.

## Builds On

Binary search builds on **arrays** and **time complexity**. It depends on O(1) indexing:
jumping straight to `a[mid]` is only cheap because the data is a contiguous array; on a linked
list the same algorithm would be O(n). Time complexity explains the payoff: halving the range
each step gives about log2(n) iterations, the O(log n) behaviour that makes it worth requiring
sorted input.
