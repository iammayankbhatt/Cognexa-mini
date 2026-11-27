---
id: hash_tables
name: Hash Tables
reviewed: false
---

## Overview

A hash table stores key-value pairs and finds a key in O(1) time on average. Python's `dict`
and `set` are hash tables. They are the most common tool for speeding up algorithms: counting
frequencies, remembering what you have seen, grouping items and answering "does this exist?"
instantly, often turning an O(n^2) solution into O(n).

## How It Works

The table is an array of buckets. To insert or look up a key, hash it and take the result
modulo the number of buckets to get an index. Different keys can collide in one bucket.
Separate chaining stores a small linked list (or list) of entries in each bucket and scans it;
open addressing probes other slots until it finds a free one. CPython's dict uses open
addressing.

The load factor is entries divided by buckets. As it rises, chains get longer and lookups slow
down, so the table resizes, typically doubling, and rehashes every entry into the larger array.
Like dynamic-array growth, this keeps operations amortised O(1). The worst case is O(n), when
many keys collide, but a good hash function makes it rare.

## Example

```python
class ChainedHashTable:
    def __init__(self, capacity=8):
        self.buckets = [[] for _ in range(capacity)]

    def put(self, key, value):
        bucket = self.buckets[hash(key) % len(self.buckets)]
        for pair in bucket:
            if pair[0] == key:
                pair[1] = value          # update existing key
                return
        bucket.append([key, value])      # chain on collision

    def get(self, key):
        for k, v in self.buckets[hash(key) % len(self.buckets)]:
            if k == key:
                return v
        raise KeyError(key)

table = ChainedHashTable()
for word in ["a", "b", "a"]:
    table.put(word, 1 if word == "b" else 2)
assert table.get("a") == 2 and table.get("b") == 1

counts = {}
for ch in "banana":
    counts[ch] = counts.get(ch, 0) + 1
assert counts == {"b": 1, "a": 3, "n": 2}
print(counts)
```

## Common Mistakes

- Reading a missing key with `d[key]`:

```text
KeyError: 'x'
```

  Use `d.get(key, default)` or `collections.Counter`/`defaultdict`.
- Mutating a dictionary while iterating over it: `RuntimeError: dictionary changed size during
  iteration`.
- Assuming dictionaries are sorted by key; they preserve insertion order only.

## Builds On

Hash tables build on **hash functions** and **singly linked lists**. The hash function converts
each key into a bucket index, which is the step that makes lookup O(1). Separate chaining uses a
linked list per bucket so that colliding keys can share a slot: insertion appends to the chain
and lookup walks it, exactly the traversal you learned for singly linked lists.
