# Performance and Memory Profiling

## Summary

Improve performance by **measuring first**. The biggest gains often come from better algorithms, less data and vectorized or native operations.

## Key Concepts

| Tool | Measures |
|---|---|
| perf_counter | Elapsed time |
| timeit | Small code timing |
| cProfile | Time by function |
| tracemalloc | Python memory allocations |
| py-spy | Running process samples |

- Big-O describes how work grows
- Use realistic data and several runs
- Total process memory can include native memory not fully visible to tracemalloc

## Deep Dive

**Measure, because intuition is bad**

Programmers are remarkably poor at guessing where time goes. A profiler often shows that 80 percent of it is in a date parser, a JSON conversion or waiting for a database. Ten minutes of measurement saves days of optimizing the wrong thing. The first question is even simpler: is it computing or waiting? Compare CPU time with elapsed time. If a job runs 10 minutes and uses 30 seconds of CPU, no faster Python will help.

**A method**

1. Define the goal: how fast is fast enough, at which data size?
1. Reproduce with realistic data
1. Find the dominant part
1. Form one hypothesis
1. Change one thing
1. Verify the same result and measure again
1. Stop when the goal is reached

Without step one you will either stop too early or never.

**Order of effect**

| Change | Typical gain |
|---|---|
| Do not do the work | Unlimited |
| Better algorithm | 10 to 10,000 times |
| Push work to the engine | 10 to 100 times |
| Vectorize | 10 to 100 times |
| Batch I/O | 10 to 100 times |
| Concurrency for waiting | 5 to 50 times |
| Micro-optimizing Python | Up to 2 times |

People start at the bottom. Start at the top: can you process only what changed, read fewer columns, or use a result that already exists?

**Algorithms: the interview core**

A nested loop over 100,000 and 100,000 items is 10 billion steps. With a dictionary it is 200,000. Sorting once and using two pointers is n log n. Recognizing accidental quadratic behavior is a key skill: searching a list within a loop, concatenating strings or DataFrames in a loop, removing from the front of a list, repeated slicing.

**DataFrame growth trap**

Concatenating a chunk to a DataFrame in each iteration copies everything again. After 1,000 iterations you have copied the data about 500 times. Collect chunks in a list and concatenate once.

**I/O dominates pipelines**

One million single-row inserts at 1 ms each take about 17 minutes of pure waiting. In batches of 1,000 they take seconds. The same with API calls and tiny files. Count round trips before anything else.

**Reading a profile**

Total time is inside the function itself. Cumulative includes the functions it calls. A high cumulative time at main is normal. Look for the point where time concentrates. Call counts reveal surprises: a function called 4 million times that you expected 4,000 times. Deterministic profilers add overhead that distorts small functions. Sampling profilers add little, and can attach to a running process, which is valuable in production.

**Memory**

Peak matters, not average. Typical causes: reading everything, keeping references in a list or cache, duplicate copies in a chain, objects instead of columnar types, and unbounded queues. Python may not return memory to the operating system after freeing it, so the process size stays high. That is not always a leak. A leak grows with each iteration: take snapshots and compare. Native memory, as used by NumPy or Arrow, may not appear in Python tools, so watch the process as well.

**Choosing types**

Int64 to Int32 halves a column. A category for a repeated string can save 95 percent. Arrow strings avoid an object per value. But check the range before narrowing: an overflow is worse than memory use.

**Caching results**

Saves time and costs memory and correctness risk. State what invalidates it.

**Benchmark honestly**

Repeat, use the median, warm up, isolate from other load, fix versions, use real data shapes including skew and nulls, and compare outputs. A speedup on sorted uniform data may vanish on real data.

**Cost is performance too**

A job that runs in half the time on four times the machine doubles the cost. Report both time and money.

**Accidental quadratic**

