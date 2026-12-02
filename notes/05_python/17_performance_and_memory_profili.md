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

## Links

- Performance Tuning Method
- Comprehensions, Iterators and Generators
