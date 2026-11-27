---
id: variables_memory
name: Variables and Memory
reviewed: false
---

## Overview

A variable is a name that refers to a value stored somewhere in the computer's memory. Every
program you write is, at bottom, a sequence of steps that reads values, computes new ones and
binds names to them. Understanding what assignment really does is the foundation for every
data structure later in the course, because arrays, linked lists and trees are all built from
names pointing at values in memory.

## How It Works

In Python, `x = 5` creates an integer object `5` in memory and binds the name `x` to it. The
name is a label, not a box. Writing `y = x` does not copy the value; it makes `y` a second
label for the same object. You can inspect an object's identity with `id()`, and compare
identity with `is`, while `==` compares values.

Values are either immutable (int, float, str, tuple) or mutable (list, dict, set). When you
"change" an immutable value, Python actually creates a new object and rebinds the name. When
you change a mutable value, every name bound to that object sees the change. Reassigning a
name (`x = 10`) never affects other names; mutating an object (`items.append(3)`) affects all
names that share it.

## Example

```python
x = 5
y = x          # y labels the same object as x
x = x + 1      # creates a new int 6 and rebinds x
assert (x, y) == (6, 5)

a = [1, 2]
b = a          # b and a share one list
b.append(3)    # mutation is visible through both names
assert a == [1, 2, 3]
assert a is b
print(x, y, a)
```

## Common Mistakes

- Using a name before assigning it:

```text
NameError: name 'total' is not defined
```

- Expecting `b = a` to copy a list. Use `a.copy()` or `list(a)` when you need an independent
  copy.
- Using `is` to compare numbers or strings. `is` checks identity, so `x is 1000` may be
  `False` even when `x == 1000`. Use `==` for values and keep `is` for `None`.
- Forgetting that strings are immutable: `s.upper()` returns a new string and leaves `s`
  unchanged unless you write `s = s.upper()`.

## Builds On

Variables and memory is the starting point of the graph and has no prerequisites. It only
assumes you can run a Python file and read its output. Everything else builds on it: control
flow decides which assignments run, pointers and references generalise the idea of a name
referring to an object, and every data structure is a pattern of names and memory.
