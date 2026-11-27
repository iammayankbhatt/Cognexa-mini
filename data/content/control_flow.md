---
id: control_flow
name: Control Flow
reviewed: false
---

## Overview

Control flow is the order in which statements run. Without it a program would execute every
line exactly once from top to bottom. Conditionals (`if`, `elif`, `else`) choose between
paths, and loops (`for`, `while`) repeat a block. Almost every algorithm in this course is a
carefully designed loop or a carefully chosen condition, so reading and tracing control flow
is a core skill.

## How It Works

An `if` statement evaluates a condition to `True` or `False` and runs exactly one matching
branch. A `for` loop iterates over a sequence, binding the loop variable to each element in
turn; `range(n)` produces `0, 1, ..., n-1`. A `while` loop re-checks its condition before
each iteration and keeps going until the condition becomes false, so something inside the
loop must change the variables the condition depends on.

`break` leaves the innermost loop immediately, and `continue` skips to the next iteration.
A loop invariant is a fact that is true before and after every iteration; stating one is the
easiest way to convince yourself a loop is correct. Nested loops multiply work: a loop of `n`
steps inside another loop of `n` steps runs the body `n * n` times.

## Example

```python
def first_negative(values):
    for i in range(len(values)):
        if values[i] < 0:
            return i          # leave as soon as we find it
    return -1

count = 0
n = 10
while n > 1:                  # n changes every iteration, so the loop ends
    n = n // 2
    count += 1

assert first_negative([4, 7, -2, 5]) == 2
assert first_negative([1, 2]) == -1
assert count == 3
print("ok")
```

## Common Mistakes

- Infinite loops: a `while` loop whose condition never changes, for example forgetting
  `i += 1`. The program hangs with no error until you press Ctrl+C:

```text
KeyboardInterrupt
```

- Off-by-one errors: `range(1, n)` stops at `n - 1`, and `range(len(a) + 1)` goes one
  index too far, which later raises `IndexError: list index out of range`.
- Indentation errors that silently move a statement inside or outside a loop, or raise
  `IndentationError: expected an indented block`.
- Writing `if x = 5:` instead of `if x == 5:`, which gives `SyntaxError: invalid syntax`.

## Builds On

Control flow builds on **variables and memory**. A condition is an expression over the current
values of variables, and a loop only terminates because assignments inside it change those
values. If you are unsure what `n = n // 2` does to the name `n`, the loop above cannot be
traced; tracing a loop is just tracking how variable bindings change on each pass.
