# Decorators and Context Managers

## Summary

A **decorator** adds behavior around a function or class. A **context manager** guarantees setup and cleanup around a block.

## Key Concepts

| Feature | Common use |
|---|---|
| Decorator | Timing, retry, caching, registration |
| Context manager | Files, transactions, locks |
| functools.wraps | Preserves function details |
| contextmanager | Builds a manager from a generator |

- Cleanup runs even when an exception occurs
- A retry should target safe, temporary failures

## Examples

**Timing decorator**

```python
from functools import wraps
from time import perf_counter

def timed(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        start = perf_counter()
        try:
            return function(*args, **kwargs)
        finally:
            print(function.__name__, perf_counter() - start >= 0)
    return wrapper

@timed
def total(values):
    return sum(values)

print(total([1, 2, 3]))
```

**Output:** total True, then 6

**Decorator with arguments**

```python
from functools import wraps

def retry(attempts, errors):
    def decorate(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            for attempt in range(attempts):
                try:
                    return function(*args, **kwargs)
                except errors:
                    if attempt == attempts - 1:
                        raise
        return wrapper
    return decorate

calls = 0
@retry(3, (TimeoutError,))
def fetch():
    global calls
    calls += 1
    if calls < 3:
        raise TimeoutError
    return "ok"

print(fetch(), calls)
```

**Output:** ok 3. Add backoff and jitter for real services.

**Context manager with cleanup**

```python
from contextlib import contextmanager

@contextmanager
def stage(name):
    print("start", name)
    try:
        yield
    finally:
        print("end", name)

try:
    with stage("load"):
        raise ValueError("bad row")
except ValueError as error:
    print(error)
```

**Output:** start load, end load, bad row

**Cache a pure lookup**

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def normalize(value):
    return value.strip().lower()

normalize(" Porto ")
normalize(" Porto ")
print(normalize.cache_info().hits)
```

**Output:** 1

## Common Pitfalls

- Forgetting functools.wraps
- Retrying every exception
- Caching functions that depend on changing external data
- Suppressing exceptions by accident

## Interview Questions

**1. What is a decorator?**

A callable that returns a modified or wrapped callable or class.

**2. Why use a context manager?**

To guarantee cleanup.

**3. What does wraps preserve?**

Useful metadata such as the name and documentation.

## Links

- Functions, Arguments and Scope
- Error Handling, Retries and Dead Letters
