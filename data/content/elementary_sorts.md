---
id: elementary_sorts
name: Elementary Sorts
reviewed: false
---

## Overview

Elementary sorts are the simple, quadratic sorting algorithms: bubble sort, selection sort and
insertion sort. They are rarely the fastest choice for large data, but they teach the core
vocabulary of sorting, such as comparisons, swaps, stability, in-place and best versus worst
case. Insertion sort is also genuinely useful for small or nearly sorted inputs, and fast
library sorts use it internally for small runs.

## How It Works

Bubble sort repeatedly walks the array and swaps adjacent elements that are out of order; after
each pass the largest remaining element has "bubbled" to the end. Selection sort repeatedly
finds the minimum of the unsorted part and swaps it into the next position. Insertion sort grows
a sorted prefix: it takes the next element and shifts larger prefix elements right until the
element's correct slot opens.

All three use two nested loops and are O(n^2) in the worst case. Insertion sort is O(n) on
already sorted input because the inner loop exits immediately. All three sort in place with O(1)
extra space. Insertion and bubble sort are stable: equal elements keep their original relative
order. Selection sort is not, because a long-distance swap can jump an element past an equal one.

## Example

```python
def insertion_sort(a):
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:   # shift larger items right
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a

def selection_sort(a):
    for i in range(len(a)):
        m = min(range(i, len(a)), key=a.__getitem__)
        a[i], a[m] = a[m], a[i]
    return a

data = [5, 2, 9, 1, 5, 6]
assert insertion_sort(data[:]) == sorted(data)
assert selection_sort(data[:]) == sorted(data)
print(insertion_sort(data[:]))
```

## Common Mistakes

- Writing `a[j] >= key` in insertion sort, which breaks stability.
- Inner loop bounds of `range(len(a))` in bubble sort, so `a[j + 1]` reads past the end:

```text
IndexError: list index out of range
```

- Sorting a list in place and then using the return value of `list.sort()`, which is `None`.
- Using an O(n^2) sort on 10^5 items and hitting a time limit.

## Builds On

Elementary sorts build on **arrays** and **time complexity**. They are written entirely with
index arithmetic and in-place swaps like `a[i], a[m] = a[m], a[i]`, which need an array's O(1)
access. Time complexity explains their main limitation: two nested loops give O(n^2) in the worst
case, and the early-exiting inner loop of insertion sort is why it reaches O(n) on sorted input.
