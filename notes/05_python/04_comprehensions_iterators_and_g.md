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

## Deep Dive

**Pull instead of push**

A list holds all its values now. An iterator produces the next value when asked. This change, from having to producing, is what allows a program with 200 MB of memory to process a 500 GB file. It is the same idea as lazy evaluation in Spark, at small scale.

**The protocol is two methods**

An iterable can give you an iterator. An iterator gives the next value or signals that it is finished. A for loop calls these for you. Files, dictionaries, database cursors and generators all follow it, so you can connect them. Because an iterator has a position, it is consumed once. A list can be iterated many times, because each loop creates a new iterator.

**The exhausted iterator bug**

You pass a generator to a function that counts rows, then to one that writes them. The second writes nothing and raises no error. It is a silent data loss. Either materialize deliberately, or design one pass that does both. If a function needs several passes, say so in its type: require a list or a collection, not any iterable.

**Generators as pipelines**

read yields lines, parse yields records, validate yields good ones, batch yields groups, write consumes. Each stage handles one item at a time, so memory is constant and the first output appears early. The order of execution is interleaved: one line travels through all stages before the next is read. Errors therefore appear in the middle of processing, after some output has been written. Plan for that with transactions or staging.

**Cleanup in generators**

A generator that opens a file inside with closes it when it finishes or is closed. If the consumer stops early and keeps a reference, the file may remain open. Use a with around consumption, or contextlib.closing. And if a generator yields inside a transaction, the transaction stays open while the consumer works, possibly for hours.

**Comprehensions: readable up to a point**

One loop and one condition are clear. Two nested loops with conditions are not. A comprehension is for building a value. If you use it only for side effects, write a for loop. A generator expression in sum, any, all, max or join avoids building a temporary list. any and all also stop early.

**Batching**

Databases, APIs and files prefer batches. itertools.batched, available since Python 3.12, groups an iterable. Choose the batch size from measurement: too small wastes round trips, too large wastes memory and makes a retry expensive. 1,000 to 10,000 rows is a common range to try first.

**itertools, worth knowing**

chain joins iterables, islice takes a part, groupby groups consecutive equal keys, pairwise gives neighbors, accumulate gives running totals, tee duplicates an iterator but stores items in between and can use much memory. groupby on unsorted data gives several groups for the same key, which is the most common misuse.

**When not to be lazy**

Small data used several times is simpler as a list. Debugging lazy chains is harder. If you must sort, you need everything anyway, or an external sort. And laziness with changing sources can give inconsistent results: a generator over a list that you modify while iterating will surprise you.

**The k largest of a stream**

To find the 10 largest values of a billion, do not sort. Keep a heap of 10 and replace the smallest when a larger value arrives. Time grows with n log k, memory with k. This pattern, bounded state over a stream, is a favorite interview topic.

**Lost rows and bounded memory**

```python
import heapq

rows = (n for n in range(5))
print(sum(1 for _ in rows), list(rows))
print(heapq.nlargest(3, (n * 37 % 101 for n in range(1000))))
```

**Output:** 5 [] because the first pass consumed everything, then [100, 100, 100]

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

## Interview Answers in Depth

**Process a 100 GB log file on a machine with 4 GB of memory. How?**

**Strong answer:** I stream it line by line, parse and validate with generators, keep only bounded state, and write in batches. For counts per key I keep a dictionary if the number of keys is small. Otherwise I partition keys to temporary files by hash and process each, or use an external sort or an engine such as DuckDB. I record progress, so it can resume.

**Follow-up: the top 100 users by bytes?** Aggregate per user first, with partitioning if necessary, then a heap of 100.

**Trap:** reading with readlines.

**Generator or list?**

**Strong answer:** A generator for large or unlimited data used once, with constant memory and early results. A list for small data, repeated passes, length or indexing. I am careful that generators are consumed once.

**What does yield do?**

**Strong answer:** It makes the function a generator. Calling it returns an iterator. Each next runs to the next yield, returns the value and suspends with its local state. yield from delegates to another iterable.

## Links

- Performance and Memory Profiling
- File and Object Storage Ingestion
