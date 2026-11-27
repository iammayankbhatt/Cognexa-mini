---
id: binary_heap
name: Binary Heap
reviewed: false
---

## Overview

A binary heap is a complete binary tree that satisfies the heap property: in a min-heap every
parent is less than or equal to its children, so the smallest element is always at the root. It
is the standard implementation of a priority queue, giving O(log n) insert and extract-min and
O(1) peek, and it is the engine behind heap sort, Dijkstra's algorithm and top-k problems.

## How It Works

Because the tree is complete, it is stored in a plain array without any references: the root is
at index 0, the children of index `i` are at `2i + 1` and `2i + 2`, and its parent is at
`(i - 1) // 2`.

To insert, append the new value at the end (the next free spot in the bottom level) and sift it
up: swap with its parent while it is smaller. To extract the minimum, take the root, move the last
element to the root, and sift it down: swap with the smaller child while it is larger. Both walks
follow a single root-to-leaf path, and a complete tree has height O(log n), so both operations
cost O(log n). Building a heap from n items with bottom-up heapify costs only O(n).

## Example

```python
import heapq

class MinHeap:
    def __init__(self):
        self.a = []

    def push(self, x):
        a = self.a
        a.append(x)
        i = len(a) - 1
        while i > 0 and a[(i - 1) // 2] > a[i]:     # sift up
            a[i], a[(i - 1) // 2] = a[(i - 1) // 2], a[i]
            i = (i - 1) // 2

    def pop(self):
        a = self.a
        a[0], a[-1] = a[-1], a[0]
        smallest = a.pop()
        i = 0
        while True:                                   # sift down
            c = 2 * i + 1
            if c + 1 < len(a) and a[c + 1] < a[c]:
                c += 1
            if c >= len(a) or a[i] <= a[c]:
                return smallest
            a[i], a[c] = a[c], a[i]
            i = c

h = MinHeap()
for x in [5, 3, 8, 1, 9, 2]:
    h.push(x)
assert [h.pop() for _ in range(6)] == [1, 2, 3, 5, 8, 9]
data = [5, 3, 8, 1]
heapq.heapify(data)
assert data[0] == 1
print("ok")
```

## Common Mistakes

- Using 1-based child formulas (`2i`, `2i + 1`) on a 0-based array.
- Popping from an empty heap:

```text
IndexError: index out of range
```

- Expecting the heap array to be sorted; only parent-child order is guaranteed.

## Builds On

The binary heap builds on **binary trees** and the **priority queue ADT**. It is a complete binary
tree, which is what allows the array index formulas and guarantees O(log n) height for sift-up and
sift-down. It exists to implement the priority queue interface: push is insert, pop is
extract-min, and `a[0]` is peek.
