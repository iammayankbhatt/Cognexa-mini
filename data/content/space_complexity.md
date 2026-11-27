---
id: space_complexity
name: Space Complexity
reviewed: false
---

## Overview

Space complexity measures how much extra memory an algorithm needs as a function of input size.
Usually we count auxiliary space: memory beyond the input itself. An algorithm that reverses a
list in place uses O(1) extra space, while one that builds a reversed copy uses O(n). Memory
limits are just as real as time limits, and recursion quietly consumes memory on the call
stack.

## How It Works

Add up the extra structures an algorithm creates: a new list of size `n` is O(n), a 2D table
of `n` by `m` is O(nm), and a fixed number of variables is O(1). Then add the stack space for
recursion: a recursive function with depth `d` holds `d` frames at once, so it needs O(d)
space even if it allocates nothing else. Naive recursive factorial is O(n) space for that
reason.

Time and space often trade against each other. A hash set can make duplicate detection O(n)
time but costs O(n) space; the sorted approach uses less extra memory but more time. Big-O
rules are the same as for time: drop constants and keep the dominant term.

## Example

```python
def reverse_copy(a):          # O(n) extra space
    return a[::-1]

def reverse_in_place(a):      # O(1) extra space
    i, j = 0, len(a) - 1
    while i < j:
        a[i], a[j] = a[j], a[i]
        i += 1
        j -= 1
    return a

def sum_recursive(a, i=0):    # O(n) stack space: one frame per element
    return 0 if i == len(a) else a[i] + sum_recursive(a, i + 1)

assert reverse_copy([1, 2, 3]) == [3, 2, 1]
assert reverse_in_place([1, 2, 3]) == [3, 2, 1]
assert sum_recursive([1, 2, 3, 4]) == 10
print("ok")
```

## Common Mistakes

- Forgetting recursion depth when claiming O(1) space.
- Slicing inside recursion (`f(a[1:])`), which copies the list at each level and adds hidden
  O(n^2) space and time.
- Storing every intermediate result when only the last two are needed. Judges report:

```text
Memory Limit Exceeded
```

- Counting the input itself as extra space and calling every algorithm O(n).

## Builds On

Space complexity builds on **time complexity** and **stack and heap memory**. From time
complexity it borrows the counting and Big-O rules. From stack and heap memory it takes the two
places memory goes: heap objects such as the copy made by `a[::-1]`, and stack frames such as
the `n` frames of `sum_recursive`. Both must be counted.
