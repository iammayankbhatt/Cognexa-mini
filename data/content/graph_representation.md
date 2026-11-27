---
id: graph_representation
name: Graph Representation
reviewed: false
---

## Overview

A graph is a set of vertices connected by edges. Graphs model road maps, social networks, web
links, task dependencies and grids. Before running any graph algorithm you must choose how to
store the graph, and that choice decides how fast you can list a vertex's neighbours or test
whether an edge exists.

## How It Works

Edges can be directed (one-way, like a follow) or undirected (two-way, like a friendship), and
weighted (a cost per edge) or unweighted. The two standard representations are:

An adjacency matrix is a V by V array where `m[u][v]` is 1 (or the weight) when an edge u to v
exists. Testing an edge is O(1), but it uses O(V^2) memory and listing neighbours costs O(V),
which is wasteful for sparse graphs.

An adjacency list stores, for each vertex, a list of its neighbours. It uses O(V + E) memory and
lists neighbours in time proportional to the degree, which is why almost all algorithms use it.
In Python this is usually a dict or list of lists. Edge lists, a plain list of (u, v) pairs, are
the usual input format and are converted into an adjacency list first. For an undirected graph,
each edge is added in both directions.

## Example

```python
from collections import defaultdict

edges = [(0, 1), (0, 2), (1, 2), (2, 3)]
n = 4

adj = defaultdict(list)                     # adjacency list, undirected
for u, v in edges:
    adj[u].append(v)
    adj[v].append(u)

matrix = [[0] * n for _ in range(n)]        # adjacency matrix
for u, v in edges:
    matrix[u][v] = matrix[v][u] = 1

assert sorted(adj[2]) == [0, 1, 3]
assert matrix[0][3] == 0 and matrix[2][3] == 1
assert sum(len(adj[v]) for v in range(n)) == 2 * len(edges)
print(dict(adj))
```

## Common Mistakes

- Adding an undirected edge in only one direction, so traversals miss vertices.
- Building the matrix with `[[0] * n] * n`, which aliases every row to the same list.
- Using an adjacency matrix for 10^5 vertices, which needs 10^10 cells:

```text
MemoryError
```

- Reading `adj[v]` from a plain dict for an isolated vertex: `KeyError`.

## Builds On

Graph representation builds on **arrays** and **singly linked lists**. The adjacency matrix is a
2D array that relies on O(1) indexing to test an edge instantly. The adjacency list is the
classic "array of linked lists": one slot per vertex, each holding a chain of neighbours, which is
why it costs O(V + E) memory and lists neighbours in O(degree).
