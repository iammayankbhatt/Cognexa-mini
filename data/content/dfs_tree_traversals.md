---
id: dfs_tree_traversals
name: DFS Tree Traversals
reviewed: false
---

## Overview

Depth-first traversals visit every node of a binary tree by going as deep as possible down one
branch before backtracking. There are three classic orders, distinguished by when the node itself
is visited relative to its subtrees: preorder (node, left, right), inorder (left, node, right) and
postorder (left, right, node). Each order suits different tasks: copying trees, printing a BST in
sorted order, or deleting and evaluating trees bottom-up.

## How It Works

The recursive versions are three lines each: if the node is `None` return, otherwise make the
visit and the two recursive calls in the chosen order. Preorder visits a parent before its
children, so it is used to serialise or copy a tree. Inorder on a binary search tree produces the
keys in sorted order. Postorder visits children first, so it is used when a node's answer depends
on its subtrees, such as computing sizes or freeing memory.

Each traversal touches every node once: O(n) time. The extra space is the recursion depth, which
is O(h) for tree height h: O(log n) for balanced trees but O(n) for a degenerate, list-like tree.
An explicit stack can replace recursion when the tree may be very deep.

## Example

```python
class Node:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def preorder(n, out):
    if n:
        out.append(n.val)
        preorder(n.left, out)
        preorder(n.right, out)
    return out

def inorder(n, out):
    if n:
        inorder(n.left, out)
        out.append(n.val)
        inorder(n.right, out)
    return out

def postorder(n, out):
    if n:
        postorder(n.left, out)
        postorder(n.right, out)
        out.append(n.val)
    return out

t = Node(2, Node(1), Node(4, Node(3), Node(5)))
assert preorder(t, []) == [2, 1, 4, 3, 5]
assert inorder(t, []) == [1, 2, 3, 4, 5]
assert postorder(t, []) == [1, 3, 5, 4, 2]
print(inorder(t, []))
```

## Common Mistakes

- Missing the `None` base case:

```text
AttributeError: 'NoneType' object has no attribute 'left'
```

- Recursive traversal of a degenerate tree with thousands of nodes, which exceeds the recursion
  limit with `RecursionError: maximum recursion depth exceeded`.
- Using a mutable default `out=[]` so results accumulate across calls.

## Builds On

DFS tree traversals build on **binary trees** and **recursion**. The binary tree gives the
structure being walked: `left`, `right` and `None` for missing children. Recursion is the engine:
each traversal is "recurse left, recurse right, and visit the node at the right moment", and the
base case `if n:` stops at empty subtrees. The call stack depth equals the tree height, which is
why very deep trees crash.
