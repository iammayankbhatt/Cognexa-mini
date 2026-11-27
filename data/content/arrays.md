---
id: arrays
name: Arrays
reviewed: false
---

## Overview

An array stores a sequence of elements in one contiguous block of memory and lets you reach any
element by its index in constant time. It is the most fundamental data structure: strings,
stacks, queues, heaps, hash tables and graph adjacency lists are all built on arrays. In Python
the built-in `list` plays the role of an array for most purposes.

## How It Works

Because elements sit next to each other and have the same size, the address of element `i` is
`start + i * element_size`. That arithmetic is why indexing `a[i]` is O(1) no matter how long
the array is. Indices start at 0, so a length-`n` array has valid indices `0` to `n - 1`, and
Python also allows negative indices counted from the end.

Reading or overwriting an element is cheap, but inserting or deleting in the middle is
expensive: every later element must shift by one position, which costs O(n). Iterating over
an array is done with a loop, either over indices (`for i in range(len(a))`) when you need the
position, or directly over elements (`for x in a`) when you do not. Slicing `a[i:j]` builds a
new array containing a copy of that range.

## Example

```python
def max_index(a):
    best = 0
    for i in range(1, len(a)):
        if a[i] > a[best]:
            best = i
    return best

scores = [42, 17, 93, 58]
assert scores[0] == 42 and scores[-1] == 58
assert max_index(scores) == 2
scores[1] = 20                 # O(1) overwrite
assert scores[1:3] == [20, 93] # slice is a copy
print(scores)
```

## Common Mistakes

- Reading one past the end, often from `range(len(a) + 1)` or `a[len(a)]`:

```text
IndexError: list index out of range
```

- Modifying a list while iterating over it with `for x in a`, which skips elements. Iterate
  over a copy or build a new list instead.
- Assuming `a[i:j]` includes index `j`; slices stop before `j`.
- Using `a.insert(0, x)` inside a loop and being surprised it is slow: each insert shifts the
  whole array.

## Builds On

Arrays build on **control flow**. You almost never touch an array without a loop: finding a
maximum, summing values or searching all walk the indices with `for` or `while`, and every
off-by-one bug in an array is really a loop-bound bug. The `max_index` example is a loop with a
condition that updates a variable, exactly the pattern from control flow.
