---
id: bst
name: Binary Search Tree
reviewed: false
---

## Overview

A binary search tree (BST) is a binary tree that keeps its keys ordered: for every node, all keys
in its left subtree are smaller and all keys in its right subtree are larger. That single rule
lets search, insert and delete run in O(h) time, where h is the tree height. BSTs back ordered
maps and sets, and they support range queries and sorted iteration that hash tables cannot.

## How It Works

To search, start at the root and compare: if the target is smaller go left, if larger go right,
if equal you found it, and if you reach `None` it is absent. This is binary search on a linked
structure: each comparison discards a whole subtree. Insert follows the same path and attaches a
new leaf where the search fell off the tree. An inorder traversal visits the keys in sorted order.

The catch is height. Inserting random keys gives height around O(log n), but inserting already
sorted keys builds a degenerate chain of height n, and every operation becomes O(n). Self-balancing
variants such as AVL and red-black trees rotate nodes to keep the height O(log n).

## Example

```python
class Node:
    def __init__(self, key):
        self.key, self.left, self.right = key, None, None

def insert(root, key):
    if root is None:
        return Node(key)
    if key < root.key:
        root.left = insert(root.left, key)
    elif key > root.key:
        root.right = insert(root.right, key)
    return root

def contains(root, key):
    while root:
        if key == root.key:
            return True
        root = root.left if key < root.key else root.right
    return False

def is_bst(node, lo=float("-inf"), hi=float("inf")):
    if node is None:
        return True
    return lo < node.key < hi and is_bst(node.left, lo, node.key) \
        and is_bst(node.right, node.key, hi)

root = None
for k in [8, 3, 10, 1, 6, 14]:
    root = insert(root, k)
assert contains(root, 6) and not contains(root, 7)
assert is_bst(root)
print("ok")
```

## Common Mistakes

- Validating a BST by checking only each node against its direct children; a grandchild can still
  violate the rule. Pass down lower and upper bounds instead.
- Forgetting to return the root from `insert`, so `root` becomes `None`.
- Inserting sorted data and getting O(n) operations, or with recursion:

```text
RecursionError: maximum recursion depth exceeded
```

## Builds On

The BST builds on **binary trees** and **binary search**. It is a binary tree with `left` and
`right` children and the usual `None` checks. Its ordering rule is binary search turned into a
structure: instead of halving an index range with `mid`, each comparison discards a subtree, which
is why search is O(log n) when the tree is balanced.
