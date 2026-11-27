---
id: recursion
name: Recursion
reviewed: false
---

## Overview

Recursion is a way of solving a problem by solving smaller instances of the same problem. A
recursive function calls itself on a smaller input and combines the result. It is the natural
fit for self-similar structures such as trees, nested lists and divide-and-conquer algorithms,
and it is the foundation of DFS, backtracking and dynamic programming.

## How It Works

Every correct recursive function has two parts. The base case answers the smallest inputs
directly without recursing. The recursive case reduces the input (for example `n - 1`, or the
left half of a list) and calls the function on it, trusting that call to return the right
answer for the smaller input. Each step must move strictly closer to a base case.

At runtime each pending call is a separate frame on the call stack with its own copy of the
parameters, so `factorial(4)` creates frames for 4, 3, 2, 1 and 0. The deepest call returns
first, and results are combined as the frames unwind. The number of frames alive at once is
the recursion depth, which is what limits how big an input recursion can handle in Python.

## Example

```python
def factorial(n):
    if n == 0:                 # base case
        return 1
    return n * factorial(n - 1)  # smaller input

def total(nested):
    s = 0
    for item in nested:
        s += total(item) if isinstance(item, list) else item
    return s

assert factorial(5) == 120
assert total([1, [2, [3, 4]], 5]) == 15
print(factorial(5), total([1, [2, [3, 4]], 5]))
```

## Common Mistakes

- No base case, or a recursive step that does not shrink the input (`f(n)` calling `f(n)`):

```text
RecursionError: maximum recursion depth exceeded in comparison
```

- A base case that is never reached, e.g. checking `n == 0` while stepping `n - 2` from an odd
  number.
- Forgetting to `return` the recursive result, so the function returns `None` and fails with
  `TypeError: unsupported operand type(s) for *: 'int' and 'NoneType'`.
- Exponential blow-up from repeated subcalls, like naive `fib(n - 1) + fib(n - 2)`.

## Builds On

Recursion builds on **the call stack**. A recursive call is an ordinary function call, so it
pushes a frame; the call stack is what keeps each level's `n` separate and resumes
`n * factorial(n - 1)` after the deeper call returns. The same model explains the main failure:
when the base case is missing or the input is too deep, frames pile up until Python raises
`RecursionError`. If that error confuses you, revisit the call stack first.
