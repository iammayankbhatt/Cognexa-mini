---
id: merge_sort
name: Merge Sort
reviewed: false
---

## Overview

Merge sort is a divide-and-conquer sorting algorithm that guarantees O(n log n) time on every
input. It splits the array in half, sorts each half recursively and merges the two sorted halves
into one. It is stable, predictable and the basis of external sorting for data too large for
memory; Python's built-in sort (Timsort) is a merge sort hybrid.

## How It Works

Divide: split the array at the middle. Conquer: recursively merge sort both halves; an array of
length 0 or 1 is already sorted. Combine: merge the two sorted halves by keeping an index into
each and repeatedly copying the smaller front element into the output. When one half runs out,
copy the rest of the other.

The merge step takes O(n) time and O(n) extra space for the output array. There are log2(n)
levels of splitting, each doing O(n) total merge work, so the recurrence T(n) = 2T(n/2) + O(n)
gives O(n log n) in the best, average and worst case. Taking from the left half on ties
(`<=`) makes merge sort stable.

## Example

```python
def merge(left, right):
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:      # <= keeps it stable
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out

def merge_sort(a):
    if len(a) <= 1:
        return a
    mid = len(a) // 2
    return merge(merge_sort(a[:mid]), merge_sort(a[mid:]))

data = [38, 27, 43, 3, 9, 82, 10]
assert merge_sort(data) == sorted(data)
assert merge([1, 4], [2, 3]) == [1, 2, 3, 4]
print(merge_sort(data))
```

## Common Mistakes

- A base case of `len(a) == 0` only, so a one-element list splits into `[]` and `[x]` forever:

```text
RecursionError: maximum recursion depth exceeded
```

- Forgetting to append the leftovers after the merge loop, losing elements.
- Using `<` instead of `<=` in the merge and losing stability.
- Claiming merge sort is in place; the standard version needs O(n) extra memory.

## Builds On

Merge sort builds on **divide and conquer** and **elementary sorts**. Divide and conquer gives
the structure: split, solve both halves recursively, combine with `merge`, and its recurrence
analysis gives O(n log n). Elementary sorts provide the vocabulary and the benchmark: stability,
in-place versus extra memory, and the O(n^2) cost that merge sort improves on.
