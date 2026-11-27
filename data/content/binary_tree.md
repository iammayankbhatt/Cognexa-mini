---
id: binary_tree
name: Binary Tree
reviewed: false
---

## Overview

A binary tree is a tree in which every node has at most two children, called left and right.
This simple restriction makes binary trees easy to represent and reason about, and it underlies
binary search trees, heaps, expression trees and Huffman coding. Most tree interview problems,
such as height, diameter, mirror and path sums, are binary tree problems.

## How It Works

Each node stores a value plus `left` and `right` references, either of which may be `None`.
A full binary tree has every node with 0 or 2 children. A complete binary tree fills every level
except possibly the last, which is filled from the left; this is the shape heaps use. A perfect
binary tree has all levels completely filled and contains `2^(h+1) - 1` nodes at height `h`. A
balanced tree keeps left and right subtree heights close, giving height O(log n); a degenerate
tree where every node has one child behaves like a linked list with height n - 1.

Almost every binary tree algorithm has the same recursive shape: handle the empty tree (`None`),
then combine the answers from the left subtree and the right subtree.

## Example

```python
class Node:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def max_depth(root):
    if root is None:
        return 0
    return 1 + max(max_depth(root.left), max_depth(root.right))

def mirror(root):
    if root:
        root.left, root.right = mirror(root.right), mirror(root.left)
    return root

tree = Node(1, Node(2, Node(4)), Node(3))
assert max_depth(tree) == 3
mirror(tree)
assert tree.left.val == 3 and tree.right.right.val == 4
print(max_depth(tree))
```

## Common Mistakes

- Forgetting the `None` check and following a missing child:

```text
AttributeError: 'NoneType' object has no attribute 'left'
```

- Swapping children one at a time (`root.left = mirror(root.right)` first), which overwrites the
  left subtree before it is used.
- Assuming every binary tree is balanced and has O(log n) height.
- Mixing up "max depth" in nodes versus edges.

## Builds On

Binary trees build on **tree basics**. They are general trees with the children list replaced by
exactly two named references, `left` and `right`. Root, leaf, depth, height and subtree mean the
same things, and the recursive "solve each child's subtree, then combine" pattern from tree
basics becomes the two-call pattern in `max_depth`.
