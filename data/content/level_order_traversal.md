---
id: level_order_traversal
name: Level-Order Traversal
reviewed: false
---

## Overview

Level-order traversal visits a tree one level at a time: first the root, then all nodes at depth
1 from left to right, then all nodes at depth 2, and so on. It is breadth-first search applied to
a tree. It answers questions about levels directly, such as the average of each level, the right
side view, zigzag order, or the minimum depth to a leaf.

## How It Works

Put the root in a queue. Repeatedly dequeue a node, visit it, and enqueue its non-empty children.
Because the queue is first-in-first-out, every node at depth d is dequeued before any node at
depth d + 1, which produces level order.

To process level by level, record the queue length at the start of each round: exactly that many
nodes belong to the current level. Dequeue that many, collect their values into one list, and
enqueue their children for the next round. Every node enters and leaves the queue once, so the
time is O(n). The queue can hold an entire level at once, so the extra space is O(w), where w is
the maximum width of the tree, up to about n/2 for a complete tree.

## Example

```python
from collections import deque

class Node:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def levels(root):
    if root is None:
        return []
    result, q = [], deque([root])
    while q:
        level = []
        for _ in range(len(q)):          # exactly the current level
            node = q.popleft()
            level.append(node.val)
            if node.left:
                q.append(node.left)
            if node.right:
                q.append(node.right)
        result.append(level)
    return result

t = Node(3, Node(9), Node(20, Node(15), Node(7)))
assert levels(t) == [[3], [9, 20], [15, 7]]
assert [lvl[-1] for lvl in levels(t)] == [3, 20, 7]   # right side view
print(levels(t))
```

## Common Mistakes

- Using a stack or `list.pop()` instead of a queue, which produces a depth-first order.
- Using `list.pop(0)`, which is O(n) per dequeue and slow on large trees.
- Enqueuing `None` children and then crashing:

```text
AttributeError: 'NoneType' object has no attribute 'val'
```

- Reading `len(q)` inside the inner loop instead of once per level, which mixes levels.

## Builds On

Level-order traversal builds on **binary trees** and **queues**. The binary tree supplies the
nodes and their `left` and `right` children. The queue supplies the order: FIFO guarantees that
nodes discovered earlier, which are shallower, are processed first. Swap the queue for a stack and
the same loop becomes a depth-first traversal.
