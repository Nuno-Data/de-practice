# Pipeline Performance and Parallelism

## Summary

Pipelines get faster by **running independent work in parallel**, **processing only new data** (incremental loads), **batching** calls and writes, and removing waiting. Parallelism is limited by dependencies, by shared resources such as a source database or API, and by the slowest task.

## Key Concepts

| Technique | Example | Watch out for |
|---|---|---|
| Parallel tasks | Load 30 tables at once | Source database load, connection limits |
| Incremental processing | Only rows changed since the last watermark | Late data, deletes |
| Partitioned backfills | One task per day | Concurrency limits, cost spikes |
| Batching | 1,000 rows per insert, bulk COPY | Memory, retry size |
| Async and threads for I/O | Many API calls at once | Rate limits, back-off |
| Processes for CPU work | Parsing large files | Memory per process |
| Critical path | The longest chain of dependent tasks | Speed only matters there |

**Concurrency controls in orchestration**

- Pools or slots for a shared resource
- Maximum active runs and tasks per DAG
- Priority weights for critical tasks

**Threads or processes in Python**

- Threads help I/O-bound work: the GIL is released while waiting
- Processes help CPU-bound work in CPython

## Deep Dive

**Runtime is the critical path, not the sum**

A DAG with parallel branches finishes when its longest chain of dependent tasks finishes. Making a task off the critical path faster changes nothing; making the critical path shorter is the only way to finish earlier. Draw the DAG with durations, find that path, and work on it: split long tasks, remove unnecessary dependencies, or start some work earlier.

**Parallelism has limits**

The source database has a connection limit and must keep serving its users. APIs have rate limits. The warehouse has concurrency limits and queues extra queries. Orchestrators have worker slots. Increasing parallelism beyond the tightest limit only creates queueing, throttling and retries. Use pools or semaphores for each shared resource, and coordinate with source owners on safe limits and windows.

**Incremental processing is the biggest lever**

A full reload of a 2 TB table every night is slow and expensive; loading only changed rows using a watermark, CDC or partition overwrite reduces work by orders of magnitude. The cost is correctness work: late-arriving updates (use a lookback window), deletes (CDC or soft-delete flags), and idempotency so a rerun does not duplicate. In dbt, incremental models with a merge or insert-overwrite strategy do this for transformations.

**Batching**

Per-row work has a fixed cost per call: a network round trip, a transaction commit, a file open. Batching spreads that cost. Bulk loaders such as COPY or load jobs are much faster than INSERT statements row by row. For APIs, use bulk endpoints and pagination with large page sizes. Batch sizes are limited by memory and by how much work a retry must repeat.

**Concurrency models in Python**

For I/O-bound work such as API calls or object storage downloads, threads or asyncio give large speed-ups because waiting releases the GIL. For CPU-bound work such as parsing, use processes (multiprocessing, ProcessPoolExecutor) or push the work into a vectorized engine such as Polars, DuckDB or Arrow compute, which run in native code. Python 3.13 added an experimental free-threaded build, but most production deployments still have the GIL.

**Backfills without breaking things**

Backfills split naturally by partition (day or month). Run them with limited concurrency, at lower priority than daily jobs, and with cost limits. Make every task idempotent, overwriting its partition, so a failed day can simply be rerun.

**Reducing waiting**

Replace polling sensors with event triggers when possible, reuse warm clusters or serverless capacity for short tasks, and put independent tasks in parallel instead of in a single sequential script.

**Rate limit as the real ceiling**

```python
import math

calls, per_second_limit, threads, call_seconds = 36_000, 20, 50, 0.5
by_threads = calls * call_seconds / threads
by_limit = calls / per_second_limit
print(round(by_threads), round(by_limit), math.ceil(per_second_limit * call_seconds))
```

**Output:** 360 1800 10. Fifty threads could finish in 6 minutes, but the limit of 20 calls per second makes it 30 minutes; 10 threads already reach the limit.

**Processes for CPU-bound work**

