---
id: strings
name: Strings
reviewed: false
---

## Overview

A string is a sequence of characters, such as a word, a line of a file or a DNA sequence.
String problems are everywhere in interviews and real code: reversing text, checking
palindromes, counting characters, comparing anagrams and parsing input. In Python strings are
immutable, which shapes how you write efficient string code.

## How It Works

A Python `str` behaves like a read-only array of characters. You can index it (`s[0]`), slice
it (`s[1:4]`), loop over it and take its length in O(1). Because it is immutable, operations
like `s.upper()`, `s.replace()` or `s + t` always build a new string; the original never
changes.

Building a long string by repeated `+=` inside a loop can cost O(n^2) because each step copies
everything built so far. The idiomatic fix is to collect pieces in a list and call
`"".join(pieces)` once at the end. Converting a string to a list (`list(s)`) gives you a
mutable array of characters when you really need in-place edits. Characters can be compared
directly, and `ord(c)` gives the numeric code, which is handy for counting letters in a
26-slot array.

## Example

```python
def is_palindrome(s):
    cleaned = [c.lower() for c in s if c.isalnum()]
    return cleaned == cleaned[::-1]

def compress(s):
    pieces = []
    i = 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]:
            j += 1
        pieces.append(s[i] + str(j - i))
        i = j
    return "".join(pieces)

assert is_palindrome("A man, a plan, a canal: Panama")
assert compress("aaabcc") == "a3b1c2"
print(compress("aaabcc"))
```

## Common Mistakes

- Trying to change a character in place:

```text
TypeError: 'str' object does not support item assignment
```

- Forgetting that `s.strip()` or `s.lower()` returns a new string, so `s.lower()` on its own
  line does nothing useful.
- Concatenating with `+=` inside a large loop instead of `"".join`.
- Mixing types: `"Total: " + 5` raises `TypeError: can only concatenate str (not "int") to str`.

## Builds On

Strings build on **arrays**. Indexing, slicing and the two nested `while` loops in `compress`
are array techniques applied to characters: `s[j]` is O(1) because a string is stored like an
array, and `cleaned[::-1]` is an array slice. Once you see a string as an array that cannot be
modified, the cost of `+=` and the reason for `join` follow directly.
