---
id: stack
name: Stack (Data Structure)
reviewed: false
---

## Overview

A stack is a last-in-first-out (LIFO) collection: the most recently added item is the first
one removed, like a pile of plates. It supports `push`, `pop` and `peek`, all in O(1). Stacks
power undo features, expression evaluation, bracket matching, iterative DFS and the runtime
call stack itself.

## How It Works

A stack only touches one end, the top. Implemented with a dynamic array, push is `append` and
pop is `pop()` at the end, both O(1) because nothing shifts. Implemented with a singly linked
list, the head is the top: push inserts a new head and pop removes it, also O(1). Either way the
key is never touching the bottom.

The LIFO order makes stacks the right tool whenever the most recent unfinished item must be
handled first. In bracket matching, each opening bracket is pushed and each closing bracket must
match the one on top. In iterative DFS, the stack replaces the call stack that recursion would
use.

## Example

```python
def balanced(text):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in text:
        if ch in "([{":
            stack.append(ch)                 # push
        elif ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False                 # pop must match
    return not stack                         # nothing left open

assert balanced("{[()()]}")
assert not balanced("(]")
assert not balanced("((")
print(balanced("([])"))
```

## Common Mistakes

- Popping from an empty stack without checking first:

```text
IndexError: pop from empty list
```

- Forgetting the final emptiness check, so `"(("` is reported as balanced.
- Implementing a stack with `pop(0)` and `insert(0, x)`, which turns O(1) operations into O(n).
- Confusing the stack data structure with the call stack; they share LIFO order but the call
  stack is managed by the runtime.

## Builds On

The stack builds on **arrays** and **singly linked lists**, its two standard implementations.
With an array, the top is the last index, so `append` and `pop()` are O(1) because no element
shifts; this is why `pop(0)` is wrong. With a linked list, the top is the head, and push and pop
are just rewiring the head reference. Knowing both explains why every stack operation is O(1).
