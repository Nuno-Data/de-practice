# Concurrency: Threads, Processes, Async

## Summary

Choose concurrency from the **bottleneck**. Threads and async suit waiting, while processes usually suit CPU-heavy Python work.

## Key Concepts

| Method | Good for | Cost |
|---|---|---|
| Threads | Blocking network or file work | Shared-state risks |
| Async | Many async network operations | Needs async-compatible code |
| Processes | CPU-heavy Python | Startup and serialization |
| Distributed workers | Work beyond one machine | Operations and network |

- The **GIL** limits simultaneous Python bytecode in standard CPython threads
- Free-threaded CPython builds are different, so check the runtime and libraries
- Bound concurrency to protect memory and external services

## Deep Dive

**First ask: what are you waiting for?**

If the program waits for the network, disk or a database, doing other work during the wait helps: that is concurrency. If the program is busy calculating, you need more cores working: that is parallelism. Choosing the tool before answering this question is the usual mistake.

**The GIL, accurately**

In standard CPython, one thread at a time executes Python bytecode. It is released while waiting for I/O, and by many native libraries such as NumPy, compression and database drivers during their work. So threads are excellent for I/O, and useful for native code. They do not speed up pure Python loops. Free-threaded builds of Python remove the GIL, with other costs and requirements for libraries. Know that they exist, and check your runtime.

**Threads**

Simple, share memory, work with blocking libraries. Costs: race conditions, and memory and scheduling per thread. A few dozen to a few hundred is reasonable. counter += 1 is not atomic, since it reads, adds and writes. Protect shared state with a lock, or better, avoid sharing: give each worker its own data and combine results.

**Processes**

Each has its own interpreter and memory, so they use several cores for Python code. Costs: start-up time, and arguments and results must be pickled and copied. Sending a 2 GB DataFrame to eight processes copies 16 GB. Send a file path or partition number instead. On Windows and macOS new processes import your module, so protect the entry point with if __name__ == "__main__".

**Async**

One thread runs an event loop. A coroutine gives up control at await, when it waits. Thousands of simultaneous connections are cheap. But everything must cooperate: one blocking call, such as requests.get or time.sleep, or a long calculation, stops everything. Use async libraries, and move blocking work to a thread.

| Work | Tool |
|---|---|
| Tens of blocking calls | Threads |
| Thousands of network calls | Async |
| Heavy Python calculation | Processes |
| Heavy array calculation | NumPy, Polars, native |
| More than one machine | Spark, queue workers |

**Limit everything**

Unlimited concurrency moves the bottleneck to something that breaks: file handles, database connections, API quotas, memory. Use a pool size, semaphore or bounded queue. A bounded queue also creates backpressure: a fast producer waits for a slow consumer instead of filling memory.

**Amdahl's law in one line**

If 20 percent of the work cannot be parallelized, the maximum speedup is 5, whatever you spend. Measure the serial part first: reading one file, writing one output, one final sort.

**Deadlocks**

Two workers each hold one lock and wait for the other's. Acquire locks in a fixed order, hold them briefly, use timeouts. A subtle version: a task in a pool submits another task to the same full pool and waits for it.

**Errors and cancellation**

Exceptions in threads and futures are invisible until you ask for the result. A pool that swallows errors produces partial output with a green status. Always collect results. TaskGroup in modern asyncio cancels siblings when one fails. Decide whether partial success is acceptable.

**Order and determinism**

Results arrive in any order. map preserves input order, as_completed does not. Output that depends on arrival order is not reproducible.

**Where concurrency belongs**

Often not in your Python. One good SQL statement in the warehouse, or one bulk load, beats a hundred Python workers. Consider whether the orchestrator should run independent tasks instead, which gives you retries and visibility for each.

**Amdahl**

```python
def speedup(parallel_fraction, workers):
    return round(1 / ((1 - parallel_fraction) + parallel_fraction / workers), 2)

print([speedup(0.8, n) for n in (1, 4, 16, 1000)])
```

**Output:** [1.0, 2.5, 4.0, 4.98]. With 20 percent serial work, the limit is 5.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Parallel functions | Lambda, Step Functions Map | Cloud Run jobs, Workflows |
| Container batch | AWS Batch, ECS | Cloud Batch, Cloud Run jobs |
| Queue workers | SQS with Lambda or ECS | Pub/Sub or Cloud Tasks with Cloud Run |

## Examples

**Threads for waiting**

```python
from concurrent.futures import ThreadPoolExecutor
from time import sleep

def fetch(number):
    sleep(0.01)
    return number * 10

with ThreadPoolExecutor(max_workers=3) as pool:
    print(list(pool.map(fetch, [1, 2, 3])))
```

**Output:** [10, 20, 30]

**Processes for CPU work**

```python
from concurrent.futures import ProcessPoolExecutor

def square(number):
    return number * number

if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=2) as pool:
        print(list(pool.map(square, [2, 3, 4])))
```

**Output:** [4, 9, 16]

**Bounded async work**

```python
import asyncio

async def fetch(number, limit):
    async with limit:
        await asyncio.sleep(0.01)
        return number * 10

async def main():
    limit = asyncio.Semaphore(2)
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(fetch(n, limit)) for n in range(4)]
    print([task.result() for task in tasks])

asyncio.run(main())
```

**Output:** [0, 10, 20, 30]

**Protect shared state**

```python
from concurrent.futures import ThreadPoolExecutor
from threading import Lock

total, lock = 0, Lock()
def add(value):
    global total
    with lock:
        total += value

with ThreadPoolExecutor() as pool:
    list(pool.map(add, range(101)))
print(total)
```

**Output:** 5050

**Use a bounded queue for backpressure**

```python
from queue import Queue
from threading import Thread

queue, results = Queue(maxsize=2), []
def worker():
    while (item := queue.get()) is not None:
        results.append(item * 2)

thread = Thread(target=worker)
thread.start()
for item in [1, 2, 3, None]:
    queue.put(item)
thread.join()
print(results)
```

**Output:** [2, 4, 6]

## Common Pitfalls

- Using threads for CPU-heavy Python without measuring
- Blocking the async event loop
- Starting unlimited tasks
- Omitting the main guard when using processes on Windows

## Interview Questions

**1. Threads, processes or async?**

Match the choice to waiting, CPU work and library support.

**2. What is the GIL?**

A lock in standard CPython that limits simultaneous Python bytecode execution.

**3. What is backpressure?**

A way to slow producers when consumers cannot keep up.

## Interview Answers in Depth

**Threads, processes or async: how do you choose?**

**Strong answer:** By the bottleneck. I/O with blocking libraries: threads. Very many network operations with async libraries: asyncio. CPU-bound Python: processes, or better, vectorized or native code. I limit concurrency and check that the downstream system can accept it.

**Follow-up: explain the GIL.** One thread executes Python bytecode at a time in standard CPython, released during I/O and by many native extensions. So threads help I/O, not pure Python computation.

**Trap:** saying Python cannot use multiple cores.

**Your async program is as slow as the sequential one. Why?**

**Strong answer:** It may await each call in sequence instead of gathering them, use blocking libraries, or have a limit of one. I check that tasks are started together, that the library is async, and look for long calculations in the loop.

**How do you process 10,000 files in parallel safely?**

**Strong answer:** A bounded pool, one file per task, paths passed instead of data, output to a temporary name then rename, results and errors collected, a ledger for restart, and no shared mutable state. I choose processes or threads by whether parsing is CPU-bound.

## Links

- Performance and Memory Profiling
- Pipeline Performance and Parallelism
