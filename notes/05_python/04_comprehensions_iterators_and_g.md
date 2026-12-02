# Comprehensions, Iterators and Generators

## Summary

Comprehensions build collections clearly. **Iterators and generators process one item at a time**, which can keep memory use low.

## Key Concepts

| Tool | Result |
|---|---|
| List comprehension | Builds a list now |
| Dict or set comprehension | Builds a dict or set now |
| Generator expression | Produces values later |
| yield | Returns a value and pauses |

- An **iterable** can create an iterator
- An **iterator** produces values with next()
- Most iterators can be consumed only once

## Examples

**Build collections**

```python
rows = [{"id": 1, "total": 20}, {"id": 2, "total": 80}]
print([row["id"] for row in rows if row["total"] > 50])
print({row["id"]: row["total"] for row in rows})
```

**Output:** [2], then {1: 20, 2: 80}

**Create a streaming pipeline**

```python
def read():
    yield from ["10", "bad", "30"]

def parse(values):
    for value in values:
        try:
            yield int(value)
        except ValueError:
            continue

print(sum(parse(read())))
```

**Output:** 40. Production code should count or store rejected rows.

**Process batches**

```python
from itertools import islice

def batches(items, size):
    iterator = iter(items)
    while batch := list(islice(iterator, size)):
        yield batch

print(list(batches(range(7), 3)))
```

**Output:** [[0, 1, 2], [3, 4, 5], [6]]

**See one-time consumption**

```python
values = (n * n for n in range(3))
print(list(values), list(values))
```

**Output:** [0, 1, 4] []

**Group consecutive rows**

```python
from itertools import groupby

rows = [("Porto", 10), ("Lisbon", 20), ("Porto", 30)]
rows.sort(key=lambda row: row[0])
for city, group in groupby(rows, key=lambda row: row[0]):
    print(city, sum(amount for _, amount in group))
```

**Output:** Lisbon 20, then Porto 40

## Common Pitfalls

- Reusing an exhausted generator
- Building a list when one value at a time is enough
- Using groupby on unsorted data
- Writing a comprehension that is hard to read

## Interview Questions

**1. Iterable or iterator?**

An iterable provides an iterator. An iterator produces the next value.

**2. Why use a generator?**

It can process large input without keeping all of it in memory.

**3. What does yield do?**

It produces a value and pauses the function until the next request.

## Links

- Performance and Memory Profiling
- File and Object Storage Ingestion
