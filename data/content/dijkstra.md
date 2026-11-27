---
id: dijkstra
name: Dijkstra's Algorithm
reviewed: false
---

## Overview

Dijkstra's algorithm finds the shortest path from one source to every other vertex in a graph
whose edge weights are non-negative. It powers route planners, network routing and any
"minimum total cost" path problem. It generalises BFS from counting edges to summing weights.

## How It Works

Keep a tentative distance for every vertex, 0 for the source and infinity for the rest, and a
min-heap of (distance, vertex) pairs. Repeatedly pop the vertex with the smallest tentative
distance; at that moment its distance is final. Then relax each outgoing edge u to v with weight w:
if `dist[u] + w < dist[v]`, update `dist[v]` and push the new pair onto the heap.

This is a greedy algorithm: it always settles the closest unsettled vertex. The greedy choice is
safe only because weights are non-negative, so no later path can come back cheaper. With a
negative edge that guarantee breaks and Dijkstra can return wrong answers; Bellman-Ford handles
that case. Python's `heapq` has no decrease-key, so the usual approach pushes duplicates and skips
stale entries whose distance is larger than the recorded one. With a binary heap, the running
time is O((V + E) log V).

## Example

```python
import heapq

def dijkstra(adj, source):
    dist = {v: float("inf") for v in adj}
    dist[source] = 0
    heap = [(0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                  # stale entry
        for v, w in adj[u]:
            if d + w < dist[v]:       # relax edge
                dist[v] = d + w
                heapq.heappush(heap, (dist[v], v))
    return dist

roads = {
    "A": [("B", 4), ("C", 1)], "B": [("D", 1)],
    "C": [("B", 2), ("D", 5)], "D": [],
}
assert dijkstra(roads, "A") == {"A": 0, "B": 3, "C": 1, "D": 4}
print(dijkstra(roads, "A"))
```

## Common Mistakes

- Running it with negative edge weights and getting silently wrong distances.
- Not skipping stale heap entries, which wastes time re-relaxing.
- Using BFS on a weighted graph, which minimises edge count instead of cost.
- Vertices that only appear as edge targets but not as keys of `adj`:

```text
KeyError: 'E'
```

## Builds On

Dijkstra builds on **BFS**, **binary heaps** and **greedy algorithms**. It is BFS with the FIFO
queue replaced by a priority queue: instead of the earliest discovered vertex, it expands the
closest one. The binary heap makes "pop the closest" O(log V). The greedy paradigm explains why
settling the closest vertex is correct, and why the argument needs non-negative weights.
