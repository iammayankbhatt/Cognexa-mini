---
id: tree_basics
name: Tree Basics
reviewed: false
---

## Overview

A tree is a hierarchical structure of nodes connected by edges, with one special node at the
top called the root. Every other node has exactly one parent, and a node can have any number of
children. Trees model file systems, HTML documents, organisation charts, decision processes and
parsed expressions, and they are the basis for binary trees, search trees and heaps.

## How It Works

Key vocabulary: a leaf is a node with no children; an internal node has at least one. The depth
of a node is the number of edges from the root to it, so the root has depth 0. The height of a
tree is the largest depth of any leaf. A subtree is a node together with all of its descendants;
every child roots its own subtree, which is why tree algorithms are naturally recursive.

A tree with `n` nodes always has exactly `n - 1` edges and no cycles: there is exactly one path
between any two nodes. In code, a general (n-ary) tree node usually stores a value and a list of
references to its children. It is a generalisation of a linked list, where each node has at most
one "next"; a tree node can have many.

## Example

```python
class TreeNode:
    def __init__(self, value, children=None):
        self.value = value
        self.children = children or []

def height(node):
    if not node.children:
        return 0                     # a leaf has height 0
    return 1 + max(height(c) for c in node.children)

def count_leaves(node):
    if not node.children:
        return 1
    return sum(count_leaves(c) for c in node.children)

root = TreeNode("/", [
    TreeNode("home", [TreeNode("ana"), TreeNode("raj")]),
    TreeNode("etc"),
])
assert height(root) == 2
assert count_leaves(root) == 3
print(height(root), count_leaves(root))
```

## Common Mistakes

- Confusing depth (measured from the root down) with height (measured from the leaves up).
- Mixing conventions: some books count height in nodes, not edges, giving answers off by one.
- Using a mutable default `children=[]`, so every node shares one list of children and the
  tree becomes a tangle.
- Calling `max()` on an empty child list:

```text
ValueError: max() arg is an empty sequence
```

## Builds On

Tree basics build on **singly linked lists**. A linked-list node holds a value and one reference
to the next node; a tree node holds a value and a list of references to children. Everything you
know about following references, reaching `None` or an empty list at the end, and losing nodes by
overwriting a reference carries over directly. A linked list is simply a tree where every node
has at most one child.
