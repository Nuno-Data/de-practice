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

## Deep Dive

**A function is a contract**

Its name says what it does, its parameters say what it needs, and its return value says what you get. Everything else it touches is hidden: globals it reads, files it writes, the clock, the network. Hidden inputs make a function hard to test, and hidden outputs make it dangerous to call twice. Much of good data engineering in Python is making the hidden explicit.

**Pure core, effects at the edge**

A pure function depends only on its arguments and returns a result without changing anything. It can be tested with one line, run twice, run in parallel and reasoned about. Pipelines cannot be completely pure, since they read and write, but the transformation can. Keep reading and writing in thin functions around a pure core.

**How arguments are passed**

Python passes references to objects. Reassigning a parameter inside the function does not affect the caller. Mutating the object does. So a function that appends to a list it received changes the caller's list. If that is intended, say so in the name. If not, build a new one.

**The default that remembers**

Default values are created once, when def runs. A list as default is shared by all calls. Use None and create the list inside. The same applies to datetime.now() as a default: it is the time when the module was imported, which in a long-running service can be weeks ago. That version of the bug is less known and more harmful.

**Keyword-only and positional-only**

load(rows, True, False, 100) tells the reader nothing. A star in the signature forces names for what follows. Use it for options and booleans. A slash makes the preceding parameters positional only, which lets you rename them later. Signatures are an interface, and changing the order of positional parameters breaks callers silently.

**Too many parameters**

If a function needs 12 parameters, some belong together. Group them in a configuration object with a name and validation. Or the function does too much.

**Scope: LEGB**

A name is looked up in the local function, then in enclosing functions, then in the module, then in built-ins. If a function assigns to a name anywhere, Python treats it as local in the whole function, which explains UnboundLocalError when you read it before assigning. global and nonlocal change this, and are rarely a good design.

**Closures capture variables, not values**

A function defined in a loop refers to the loop variable itself, which has its last value when the function runs later. Bind the value with a default argument or partial. This appears in real pipelines when tasks or callbacks are generated in a loop, and every task processes the last table.

**Generators and early return**

A function with yield does not run when it is called. It returns a generator, and its code begins when someone iterates. So validation at the top of a generator function runs late. If you need immediate validation, use a normal function that validates and then returns a generator.

**Errors are part of the contract**

Decide whether a missing value returns None or raises. Returning None for an error moves the failure to a distant place. Raise a specific exception with context when the caller cannot sensibly continue. Return None or an empty result only when absence is normal.

**Naming and size**

A function should do one thing at one level of detail. If its name needs and, split it. If a comment explains a block, the block wants to be a function with that comment as its name. Type hints document the contract and let tools check it.

**The default clock bug**

```python
import time

def stamp_bad(when=time.perf_counter()):
    return when

def stamp_good(when=None):
    return time.perf_counter() if when is None else when

first, time_bad = stamp_good(), stamp_bad()
time.sleep(0.01)
print(stamp_bad() == time_bad, stamp_good() > first)
```

**Output:** True True. The bad default never moves.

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

## Interview Answers in Depth

**What is wrong with def f(items=[])?**

**Strong answer:** The list is created once at definition and shared between calls, so state leaks. I use None and create a new list inside. The same issue exists with any mutable or computed default, such as the current time.

**Follow-up: is it ever useful?** As a deliberate cache, but functools.lru_cache is clearer.

**Is Python pass by value or pass by reference?**

**Strong answer:** Neither in the classical sense. It passes object references by assignment. Rebinding a parameter is local. Mutating a shared object is visible to the caller.

**Trap:** answering reference and not being able to explain why reassigning has no effect.

**How do you make a pipeline function testable?**

**Strong answer:** I separate pure transformation from I/O, pass dependencies such as the clock, clients and paths as arguments, avoid globals, and return results instead of only writing them. Then I test the logic with small data and the edges with integration tests.

## Links

- Decorators and Context Managers
- Testing with pytest
