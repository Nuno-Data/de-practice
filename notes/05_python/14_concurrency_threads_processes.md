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

## Links

- Performance and Memory Profiling
- Pipeline Performance and Parallelism
