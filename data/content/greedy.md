---
id: greedy
name: Greedy Algorithms
reviewed: false
---

## Overview

A greedy algorithm builds a solution step by step, always taking the choice that looks best right
now and never reconsidering it. When it works, it is simple and fast, often just a sort followed
by one pass. Classic examples are interval scheduling, making change with standard coins, Huffman
coding, minimum spanning trees and Dijkstra's shortest paths. The hard part is knowing when greedy
is actually correct.

## How It Works

Most greedy algorithms follow the same recipe: sort the items by a well-chosen key, then scan them
once, accepting each item if it is compatible with the choices made so far. For activity
selection, the goal is to fit as many non-overlapping meetings as possible. Sorting by earliest
finish time and taking every meeting that starts after the last accepted one ends is optimal,
because finishing early leaves the most room for the rest.

Correctness needs two properties. The greedy choice property says some optimal solution starts
with the greedy choice. Optimal substructure says that after making it, the rest is a smaller
instance of the same problem. These are usually proved with an exchange argument: take any optimal
solution and swap its first choice for the greedy one without making it worse. If no such argument
exists, greedy may fail and dynamic programming is often needed.

## Example

```python
def max_meetings(intervals):
    count, last_end = 0, float("-inf")
    for start, end in sorted(intervals, key=lambda iv: iv[1]):  # earliest finish
        if start >= last_end:
            count += 1
            last_end = end
    return count

def greedy_change(amount, coins):
    used = []
    for c in sorted(coins, reverse=True):
        while amount >= c:
            amount -= c
            used.append(c)
    return used

assert max_meetings([(1, 4), (3, 5), (0, 6), (5, 7), (8, 9), (5, 9)]) == 3
assert greedy_change(63, [1, 5, 10, 25]) == [25, 25, 10, 1, 1, 1]
assert len(greedy_change(6, [1, 3, 4])) == 3   # 4+1+1, but 3+3 uses 2 coins
print("ok")
```

## Common Mistakes

- Sorting by the wrong key, such as start time or duration for activity selection.
- Assuming greedy coin change is always optimal; with coins {1, 3, 4} it is not.
- Skipping the proof and trusting a few passing examples. Judges then report:

```text
Wrong Answer
```

## Builds On

Greedy algorithms build on **elementary sorts**. Nearly every greedy algorithm begins by sorting by
the right key (finish time, value per weight, largest coin), so understanding sorting order,
stability and its cost is the first step. The O(n log n) sort usually dominates the running time,
followed by a single O(n) pass.
