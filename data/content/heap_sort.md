---
id: heap_sort
name: Heap Sort
reviewed: false
---

## Overview

Heap sort sorts an array by first arranging it into a max-heap and then repeatedly moving the
maximum to the end. It guarantees O(n log n) time in every case, like merge sort, and sorts in
place with O(1) extra space, like quick sort. Its drawbacks are that it is not stable and is
usually slower in practice because of poor cache behaviour.

## How It Works

Phase one, build-heap: treat the array as a complete binary tree (children of index `i` are
`2i + 1` and `2i + 2`) and sift down every internal node from the last one to the root. This
establishes the max-heap property, every parent at least as large as its children, in O(n) total
time.

Phase two, sort: the maximum is now at index 0. Swap it with the last element of the heap,
shrink the heap by one so that element is fixed in its final position, and sift the new root down
to restore the heap property in O(log n). Repeat n - 1 times. The sorted region grows from the
right end while the heap shrinks on the left, so no extra array is needed.

## Example

```python
def sift_down(a, i, size):
    while True:
        largest, l, r = i, 2 * i + 1, 2 * i + 2
        if l < size and a[l] > a[largest]:
            largest = l
        if r < size and a[r] > a[largest]:
            largest = r
        if largest == i:
            return
        a[i], a[largest] = a[largest], a[i]
        i = largest

def heap_sort(a):
    n = len(a)
    for i in range(n // 2 - 1, -1, -1):     # build max-heap
        sift_down(a, i, n)
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]          # move max to the end
        sift_down(a, 0, end)                 # heap shrinks by one
    return a

data = [12, 3, 17, 8, 34, 25, 1]
assert heap_sort(data[:]) == sorted(data)
print(heap_sort(data[:]))
```

## Common Mistakes

- Sifting down with the full length instead of the shrinking heap size, which pulls sorted
  elements back into the heap.
- Off-by-one child indices (`2i` and `2i + 1` are for 1-based arrays); with 0-based arrays the
  wrong formula can produce:

```text
IndexError: list index out of range
```

- Using a min-heap and expecting ascending in-place output.
- Assuming heap sort is stable.

## Builds On

Heap sort builds on **binary heaps** and **elementary sorts**. The binary heap supplies the
machinery: array-as-tree indexing, the heap property and sift-down in O(log n). Heap sort is
essentially selection sort from the elementary sorts, repeatedly selecting the maximum and
placing it at the end, but using the heap to make each selection O(log n) instead of O(n).