```python
from concurrent.futures import ProcessPoolExecutor

def work(n):
    return sum(i * i for i in range(n))

if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=4) as ex:
        out = list(ex.map(work, [200_000] * 8))
    print(len(out), out[0])
```

**Output:** 8 2666646666700000. Each process has its own interpreter and GIL, so CPU work runs in parallel; the if __name__ guard is required on Windows and macOS.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Parallel orchestration | Step Functions Map state, MWAA pools | Workflows parallel steps, Managed Airflow pools |
| Bulk loading | Redshift COPY, S3 multipart upload | BigQuery load jobs, Storage Write API |
| Queues for fan-out | SQS | Pub/Sub, Cloud Tasks |

## Examples

**Python: critical path of a DAG**

```python
from functools import lru_cache

dur = {"extract_a": 10, "extract_b": 25, "clean_a": 5, "join": 15, "report": 3}
deps = {"clean_a": ["extract_a"], "join": ["clean_a", "extract_b"], "report": ["join"]}

@lru_cache(None)
def finish(t):
    return dur[t] + max((finish(d) for d in deps.get(t, [])), default=0)

print(sum(dur.values()), finish("report"))
```

**Output:** 58 43. Run serially the DAG takes 58 minutes; with parallelism it takes 43, the critical path extract_b, join, report. Speeding up extract_a would not help.

**Python: threads for I/O-bound calls**

```python
import time
from concurrent.futures import ThreadPoolExecutor

def call(i):
    time.sleep(0.2)
    return i

t = time.perf_counter()
with ThreadPoolExecutor(max_workers=10) as ex:
    out = list(ex.map(call, range(20)))
print(len(out), round(time.perf_counter() - t, 1))
```

**Output:** 20 0.4. Twenty calls of 0.2 seconds would take 4 seconds one by one; ten threads finish in about 0.4 seconds. Respect the API rate limit.

**Python: incremental load with a watermark**

```python
rows = [{"id": 1, "updated": "2026-12-01"}, {"id": 2, "updated": "2026-12-03"}, {"id": 3, "updated": "2026-12-04"}]
watermark = "2026-12-02"
new = [r for r in rows if r["updated"] > watermark]
print([r["id"] for r in new], max(r["updated"] for r in new))
```

**Output:** [2, 3] 2026-12-04. Only changed rows are loaded, and the new watermark is saved after a successful load.

## Common Pitfalls

- Parallelizing until the source database falls over
- Speeding up tasks that are not on the critical path
- Row-by-row inserts into a warehouse
- Incremental loads that miss late updates and deletes

## Interview Questions

**1. How do you make a pipeline with 200 tables faster?**

Run tables in parallel within source limits, load incrementally, use bulk loads and focus on the critical path.

**2. Threads or processes in Python?**

Threads for I/O-bound work, processes for CPU-bound work because of the GIL.

**3. What is the critical path?**

The longest chain of dependent tasks; it sets the minimum runtime.

## Interview Answers in Depth

**Your nightly pipeline must finish two hours earlier. How do you approach it?**

**Strong answer:** Draw the DAG with real durations and find the critical path. Then remove waiting (sensors, queues, cluster start), parallelize independent branches within source limits, make the biggest tasks incremental, and tune the slowest tasks. If an upstream source lands late, negotiate an earlier delivery or split the work so most of it runs before that input arrives.

**Follow-up: the biggest task is a full reload of a 2 TB table.** Switch to CDC or a watermark-based incremental load with a lookback window and periodic reconciliation.

**Trap:** doubling the cluster size without checking whether the critical path is compute at all.

**How do you load 500 tables from a database quickly without hurting it?**

**Strong answer:** Read from a replica or snapshot if possible, use incremental extraction, run a limited number of tables in parallel through a pool sized with the database team, split very large tables by key ranges, and schedule in a quiet window.

## Links

- Full vs Incremental Loads
- DAGs, Tasks and Dependencies
- Benchmarking and Load Testing