```python
def copies(chunks, rows):
    growing = sum(i * rows for i in range(1, chunks + 1))
    once = chunks * rows
    return growing // once

print(copies(1000, 100))
print(round(1_000_000 * 0.001 / 60, 1), 1_000_000 // 1000 * 0.005)
```

**Output:** 500 times more copying when growing in a loop, then 16.7 minutes of single inserts against 5.0 seconds in batches

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Service metrics | CloudWatch | Cloud Monitoring |
| Distributed traces | X-Ray | Cloud Trace |
| Application profiles | py-spy or another profiler in the workload | Cloud Profiler where supported |

## Examples

**Choose a better algorithm**

```python
orders = [{"customer_id": n} for n in [1, 2, 99]]
customers = [{"id": n} for n in range(50)]
customer_ids = {customer["id"] for customer in customers}
print(sum(order["customer_id"] in customer_ids for order in orders))
```

**Output:** 2. The set avoids scanning all customers for each order.

**Time code**

```python
from timeit import timeit

seconds = timeit("sum(range(100))", number=1000)
print(seconds > 0)
```

**Output:** True

**Profile functions**

```python
import cProfile, io, pstats

def work():
    return sum(n * n for n in range(1000))

profiler = cProfile.Profile()
profiler.enable()
work()
profiler.disable()
stream = io.StringIO()
pstats.Stats(profiler, stream=stream).sort_stats("cumulative").print_stats(10)
print("work" in stream.getvalue())
```

**Output:** True

**Compare peak memory**

```python
import tracemalloc

def peak(function):
    tracemalloc.start()
    function()
    result = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return result

list_peak = peak(lambda: sum([n for n in range(100_000)]))
generator_peak = peak(lambda: sum(n for n in range(100_000)))
print(generator_peak < list_peak)
```

**Output:** True

**Vectorize a pandas calculation**

```python
import pandas as pd

df = pd.DataFrame({"price": [10, 20], "quantity": [2, 3]})
df["total"] = df["price"] * df["quantity"]
print(df["total"].tolist())
```

**Output:** [20, 60]

**Reduce repeated text memory**

```python
import pandas as pd

text = pd.Series(["Porto", "Lisbon"] * 10_000, dtype="string")
category = text.astype("category")
print(category.memory_usage(deep=True) < text.memory_usage(deep=True))
```

**Output:** True

**Profile a running process**

```text
py-spy top --pid 1234
py-spy record --pid 1234 -o profile.svg
```

## Common Pitfalls

- Optimizing before finding the bottleneck
- Benchmarking with tiny data
- Ignoring network and database time
- Adding concurrency to an inefficient algorithm

## Interview Questions

**1. How do you improve a slow pipeline?**

Measure by stage, find the bottleneck, change one thing and verify results and cost.

**2. Why use a set for membership?**

Its average lookup is constant time.

**3. How do you reduce memory?**

Stream, select columns, choose types, use efficient formats and avoid extra copies.

## Interview Answers in Depth

**A Python job takes six hours. How do you make it faster?**

**Strong answer:** I define the target and check whether it is CPU or waiting. I profile by stage with realistic data. Then I try, in order: avoid unnecessary work with incremental processing, reduce data read, push work to SQL or a columnar engine, fix quadratic algorithms, batch I/O, vectorize, and add bounded concurrency. I change one thing at a time and confirm identical results. I stop at the target and report the cost.

**Trap:** rewriting in another language first.

**How do you find a memory leak?**

**Strong answer:** I confirm growth over iterations, not only high usage. I compare tracemalloc snapshots, look for growing caches, lists, closures and unclosed resources, and check native memory through the process. I reproduce it with a small loop and add a test for bounded memory.

**What is the complexity of this code, and can you improve it?**

**Strong answer:** I state what n is, count nested work, including hidden loops such as in on a list, and consider time and memory. I usually improve with a hash lookup, sorting with two pointers, a heap or a single pass, and I mention the trade-off.

## Links

- Performance Tuning Method
- Comprehensions, Iterators and Generators
