---
id: dfs
name: Depth-First Search
reviewed: false
---

## Overview

Depth-first search explores a graph by following one path as deep as it can go, then backing up
to the most recent vertex with unexplored neighbours and continuing from there. It is the tool for
reachability, counting connected components, flood fill ("number of islands"), cycle detection
and topological sorting.

## How It Works

Mark the current vertex visited, then for each unvisited neighbour, run DFS from that neighbour.
The recursion naturally remembers where to return: when a vertex has no unvisited neighbours, its
call returns and the search resumes in the caller. The visited set is essential, because graphs,
unlike trees, can contain cycles and multiple paths to the same vertex.

The same search can be written iteratively with an explicit stack: push the start, and repeatedly
pop a vertex, skip it if already visited, mark it, and push its neighbours. The explicit stack
replaces the call stack, which matters in Python because recursive DFS on a long path of 10,000
vertices exceeds the default recursion limit. Either way, DFS runs in O(V + E) time with an
adjacency list.

## Example

```python
def count_components(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    visited = [False] * n

    def dfs(u):                       # recursive version
        visited[u] = True
        for v in adj[u]:
            if not visited[v]:
                dfs(v)

    count = 0
    for u in range(n):
        if not visited[u]:
            dfs(u)
            count += 1
    return count

def reachable(adj, start):            # iterative version, explicit stack
    seen, stack = set(), [start]
    while stack:
        u = stack.pop()
        if u not in seen:
            seen.add(u)
            stack.extend(adj[u])
    return seen

assert count_components(5, [(0, 1), (1, 2), (3, 4)]) == 2
long_path = {i: [i + 1] for i in range(20000)} | {20000: []}
assert len(reachable(long_path, 0)) == 20001
print("ok")
```

## Common Mistakes

- Recursive DFS on a long path or a big grid:

```text
RecursionError: maximum recursion depth exceeded while calling a Python object
```

- Forgetting the visited set, so DFS loops forever around a cycle.
- Marking visited too late in the iterative version and processing a vertex twice.
- Confusing DFS order with shortest paths; DFS does not find the fewest edges.

## Builds On

DFS builds on **graph representation**, **recursion** and **the stack**. The adjacency list gives
the neighbours to explore. Recursion is the natural way to "go deep, then come back": each call
handles one vertex and returning is backtracking. The stack data structure is the iterative
equivalent, replacing the call stack so very deep graphs do not crash with `RecursionError`.
