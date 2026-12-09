# Python Coding Questions

## Overview

Python rounds for data engineers are usually **practical data manipulation**, not hard algorithm puzzles: parse a file, group and count, merge records, flatten JSON, deduplicate, process a large file in chunks, call an API with retries. Some companies add classic LeetCode-style problems (easy to medium) on arrays, strings, hash maps and sometimes heaps. Interviewers look at **correctness, clean structure, edge cases, complexity, and tests**.

| Topic | What to know well |
|---|---|
| Built-in types | list, dict, set, tuple; when each is O(1) or O(n) |
| collections | Counter, defaultdict, deque, namedtuple |
| Iteration | comprehensions, generators, enumerate, zip, itertools (groupby, chain, islice) |
| Sorting | sorted with key, stable sort, sorting by several keys |
| Strings | split, join, strip, f-strings, regular expressions basics |
| Files and formats | csv module, json, reading large files line by line |
| Errors | try, except, raise, custom exceptions, retries |
| Complexity | Big O of your solution and of the obvious alternative |
| Testing | pytest functions, parametrize, edge cases |

**How to answer a coding question**

- Repeat the problem and ask about input size, format, invalid data and expected output
- Give the simple solution and its complexity first, then improve if needed
- Write small functions with clear names, then run through an example by hand
- Mention tests: empty input, one element, duplicates, bad records

## Questions

1. Count the top 3 most frequent words in a text, ignoring case and punctuation.
1. Flatten a nested JSON object into dotted keys.
1. Merge overlapping time intervals.
1. Deduplicate records by key, keeping the latest version.
1. Process a 50 GB CSV file that does not fit in memory.
1. Call a flaky API with retries and exponential back-off.
1. Find two numbers in a list that add up to a target.
1. What is the difference between a list and a generator, and when does it matter?

## Answers

**1. Top 3 words.**

**Strong answer:** Normalize with a regular expression, then Counter; O(n) time.

```python
import re
from collections import Counter

text = "The cat and the hat. THE end, and the cat!"
words = re.findall(r"[a-z']+", text.lower())
print(Counter(words).most_common(3))
```

**Output:** [('the', 4), ('cat', 2), ('and', 2)]. most_common keeps first-seen order for equal counts; say so if ties matter.

**2. Flatten nested JSON.**

**Strong answer:** Recursion over dictionaries; decide how to handle lists (here: index in the key).

```python
def flatten(obj, prefix=""):
    out = {}
    items = obj.items() if isinstance(obj, dict) else enumerate(obj)
    for k, v in items:
        key = f"{prefix}.{k}" if prefix else str(k)
        if isinstance(v, (dict, list)) and v:
            out.update(flatten(v, key))
        else:
            out[key] = v
    return out

print(flatten({"id": 7, "user": {"name": "Ana", "tags": ["a", "b"]}, "meta": {}}))
```

**Output:** {'id': 7, 'user.name': 'Ana', 'user.tags.0': 'a', 'user.tags.1': 'b', 'meta': {}}. Empty containers are kept as values so no field disappears.

**3. Merge overlapping intervals.**

**Strong answer:** Sort by start, then extend the last interval or append a new one; O(n log n).

```python
def merge(intervals):
    out = []
    for s, e in sorted(intervals):
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return out

print(merge([(9, 12), (1, 3), (2, 6), (8, 10), (15, 18)]))
```

**Output:** [[1, 6], [8, 12], [15, 18]]

**4. Keep the latest record per key.**

**Strong answer:** One pass with a dictionary; compare timestamps instead of trusting input order.

```python
rows = [{"id": 1, "ts": "2026-12-01", "v": "a"}, {"id": 2, "ts": "2026-12-02", "v": "b"}, {"id": 1, "ts": "2026-12-03", "v": "c"}, {"id": 1, "ts": "2026-11-30", "v": "old"}]
latest = {}
for r in rows:
    if r["id"] not in latest or r["ts"] > latest[r["id"]]["ts"]:
        latest[r["id"]] = r
print(sorted((k, v["v"]) for k, v in latest.items()))
```

**Output:** [(1, 'c'), (2, 'b')]. ISO date strings compare correctly as text; real timestamps should be parsed.

**5. A 50 GB CSV file.**

**Strong answer:** Stream it: read line by line or in chunks, keep only aggregates in memory, and never load the whole file. For heavy work use DuckDB or Polars, which stream and use all cores.

```python
import csv, io
from collections import defaultdict

data = io.StringIO("country,amount\nDE,10\nFR,5\nDE,7\nFR,bad\n")
totals, bad = defaultdict(float), 0
for row in csv.DictReader(data):
    try:
        totals[row["country"]] += float(row["amount"])
    except ValueError:
        bad += 1
print(dict(totals), bad)
```

**Output:** {'DE': 17.0, 'FR': 5.0} 1. Memory stays constant whatever the file size, and bad rows are counted instead of crashing the job.

**6. Retries with exponential back-off.**

**Strong answer:** Retry only transient errors, cap the attempts, add jitter in production, and log each failure.

```python
import pytest

class Transient(Exception):
    pass

def with_retry(fn, attempts=4, base=0.0):
    import time
    for i in range(attempts):
        try:
            return fn()
        except Transient:
            if i == attempts - 1:
                raise
            time.sleep(base * 2 ** i)

def test_succeeds_after_two_failures():
    calls = {"n": 0}
    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise Transient()
        return "ok"
    assert with_retry(flaky) == "ok" and calls["n"] == 3

def test_gives_up():
    def always():
        raise Transient()
    with pytest.raises(Transient):
        with_retry(always, attempts=2)
```

**Result:** 2 passed. Mentioning tests unprompted is a strong signal.

**7. Two numbers that add up to a target.**

**Strong answer:** One pass with a dictionary of seen values gives O(n) instead of the O(n squared) double loop.

```python
def two_sum(nums, target):
    seen = {}
    for i, n in enumerate(nums):
        if target - n in seen:
            return seen[target - n], i
        seen[n] = i
    return None

print(two_sum([3, 8, 11, 4], 12), two_sum([1, 2], 9))
```

**Output:** (1, 3) None

**8. List versus generator.**

**Strong answer:** A list holds all items in memory; a generator produces items one at a time and can be consumed only once. For large files and pipelines, generators keep memory flat. A list is needed when you must index, reuse or know the length.

## Mistakes to Avoid

- Coding before asking about input size and bad data
- Loading huge files fully into memory
- Mutable default arguments such as def f(x=[])
- Catching every exception silently with a bare except
- Not stating the complexity of your solution
- Forgetting to test with empty input

## Practice Log

| Date | Problem | Approach | Complexity | Mistake and fix |
|---|---|---|---|---|
| example | Merge intervals | Sort then sweep | O(n log n) | Forgot to sort first |

## Links

- Comprehensions, Iterators and Generators
- Testing with pytest
- Error Handling and Logging
