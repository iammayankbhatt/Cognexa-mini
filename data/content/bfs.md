---
id: bfs
name: Breadth-First Search
reviewed: false
---

## Overview

Breadth-first search explores a graph outward from a source vertex in layers: first all vertices
one edge away, then all vertices two edges away, and so on. Because it reaches every vertex by the
fewest possible edges, BFS finds shortest paths in unweighted graphs, such as the minimum number
of moves in a grid or puzzle, or degrees of separation in a social network.

## How It Works

Start with the source in a queue and mark it visited. Repeatedly dequeue a vertex and look at its
neighbours; for each one not yet visited, mark it visited, record its distance as the current
distance plus one, and enqueue it. The FIFO queue ensures every vertex at distance d is processed
before any at distance d + 1, which is exactly why the first time BFS reaches a vertex is along a
shortest path.

Mark vertices visited when you enqueue them, not when you dequeue them, or the same vertex may be
enqueued many times. With an adjacency list, each vertex is enqueued once and each edge examined
once or twice, so BFS runs in O(V + E) time with O(V) extra space. Keeping a `parent` map lets you
rebuild the actual path afterwards.

## Example

```python
from collections import deque

def shortest_steps(adj, start, goal):
    dist = {start: 0}
    q = deque([start])
    while q:
        u = q.popleft()
        if u == goal:
            return dist[u]
        for v in adj[u]:
            if v not in dist:          # mark when enqueued
                dist[v] = dist[u] + 1
                q.append(v)
    return -1

adj = {
    "A": ["B", "C"], "B": ["A", "D"], "C": ["A", "D"],
    "D": ["B", "C", "E"], "E": ["D"], "F": [],
}
assert shortest_steps(adj, "A", "E") == 3
assert shortest_steps(adj, "A", "F") == -1
print(shortest_steps(adj, "A", "E"))
```

## Common Mistakes

- Forgetting the visited set on a graph with cycles, so BFS runs until memory is exhausted.
- Using `list.pop(0)` as the queue, which makes BFS O(V^2) on large graphs.
- Using BFS for weighted shortest paths; it counts edges, not costs. Use Dijkstra.
- Looking up a vertex missing from the adjacency dict:

```text
KeyError: 'Z'
```

## Builds On

BFS builds on **graph representation** and **queues**. The adjacency list provides each vertex's
neighbours in O(degree), which gives the O(V + E) bound. The queue provides the order: FIFO means
vertices are processed in the order they were discovered, which is layer by layer, which is what
makes BFS distances shortest. Level-order traversal is the same algorithm on a tree.
