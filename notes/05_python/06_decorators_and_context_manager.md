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

## Deep Dive

**Two tools for the same wish**

Both separate a concern that appears everywhere, such as timing, retrying or closing, from the logic you want to read. A decorator wraps a function. A context manager wraps a block. If the concern belongs to every call of a function, decorate. If it belongs to a region of code, use with.

**A decorator is just a function call**

Writing @timed above def load is the same as load = timed(load). Nothing more. A decorator with arguments, such as @retry(3), first calls retry(3), which returns the real decorator. That is why there are three nested levels. Once you can rewrite the @ form as an assignment, decorators stop being mysterious.

**Why wraps matters**

Without functools.wraps, the decorated function has the wrapper's name and documentation. Logs show wrapper for every function, tools that inspect signatures break, and frameworks that register functions by name see duplicates. One line avoids this.

**When decoration happens**

The decorator body runs at import, not at call. So a decorator that connects to a database connects when the module is imported, including in tests and in the Airflow parser. Keep import cheap: do work in the wrapper.

**Stacking order**

Decorators apply from bottom to top and run from the outside in. @timed over @retry measures all attempts together. @retry over @timed measures each attempt. Both are useful, and the difference matters when you read metrics.

**A good retry decorator**

It retries only named exceptions, limits attempts and total time, waits with backoff and jitter, logs each attempt, re-raises the original error, and does not hide that the function must be idempotent. A bare retry on Exception also retries bugs, and in older code with except without a type, even KeyboardInterrupt.

**Caching with care**

lru_cache stores results by arguments. Arguments must be hashable, results are shared, so callers must not mutate them, and entries live as long as the process. Caching a method keeps the instance alive. Caching something that depends on changing data returns old answers for ever. Use it for pure, repeated, expensive calls, with a maximum size.

**Context managers guarantee the exit**

with ensures that __exit__ runs whether the block ends normally, returns early or raises. The exit receives the exception. Returning a true value suppresses it, which is almost always a mistake. Use it for files, locks, transactions, temporary directories, and temporary configuration.

**Transactions as a context**

Commit on success, roll back on exception, always release. Read what your library does: in sqlite3, with connection commits or rolls back but does not close. Assuming that it closes is a common leak.

**contextmanager: write it as one function**

Everything before yield is setup, everything after is cleanup. Put the yield in try and finally, or cleanup will be skipped on errors. Exactly one yield.

**Several resources**

with open(a) as source, open(b, "w") as target handles both, and exits in reverse order. For a number of resources known only at run time, contextlib.ExitStack collects cleanups.

**What finally cannot do**

If the process is killed or the machine loses power, no cleanup runs. So a lock file or temporary table can remain. Design for it: locks with expiry, temporary names with run IDs, and startup cleanup. This is the difference between correct code and a reliable system.

**Order of decorators**

```python
from functools import wraps

log = []
def tag(name):
    def decorate(f):
        @wraps(f)
        def wrapper(*a, **k):
            log.append(f"{name} start")
            try:
                return f(*a, **k)
            finally:
                log.append(f"{name} end")
        return wrapper
    return decorate

@tag("outer")
@tag("inner")
def work():
    log.append("work")

work()
print(log, work.__name__)
```

**Output:** outer start, inner start, work, inner end, outer end, and the name is still work.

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

## Interview Answers in Depth

**Explain decorators and write one.**

**Strong answer:** A decorator takes a function and returns a replacement, usually a wrapper that adds behavior. @d above f means f = d(f). I would write a timing one with wraps, args and kwargs, and try and finally so that time is recorded on errors as well. I mention that the decorator runs at import.

**Follow-up: with arguments?** A function that returns a decorator.

**Trap:** forgetting to return the result of the function.

**What is a context manager, and where have you used one?**

**Strong answer:** An object that sets up and reliably cleans up around a block, through __enter__ and __exit__. I use them for transactions, temporary directories, locks and timing of stages. I know its limit: a killed process skips cleanup, so I also use expiry and idempotency.

**What are the risks of lru_cache?**

**Strong answer:** Stale data, memory growth, shared mutable results, unhashable arguments, and keeping objects alive. I use it for pure functions with a bounded size, and I clear it in tests.

## Links

- Functions, Arguments and Scope
- Error Handling, Retries and Dead Letters
