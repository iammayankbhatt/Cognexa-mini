---
id: functions
name: Functions
reviewed: false
---

## Overview

A function packages a piece of logic under a name so it can be reused, tested and reasoned
about on its own. It takes inputs (parameters), does some work, and hands back an output with
`return`. Functions are how large programs stay readable, and they are the unit that recursion,
the call stack and nearly every algorithm in this course are expressed in.

## How It Works

`def area(w, h):` defines a function; calling `area(3, 4)` binds the parameters `w` and `h`
to the arguments `3` and `4` and runs the body. When the body reaches `return value`, the call
ends and evaluates to `value`. If no `return` is reached, the function returns `None`.

Each call gets its own local scope: names assigned inside the function are local and disappear
when the call finishes. A function can read global names, but assigning to a name anywhere in
the body makes that name local for the whole body. Arguments are passed by object reference:
the function receives the same object the caller passed, so mutating a list argument is
visible to the caller, while rebinding the parameter name is not.

## Example

```python
def mean(values):
    if not values:
        return 0.0
    return sum(values) / len(values)

def add_item(items, item):
    items.append(item)        # mutates the caller's list

data = [2, 4, 6]
add_item(data, 8)
assert data == [2, 4, 6, 8]
assert mean(data) == 5.0
assert mean([]) == 0.0
print(mean(data))
```

## Common Mistakes

- Printing instead of returning. The caller then receives `None`, and a later step fails with
  `TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'`.
- Assigning to a global inside a function without declaring it:

```text
UnboundLocalError: cannot access local variable 'count' where it is not associated with a value
```

- Calling with the wrong number of arguments:
  `TypeError: area() missing 1 required positional argument: 'h'`.
- Using a mutable default such as `def f(items=[])`; the same list is shared across calls.

## Builds On

Functions build on **control flow**. A function body is ordinary control flow: the `if not
values` guard above is a conditional that chooses an early `return`, and most useful functions
contain loops. Understanding how `return` exits the body in the middle of a loop is the same
skill as understanding `break`. Later, the call stack explains what happens in memory when one
function calls another.
