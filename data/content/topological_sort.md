---
id: topological_sort
name: Topological Sort
reviewed: false
---

## Overview

A topological sort orders the vertices of a directed acyclic graph (DAG) so that for every edge
u to v, u comes before v. If edges mean "must happen before", a topological order is a valid
schedule: course prerequisites, build systems, spreadsheet recalculation and task pipelines all
rely on it. A graph with a cycle has no topological order, so the algorithm doubles as a cycle
detector.

## How It Works

The DFS method runs depth-first search from every unvisited vertex and appends each vertex to a
list when its call finishes, that is, after all of its descendants are done. Reversing that
finishing order gives a topological order, because a vertex always finishes after everything it
points to.

Kahn's algorithm is the alternative: compute each vertex's in-degree (number of incoming edges),
start a queue with the vertices of in-degree zero, and repeatedly remove one, output it, and
decrement the in-degree of its neighbours, enqueuing any that reach zero. If fewer than V
vertices are output, the graph has a cycle. Both methods run in O(V + E). A DAG can have many
valid topological orders.

## Example

```python
def topo_dfs(adj):
    visited, order = set(), []

    def dfs(u):
        visited.add(u)
        for v in adj[u]:
            if v not in visited:
                dfs(v)
        order.append(u)              # post-order: after all descendants

    for u in adj:
        if u not in visited:
            dfs(u)
    return order[::-1]

courses = {
    "intro": ["arrays", "loops"], "loops": ["arrays"],
    "arrays": ["sorting"], "sorting": [],
}
order = topo_dfs(courses)
pos = {c: i for i, c in enumerate(order)}
assert all(pos[u] < pos[v] for u in courses for v in courses[u])
print(order)
```

## Common Mistakes

- Running it on a graph with a cycle and trusting the output; detect cycles (Kahn's count, or a
  "currently on the path" marker in DFS).
- Appending vertices when they are first visited (preorder) instead of when they finish.
- Forgetting to reverse the DFS finishing order.
- Deep dependency chains with recursive DFS:

```text
RecursionError: maximum recursion depth exceeded
```

## Builds On

Topological sort builds on **depth-first search**. The DFS method is just DFS plus one line: record
each vertex when its recursive call finishes. The visited set, the recursion over neighbours and
the O(V + E) analysis all come from DFS, and DFS's "on the current path" idea is what detects the
cycles that make a topological order impossible.
