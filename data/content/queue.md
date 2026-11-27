---
id: queue
name: Queue
reviewed: false
---

## Overview

A queue is a first-in-first-out (FIFO) collection: items leave in the order they arrived,
like people in a line. It supports `enqueue` at the back and `dequeue` at the front. Queues
schedule tasks, buffer data between producers and consumers, and drive breadth-first search
and level-order traversal.

## How It Works

A queue touches both ends: add at the back, remove from the front. A singly linked list with
both `head` and `tail` references does both in O(1): enqueue links a new node after the tail,
dequeue moves the head forward. An array can also work as a circular buffer, where front and
back indices wrap around modulo the capacity so no element ever shifts.

A plain Python list is a poor queue: `append` is fine, but `pop(0)` shifts every remaining
element and costs O(n). In Python use `collections.deque`, whose `append` and `popleft` are both
O(1). Peeking at the front is `q[0]`, and checking emptiness is `if q:`.

## Example

```python
from collections import deque

def hot_potato(names, k):
    q = deque(names)
    while len(q) > 1:
        for _ in range(k - 1):
            q.append(q.popleft())   # move front to back
        q.popleft()                 # remove the k-th person
    return q[0]

q = deque()
q.append("a")
q.append("b")
assert q.popleft() == "a"           # first in, first out
assert hot_potato(["A", "B", "C", "D", "E"], 3) == "D"
print(hot_potato(["A", "B", "C", "D", "E"], 3))
```

## Common Mistakes

- Using `list.pop(0)` as dequeue, which makes BFS on large graphs O(n^2) and very slow.
- Dequeuing from an empty deque:

```text
IndexError: pop from an empty deque
```

- Mixing up ends, for example `appendleft` with `popleft`, which silently turns the queue into
  a stack.
- Forgetting to update `tail` when the last node is dequeued in a linked implementation.

## Builds On

The queue builds on **arrays** and **singly linked lists**. The linked-list version is a list
with an extra `tail` reference so both ends are O(1); the head is the front. The array version
needs the circular-buffer index trick, because a plain array pays O(n) shifting when removing
the front, which is exactly why `list.pop(0)` is slow.
