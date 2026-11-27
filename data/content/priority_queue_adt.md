---
id: priority_queue_adt
name: Priority Queue (ADT)
reviewed: false
---

## Overview

A priority queue is an abstract data type where each item has a priority and removal always
returns the item with the best priority, usually the smallest key, regardless of insertion
order. It is used for task scheduling, event simulation, finding the k largest values, merging
sorted streams and in algorithms like Dijkstra's shortest paths.

## How It Works

The interface is: `insert(item, priority)`, `extract_min()` (remove and return the best item)
and `peek()`. As an abstract type it says what the operations do, not how. Naive implementations
show the trade-off: an unsorted list gives O(1) insert but O(n) extract-min; a sorted list gives
O(1) extract-min but O(n) insert. A binary heap gives O(log n) for both, which is why it is the
standard implementation.

In Python, the `heapq` module turns a plain list into a min-priority queue: `heappush` inserts
and `heappop` removes the smallest. Items can be tuples like `(priority, task)`, compared by the
first element. For a max-priority queue, push negated priorities.

## Example

```python
import heapq

tasks = []
heapq.heappush(tasks, (3, "write report"))
heapq.heappush(tasks, (1, "fix outage"))
heapq.heappush(tasks, (2, "review PR"))
order = [heapq.heappop(tasks)[1] for _ in range(3)]
assert order == ["fix outage", "review PR", "write report"]

def k_largest(values, k):
    heap = []
    for v in values:
        heapq.heappush(heap, v)
        if len(heap) > k:
            heapq.heappop(heap)        # drop the smallest
    return sorted(heap, reverse=True)

assert k_largest([5, 1, 9, 3, 7], 2) == [9, 7]
print(order)
```

## Common Mistakes

- Expecting a heap-based priority queue to iterate in sorted order; only the front is
  guaranteed to be the minimum.
- Pushing tuples whose second element cannot be compared when priorities tie:

```text
TypeError: '<' not supported between instances of 'dict' and 'dict'
```

- Forgetting that `heapq` is a min-heap and getting the smallest instead of the largest.

## Builds On

The priority queue builds on the **queue**. It keeps the queue interface of "add items, remove
the next one" but changes the rule for which item is next: highest priority instead of earliest
arrival. A FIFO queue is the special case where priority is arrival time, which is why the
operations and use cases (scheduling, BFS versus Dijkstra) mirror each other.
