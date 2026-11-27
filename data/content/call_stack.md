---
id: call_stack
name: The Call Stack
reviewed: false
---

## Overview

The call stack is the runtime's record of which functions are currently running. Every call
pushes a frame; every return pops one. It is why a function knows where to return to, why a
traceback lists a chain of calls, and why recursion that never stops crashes with a stack
overflow. In Python that crash is a `RecursionError` reporting that the maximum recursion depth
was exceeded.

## How It Works

When `main` calls `f`, a frame for `f` is pushed on top of `main`'s frame. The frame stores
`f`'s parameters, local variables and the return address in `main`. If `f` calls `g`, another
frame goes on top. Only the top frame is executing; the others are paused. When `g` returns,
its frame is popped and execution resumes in `f` exactly where it left off.

Recursive calls push one frame per active call, so the stack depth equals the recursion depth.
The stack has a limited size, and CPython adds its own safety limit of about 1000 frames
(`sys.getrecursionlimit()`). A recursive function with a missing or unreachable base case, or
simply too deep an input, keeps pushing frames until that limit is hit.

## Example

```python
import sys

def depth(n):
    if n == 0:            # base case stops the pushes
        return 0
    return 1 + depth(n - 1)

assert depth(100) == 100

def no_base(n):
    return no_base(n + 1) # every call pushes a frame, none ever pops

try:
    no_base(0)
except RecursionError as err:
    print("crashed:", err)

print("limit is", sys.getrecursionlimit())
```

## Common Mistakes

- A missing or wrong base case, so recursion never stops:

```text
RecursionError: maximum recursion depth exceeded
```

- Recursing on huge inputs (for example a 10,000-node linked list) even with a correct base
  case; the depth alone exceeds the limit. Use a loop instead.
- Raising the limit with `sys.setrecursionlimit` to hide the bug, which can crash the
  interpreter with a real C stack overflow.
- Reading a traceback from the top instead of the bottom; the last line is where it failed.

## Builds On

The call stack builds on **functions** and **stack and heap memory**. Functions give the
events: each call pushes and each `return` pops a frame. Stack and heap memory gives the
place: frames live in the limited stack region while the objects they reference live on the
heap. Combining the two explains the crash: too many simultaneous calls means too many frames
for the stack region.
