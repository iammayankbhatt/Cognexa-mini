---
id: time_complexity
name: Time Complexity
reviewed: false
---

## Overview

Time complexity describes how an algorithm's running time grows as its input size `n` grows.
Big-O notation keeps only the dominant growth term and drops constants, so an algorithm doing
`3n + 7` steps is O(n). It lets you compare algorithms without a stopwatch and predict whether
a solution will finish in time on large inputs.

## How It Works

Count the basic steps as a function of `n`, then keep the fastest-growing term. A single loop
over the input is O(n). Two nested loops over the input are O(n^2). An algorithm that halves
the remaining work each step, like binary search, is O(log n). Constant-time operations such
as indexing an array or a dictionary lookup are O(1).

Common classes from fastest to slowest: O(1), O(log n), O(n), O(n log n), O(n^2), O(2^n).
Usually we state the worst case, because it is a guarantee. Sequential blocks add (O(n) then
O(n^2) is O(n^2)); nested blocks multiply. As a rough rule, about 10^7 to 10^8 simple
operations run in a second, so O(n^2) is fine for n = 1,000 but too slow for n = 10^6.

## Example

```python
def has_duplicate_slow(a):          # O(n^2): nested loops
    for i in range(len(a)):
        for j in range(i + 1, len(a)):
            if a[i] == a[j]:
                return True
    return False

def has_duplicate_fast(a):          # O(n): one pass with a set
    seen = set()
    for x in a:
        if x in seen:
            return True
        seen.add(x)
    return False

data = list(range(2000)) + [7]
assert has_duplicate_slow(data) and has_duplicate_fast(data)
print("both agree")
```

## Common Mistakes

- Missing hidden loops: `x in some_list` and `a.index(x)` are O(n), so calling them inside a
  loop gives O(n^2).
- Judging speed from tiny inputs; differences appear only as `n` grows. Online judges report:

```text
Time Limit Exceeded
```

- Keeping constants and lower terms, like writing O(2n + 5) instead of O(n).
- Assuming every loop is O(n); a loop that halves `n` runs O(log n) times.

## Builds On

Time complexity builds on **control flow**. Analysis is counting how many times loops run:
the nested `for` loops in `has_duplicate_slow` give `n * n` iterations, and a `while` loop
that halves its variable runs about log2(n) times. If you can trace exactly how often a loop
body executes, you can derive its Big-O.
