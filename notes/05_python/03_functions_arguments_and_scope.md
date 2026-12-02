# Functions, Arguments and Scope

## Summary

Functions package behavior behind a clear interface. Prefer **explicit inputs, predictable outputs and few side effects**.

## Key Concepts

| Feature | Meaning |
|---|---|
| Positional argument | Matched by position |
| Keyword argument | Matched by name |
| Default | Used when omitted |
| *args | Extra positional values |
| **kwargs | Extra keyword values |
| Closure | Function that remembers outer values |

- Name lookup follows **LEGB**: local, enclosing, global, built-in
- Defaults are evaluated once, when the function is defined

## Examples

**Make options keyword-only**

```python
def load(rows, *, dry_run=False, batch_size=100):
    return f"{len(rows)} rows, dry_run={dry_run}, batch={batch_size}"

print(load([1, 2], dry_run=True))
```

**Output:** 2 rows, dry_run=True, batch=100

**Avoid a mutable default**

```python
def add_bad(value, items=[]):
    items.append(value)
    return items

def add_good(value, items=None):
    items = [] if items is None else items
    items.append(value)
    return items

print(add_bad(1), add_bad(2))
print(add_good(1), add_good(2))
```

**Output:** [1, 2] [1, 2], then [1] [2]

**Compose small functions**

```python
from functools import reduce

def strip(value):
    return value.strip()

def lower(value):
    return value.lower()

steps = [strip, lower]
print(reduce(lambda value, step: step(value), steps, "  PORTO "))
```

**Output:** porto

**Create a configured function**

```python
from functools import partial

def convert(amount, rate):
    return round(amount * rate, 2)

to_dollars = partial(convert, rate=1.1)
print(to_dollars(20))
```

**Output:** 22.0. The rate is illustrative.

**Avoid late binding in a loop**

```python
late = [lambda: i for i in range(3)]
bound = [lambda i=i: i for i in range(3)]
print([f() for f in late], [f() for f in bound])
```

**Output:** [2, 2, 2] [0, 1, 2]

## Common Pitfalls

- Using mutable defaults
- Modifying global state
- Passing many unnamed boolean arguments
- Returning unrelated types from one function

## Interview Questions

**1. Explain LEGB.**

Python searches local, enclosing, global and built-in scopes.

**2. What are *args and **kwargs?**

Collections of extra positional and keyword arguments.

**3. Why avoid mutable defaults?**

The same object is reused across calls.

## Links

- Decorators and Context Managers
- Testing with pytest
