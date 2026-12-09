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

## Deep Dive

**Names are labels, not boxes**

In Python a variable is a name attached to an object. b = a does not copy anything: it attaches a second label to the same object. If the object is mutable, a change through one label is visible through the other. Most confusing bugs with lists, dictionaries and default arguments come from imagining boxes instead of labels.

**Mutable and immutable**

Numbers, strings, tuples and frozensets cannot change. Lists, dictionaries and sets can. An immutable object is safe to share and can be a dictionary key if its contents are hashable. A tuple that contains a list is not hashable, because the list inside can change. When you add to a string in a loop, you create a new string each time, so collect parts in a list and join once.

**How a dictionary finds a key so quickly**

It computes the hash of the key, which gives a position in a table. If the position holds another key, it looks at alternative positions. On average this takes constant time, however many entries there are. It requires that equal objects have equal hashes and that the hash never changes, which is why keys must be hashable. In the worst case, with many collisions, it degrades, but normal data rarely shows this. Dictionaries remember insertion order. Sets work similarly and do not promise order.

**Complexity you must know by heart**

| Operation | List | Dict or set |
|---|---|---|
| Membership test | n | 1 on average |
| Append or add | 1 amortized | 1 on average |
| Insert at the start | n | Not applicable |
| Access by index | 1 | Not applicable |
| Delete by value or key | n | 1 on average |
| Sort | n log n | Not applicable |

Checking 100,000 orders against a list of 50,000 customers makes up to 5 billion comparisons. With a set it makes 100,000 lookups. This one change turns minutes into milliseconds and is the most frequent optimization in interviews.

**Amortized, explained**

A list reserves extra space. Most appends use it. Occasionally it must allocate a larger block and copy, which takes longer, but happens so rarely that the average stays constant. Inserting at the front always shifts everything, so use deque for queues.

**Floating point is not decimal**

Binary fractions cannot represent 0.1 exactly. Errors are tiny but accumulate, and equality tests fail. Use Decimal created from strings for money, or integer cents. Compare floats with a tolerance. Remember that round in Python rounds halves to the nearest even number, so round(2.5) is 2, which surprises accountants.

**Copies**

A shallow copy duplicates the outer container and shares the inner objects. A deep copy duplicates everything, and is slow for large structures. In pipelines, prefer building new objects over modifying shared ones: it makes functions predictable and tests simple. [[0] * 3] * 3 creates three references to the same inner list, a classic trap.

**Choosing a record type**

A plain dictionary is flexible but a misspelled key is found only at run time. A tuple is compact but positions are easy to confuse. A namedtuple or dataclass gives names and tools. Pydantic validates external data. TypedDict documents dictionaries for type checkers. Choose by the boundary: validate where data enters, and use light objects inside.

**Memory**

A Python integer takes about 28 bytes and a list adds 8 bytes per reference. Ten million integers in a list need several hundred megabytes, while an array of 64-bit integers needs 80. This is why NumPy, Arrow and Polars exist: they store values together without one object per value.

**Labels and shared inner lists**

```python
grid = [[0] * 2] * 2
grid[0][0] = 9
print(grid)
safe = [[0] * 2 for _ in range(2)]
safe[0][0] = 9
print(safe)
print(round(2.5), round(3.5))
```

**Output:** [[9, 0], [9, 0]], then [[9, 0], [0, 0]], then 2 4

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

## Interview Answers in Depth

**How does a Python dictionary work?**

**Strong answer:** It is a hash table. The key's hash determines a slot, and collisions are resolved by probing. Lookups, inserts and deletes are constant time on average. Keys must be hashable and their equality consistent with the hash. It preserves insertion order. When it becomes too full it resizes, so an insert is amortized constant.

**Follow-up: why can a list not be a key?** It is mutable, so its value and hash could change while it is stored.

**Find the first non-repeating item in a list.**

**Strong answer:** Count with a Counter in one pass, then scan again and return the first with count 1. It is linear in time and uses memory for distinct items. I clarify what to return when there is none and whether order matters.

**Trap:** nested loops, which are quadratic.

**Shallow versus deep copy?**

**Strong answer:** Shallow copies the container but shares nested objects. Deep copies recursively. I usually avoid both by creating new values and not mutating inputs.

## Links

- Comprehensions, Iterators and Generators
- Python Coding Questions
