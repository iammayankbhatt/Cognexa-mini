---
id: hash_functions
name: Hash Functions
reviewed: false
---

## Overview

A hash function maps a key, such as a string, number or tuple, to an integer called a hash
code. Taken modulo the size of an array, that integer becomes a bucket index. Hash functions are
what let dictionaries and sets jump straight to the right slot instead of searching, and they
also appear in checksums, deduplication and caching.

## How It Works

A good hash function for data structures has three properties. It is deterministic: equal keys
always produce equal hashes. It is fast to compute. And it spreads different keys evenly across
buckets so few of them land in the same slot. When two different keys map to the same bucket,
that is a collision; collisions are unavoidable because there are more possible keys than
buckets, so tables must handle them.

To turn a hash into an index: `index = hash(key) % capacity`. A simple string hash is the
polynomial rolling hash, which combines character codes as `h = h * 31 + ord(c)`, so that order
matters and "ab" differs from "ba". In Python, `hash()` works only on hashable objects:
immutable values like ints, strings and tuples of hashables. Mutable objects like lists cannot
be hashed, because their hash would change when they change and the key would be lost.

## Example

```python
def poly_hash(s, capacity=101):
    h = 0
    for c in s:
        h = h * 31 + ord(c)
    return h % capacity

assert poly_hash("ab") != poly_hash("ba")      # order matters
assert poly_hash("cat") == poly_hash("cat")    # deterministic
buckets = [poly_hash(w, 8) for w in ["ant", "bee", "cat", "dog"]]
assert all(0 <= b < 8 for b in buckets)        # valid array indexes

try:
    hash([1, 2])
except TypeError as err:
    print(err)
```

## Common Mistakes

- Using a list as a dictionary key or set member:

```text
TypeError: unhashable type: 'list'
```

  Convert it to a tuple first.
- Writing a hash that ignores order, such as summing character codes, so every anagram
  collides.
- Forgetting the modulo and indexing far past the end of the bucket array.
- Expecting `hash()` of a string to be the same across Python runs; string hashing is
  randomised per process.

## Builds On

Hash functions build on **arrays**. The whole point of a hash is to produce an array index:
`hash(key) % capacity` picks a slot in a fixed-size array, and the O(1) indexing of arrays is
what makes that jump instant. Without the array of buckets, a hash code is just a number with
nothing to index.
