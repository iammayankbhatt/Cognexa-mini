---
id: stack_heap_memory
name: Stack and Heap Memory
reviewed: false
---

## Overview

A running program uses two main memory regions. The stack holds short-lived data for function
calls: each call gets a frame with its parameters and local variables, and the frame vanishes
when the call returns. The heap holds objects whose lifetime is not tied to a single call,
such as lists, dictionaries and nodes. Knowing which region data lives in explains lifetimes,
memory limits and why deep recursion fails.

## How It Works

The stack grows and shrinks in strict last-in-first-out order, so allocating a frame is just
moving a pointer, which is very fast. Its size is limited. The heap is a large pool where
objects are allocated on request and released later; in Python a garbage collector frees heap
objects once no reference points to them.

In CPython, every object (even an integer) lives on the heap. A function's frame stores
references to heap objects as its local variables. When the function returns, its frame and
those local references disappear, but the heap objects survive if something else, like a
return value or a global list, still refers to them. Memory use therefore has two parts:
stack depth (how many frames are active at once) and heap size (how many objects are reachable).

## Example

```python
def make_counter_list(n):
    result = []            # list object allocated on the heap
    for i in range(n):
        result.append(i)
    return result          # frame ends, list survives via the return value

numbers = make_counter_list(5)
assert numbers == [0, 1, 2, 3, 4]

def frame_local():
    temp = [1, 2, 3]       # only referenced from this frame
    return len(temp)       # after return, temp is unreachable and collectable

assert frame_local() == 3
print(numbers)
```

## Common Mistakes

- Thinking local variables survive after a call returns; only objects that are still
  referenced survive.
- Keeping references to huge objects in a global list, so they are never collected:

```text
MemoryError
```

- Confusing the stack memory region with the stack data structure; they share the LIFO idea
  but one is managed by the runtime and the other by your code.

## Builds On

Stack and heap memory builds on **pointers and references** and **functions**. Frames hold
references, not objects, so the idea that a name points to an object is what explains why a
list outlives the frame that created it. Functions supply the stack side: every call creates a
frame and every return destroys one, which is why `result` disappears but its list survives.
