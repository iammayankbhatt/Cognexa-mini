---
id: backtracking
name: Backtracking
reviewed: false
---

## Overview

Backtracking systematically searches all candidate solutions by building them one choice at a
time and abandoning a partial candidate as soon as it cannot lead to a valid solution. It solves
"generate all" and constraint problems: permutations, subsets, combinations, N-Queens, Sudoku and
word search. It is a structured, pruned version of brute force.

## How It Works

Think of the choices as a decision tree. At each step you choose an option, recurse to make the
remaining choices, then undo the option so the next one can be tried; that undo is the "backtrack".
The usual template is: if the partial solution is complete, record a copy of it; otherwise, for
each valid choice, apply it, recurse, and revert it.

Pruning is what makes backtracking practical. Before recursing, check constraints, such as
whether a queen is attacked or whether the running sum already exceeds the target, and skip
choices that cannot work. The worst case is still exponential, like O(2^n) for subsets or O(n!)
for permutations, because the output itself can be that large, but pruning cuts huge parts of the
tree in practice.

## Example

```python
def subsets(nums):
    result, path = [], []

    def build(i):
        if i == len(nums):
            result.append(path[:])      # record a copy
            return
        build(i + 1)                    # choice 1: skip nums[i]
        path.append(nums[i])            # choice 2: take nums[i]
        build(i + 1)
        path.pop()                      # undo the choice

    build(0)
    return result

def combination_sum(cands, target, start=0, path=()):
    if target == 0:
        return [list(path)]
    found = []
    for i in range(start, len(cands)):
        if cands[i] <= target:          # prune impossible branches
            found += combination_sum(cands, target - cands[i], i, path + (cands[i],))
    return found

assert len(subsets([1, 2, 3])) == 8
assert sorted(combination_sum([2, 3, 6, 7], 7)) == [[2, 2, 3], [7]]
print(subsets([1, 2]))
```

## Common Mistakes

- Appending `path` instead of `path[:]`, so every recorded result is the same list, emptied at the
  end.
- Forgetting to undo the choice (`path.pop()`), which leaks state into later branches.
- Missing pruning, making the search far too slow on bigger inputs.
- No stopping condition:

```text
RecursionError: maximum recursion depth exceeded
```

## Builds On

Backtracking builds on **recursion**. Each level of the decision tree is one recursive call; the
base case recognises a complete candidate; and returning from a call is the moment the search
backs up to try the next option. Understanding how each frame keeps its own `i` while sharing
`path` explains why the explicit undo is needed.
