---
id: pointers_references
name: Pointers and References
reviewed: false
---

## Overview

A reference is a value that tells you where an object lives instead of being the object
itself. Languages like C expose this as raw pointers; Python hides the addresses but every
variable is a reference. References are what let several names share one object and what let
one object link to another, which is the basis of linked lists, trees and graphs.

## How It Works

When you write `node.next = other`, you store a reference to `other` inside `node`; no copy of
`other` is made. Following the reference (`node.next.value`) is called dereferencing. A
reference can also point at nothing, which Python represents with `None`, and dereferencing
`None` is an error.

Copying has two levels. A shallow copy (`list(a)`, `a.copy()`, `copy.copy`) creates a new
outer container that still references the same inner objects. A deep copy (`copy.deepcopy`)
recursively copies everything. Two names are aliases when they refer to the same object; any
mutation through one alias is visible through the other.

## Example

```python
import copy

class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next

c = Node(3)
b = Node(2, c)          # b.next references c
a = Node(1, b)
assert a.next.next.value == 3

grid = [[0, 0], [0, 0]]
shallow = list(grid)
deep = copy.deepcopy(grid)
grid[0][0] = 9
assert shallow[0][0] == 9   # inner lists are shared
assert deep[0][0] == 0      # fully independent
print("ok")
```

## Common Mistakes

- Dereferencing `None`, typically at the end of a chain:

```text
AttributeError: 'NoneType' object has no attribute 'next'
```

- Building a 2D grid with `[[0] * 3] * 3`: all three rows are the same list, so changing one
  "row" changes all of them.
- Assuming `list(a)` is a full copy of nested data; it is shallow.
- Losing the only reference to an object (for example overwriting `head` too early), after
  which the object is unreachable.

## Builds On

Pointers and references build on **variables and memory**. The rule that a name is a label
bound to an object, not a box holding it, is exactly what a reference is. `b = a` creating an
alias is the simplest reference; `node.next = other` stores that same kind of label inside an
object's attribute, so understanding name binding makes linked structures readable.
