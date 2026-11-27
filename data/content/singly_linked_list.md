---
id: singly_linked_list
name: Singly Linked List
reviewed: false
---

## Overview

A singly linked list stores a sequence as a chain of nodes. Each node holds a value and a
reference to the next node; the last node's `next` is `None`, and the list is reached through a
`head` reference. Linked lists trade O(1) indexing for O(1) insertion and deletion at a known
position, and they are the building block for stacks, queues, hash-table chains and adjacency
lists.

## How It Works

Traversal starts at `head` and follows `next` references until reaching `None`; finding the
k-th element is therefore O(k). Inserting at the front is O(1): create a node whose `next` is
the old head and move `head` to it. Inserting or deleting after a node you already hold is also
O(1), since only a couple of references change; nothing is shifted.

Nodes are separate heap objects, so the list can grow without any resizing. The cost is memory
per node for the reference, and poor cache locality compared with arrays. Many classic
problems, such as reversing a list, finding the middle or detecting a cycle, come down to
carefully rewiring `next` references in the right order.

## Example

```python
class Node:
    def __init__(self, val, next=None):
        self.val, self.next = val, next

def reverse(head):
    prev = None
    while head:
        nxt = head.next      # save before rewiring
        head.next = prev
        prev, head = head, nxt
    return prev

def to_list(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out

head = Node(1, Node(2, Node(3)))
assert to_list(reverse(head)) == [3, 2, 1]
print(to_list(Node(0, Node(9))))
```

## Common Mistakes

- Following `.next` past the end, or reading `.val` on an empty list:

```text
AttributeError: 'NoneType' object has no attribute 'next'
```

- Overwriting `head.next` before saving it, which loses the rest of the list.
- Forgetting to return the new head after reversing or deleting the first node.
- Looping forever on a list that contains a cycle; use the fast/slow pointer technique.

## Builds On

Singly linked lists build on **pointers and references** and **stack and heap memory**. Every
operation is reference manipulation: `head.next = prev` stores a reference, and the `None` at
the end is the empty reference that causes `NoneType` errors when followed. Each node is a
separately allocated heap object that stays alive only while some `next` or `head` reference
reaches it, which is why losing a reference loses the nodes after it.
