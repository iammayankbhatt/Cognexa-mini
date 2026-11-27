---
id: dynamic_arrays
name: Dynamic Arrays
reviewed: false
---

## Overview

A dynamic array is an array that can grow. Python's `list`, Java's `ArrayList` and C++'s
`vector` are all dynamic arrays. They keep the O(1) indexing of a plain array while letting
you `append` without knowing the final size in advance. They are the default container for
most programs and the storage behind stacks, heaps and DP tables.

## How It Works

Internally a dynamic array holds a fixed-capacity array plus a count of used slots. Appending
writes into the next free slot in O(1). When the array is full, it allocates a bigger block
(typically 1.5 to 2 times larger), copies every element across, and releases the old block.
That copy costs O(n), but because capacity grows geometrically it happens rarely: over n
appends the total copying is at most about 2n element moves. So append is amortised O(1): any
single append might be slow, but the average over a sequence is constant.

The underlying block is still contiguous, so inserting or deleting anywhere except the end
shifts later elements and costs O(n). `pop()` from the end is O(1); `pop(0)` and
`insert(0, x)` are O(n).

## Example

```python
class DynamicArray:
    def __init__(self):
        self.capacity, self.size = 1, 0
        self.data = [None] * self.capacity

    def append(self, x):
        if self.size == self.capacity:      # full: grow by doubling
            self.capacity *= 2
            new = [None] * self.capacity
            for i in range(self.size):      # O(n) copy, but rare
                new[i] = self.data[i]
            self.data = new
        self.data[self.size] = x
        self.size += 1

arr = DynamicArray()
for v in range(10):
    arr.append(v)
assert arr.size == 10 and arr.capacity == 16
assert arr.data[:10] == list(range(10))
print(arr.capacity)
```

## Common Mistakes

- Using `list.insert(0, x)` or `list.pop(0)` in a loop, which makes the whole loop O(n^2);
  use `collections.deque` for queue-like access.
- Believing every append is O(1) in the worst case; the resize step is O(n).
- Writing past the logical size of a preallocated list:

```text
IndexError: list assignment index out of range
```

## Builds On

Dynamic arrays build on **arrays**, **pointers and references** and **time complexity**. The
storage is an ordinary contiguous array, which gives O(1) indexing. Growing works by allocating
a new block and swapping a reference (`self.data = new`), so the old block becomes unreachable.
Time complexity, specifically amortised analysis, explains why doubling makes appends O(1) on
average even though a single resize is O(n).
