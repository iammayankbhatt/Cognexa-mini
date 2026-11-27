---
id: two_pointers
name: Two Pointers
reviewed: false
---

## Overview

The two-pointer technique scans an array with two indices instead of one. Either they start at
both ends and move toward each other, or they move in the same direction at different speeds.
It turns many brute-force O(n^2) pair searches into O(n) single passes, for problems like pair
sums in sorted arrays, removing duplicates in place, reversing, partitioning and checking
palindromes.

## How It Works

In the opposite-ends pattern, `left` starts at 0 and `right` at `len(a) - 1`. At each step you
look at `a[left]` and `a[right]` and move exactly one pointer based on a rule that safely
discards possibilities. For a target pair sum in a sorted array: if the sum is too small, only
moving `left` right can increase it; if too large, move `right` left.

In the same-direction pattern, a `slow` pointer marks where the next kept element should go
while a `fast` pointer scans ahead. This is how you remove duplicates or filter values in place
with O(1) extra space. A sliding window is a variant where the two pointers bound a contiguous
range that grows and shrinks. In all forms, each pointer moves at most `n` times, so the total
work is O(n).

## Example

```python
def pair_with_sum(a, target):         # a is sorted
    left, right = 0, len(a) - 1
    while left < right:
        s = a[left] + a[right]
        if s == target:
            return (a[left], a[right])
        if s < target:
            left += 1
        else:
            right -= 1
    return None

def dedupe_sorted(a):                 # in place, returns new length
    slow = 0
    for fast in range(1, len(a)):
        if a[fast] != a[slow]:
            slow += 1
            a[slow] = a[fast]
    return slow + 1 if a else 0

assert pair_with_sum([1, 3, 4, 6, 9], 10) == (1, 9)
nums = [1, 1, 2, 3, 3]
assert nums[:dedupe_sorted(nums)] == [1, 2, 3]
print("ok")
```

## Common Mistakes

- Applying the opposite-ends pair-sum trick to an unsorted array, where moving a pointer no
  longer has a guaranteed effect.
- Using `left <= right` and pairing an element with itself.
- Moving both pointers in one step and skipping valid answers.
- Forgetting the empty-array case and reading `a[0]`:

```text
IndexError: list index out of range
```

## Builds On

Two pointers builds on **arrays**. The technique depends on O(1) access at any index from both
ends, which is what an array gives you; `a[right]` is just as cheap as `a[left]`. In-place
variants like `dedupe_sorted` also rely on overwriting array slots, so the array's contiguous,
index-addressed layout is the whole foundation.
