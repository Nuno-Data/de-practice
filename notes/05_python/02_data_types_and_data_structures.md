# Data Types and Data Structures

## Summary

Python structures differ in **order, mutability, uniqueness and lookup cost**. Choosing the right one makes pipelines clearer and faster.

## Key Concepts

| Type | Mutable | Good for |
|---|---|---|
| list | Yes | Ordered items |
| tuple | No | Fixed records and keys |
| dict | Yes | Key lookup |
| set | Yes | Uniqueness and membership |
| str, int, float, bool | No | Basic values |
| deque | Yes | Queue at both ends |
| Decimal | No | Exact decimal arithmetic |

- Dict and set lookup is constant time on average
- Lists need a linear search for membership
- Assignment copies a reference, not the object

## Examples

**Choose a structure**

```python
orders = [{"id": 1, "city": "Porto"}, {"id": 2, "city": "Lisbon"}]
by_id = {order["id"]: order for order in orders}
cities = {order["city"] for order in orders}
print(by_id[2]["city"], sorted(cities))
```

**Output:** Lisbon ['Lisbon', 'Porto']

**Count and group**

```python
from collections import Counter, defaultdict

events = [("Ana", 10), ("Rui", 20), ("Ana", 30)]
groups = defaultdict(list)
for name, amount in events:
    groups[name].append(amount)
print(dict(groups))
print(Counter(name for name, amount in events))
```

**Output:** Ana has [10, 30] and Rui has [20]. The counts are 2 and 1.

**Use Decimal for money**

```python
from decimal import Decimal

print(0.1 + 0.2 == 0.3)
print(Decimal("0.1") + Decimal("0.2") == Decimal("0.3"))
```

**Output:** False, then True

**Understand copies**

```python
from copy import deepcopy

original = {"tags": ["new"]}
shallow = original.copy()
independent = deepcopy(original)
original["tags"].append("paid")
print(shallow, independent)
```

**Output:** {'tags': ['new', 'paid']} {'tags': ['new']}

**Use a queue**

```python
from collections import deque

queue = deque(["first", "second"])
queue.append("third")
print(queue.popleft(), list(queue))
```

**Output:** first ['second', 'third']

## Common Pitfalls

- Using a list for repeated membership tests
- Using floats for exact money calculations
- Sharing a mutable object by accident
- Relying on set order

## Interview Questions

**1. List or tuple?**

Lists are mutable. Tuples are immutable and can be keys if their contents are hashable.

**2. Why is dictionary lookup fast?**

It uses a hash table, with constant-time lookup on average.

**3. Shallow or deep copy?**

A shallow copy shares nested objects. A deep copy normally duplicates them.

## Links

- Comprehensions, Iterators and Generators
- Python Coding Questions
