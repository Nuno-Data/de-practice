# Finding Bottlenecks

## Summary

A bottleneck is the **resource or step that limits** the whole job: CPU, memory, disk, network, a single slow task, an external system or waiting in a queue. Look at where time is spent and at **utilization**: a busy resource is a suspect, an idle cluster waiting on one task points to skew or a serial step.

## Key Concepts

| Symptom | Likely bottleneck | Where to look |
|---|---|---|
| CPU near 100 percent on all workers | Compute: parsing, UDFs, compression | Profiler, operator times |
| Low CPU, long runtime | Waiting: I/O, network, locks, an API, a queue | Wait events, task timelines |
| One task much slower than others | Data skew or a bad file | Task duration distribution |
| Disk spill, garbage collection pauses | Memory | Spark UI spill and GC metrics |
| Many tiny tasks, high scheduling overhead | Too many small files or partitions | File counts, task counts |
| Time spent before work starts | Queueing, cluster start, metadata listing | Queue time, start-up logs |

**Where time goes in a pipeline**

- Extract: source database speed, API rate limits, network
- Transform: shuffles, joins, sorting, UDFs
- Load: write amplification, small files, warehouse load slots
- Orchestration: waiting for sensors, pools and worker slots

**Tools**

- Query plans and profiles in the database or warehouse
- Spark UI: jobs, stages, tasks, SQL tab, executors
- Python: cProfile, py-spy, memory profilers
- System: top, iostat, vmstat, cloud monitoring metrics

## Deep Dive

**The bottleneck sets the speed**

A pipeline is like a road with one narrow bridge: widening the rest of the road does not help. Every job is limited by one thing at a time: CPU, memory, disk, network, a single long task, an external system, a lock, or time spent waiting in a queue. After you fix it, the bottleneck moves somewhere else, which is why tuning is a loop.

**Use utilization to narrow it down**

If all workers run at full CPU, the job is compute-bound: look at parsing, serialization, compression, regular expressions and Python UDFs. If CPU is low but the job is slow, it is waiting: on disk or object storage reads, on the network during shuffles, on a database or API, on locks, or on the scheduler. If a few machines are busy while the rest are idle, the work is not spread evenly: skew, a single unsplittable file, or a serial step such as a single-threaded write.

**The straggler pattern**

In distributed engines, a stage ends when its slowest task ends. The Spark UI's task summary shows min, median, 75th percentile and max task duration and input size. If max is ten times the median and input size is also ten times larger, it is data skew. If input size is similar but time is not, look at that executor: a bad node, garbage collection, or a slow disk. Adaptive Query Execution can split skewed shuffle partitions in joins, but it does not fix skew in aggregations or UDFs.

**Memory problems hide as slowness**

Spilling to disk, long garbage collection pauses and repeated task failures usually mean partitions are too large for the memory per task. The fix is smaller partitions or more memory per core, not more executors. Out-of-memory on the driver usually means collect(), large broadcasts or too many tasks.

**Waiting outside the engine**

Many slow pipelines are not slow in compute at all. Time goes to waiting: the warehouse queues queries because concurrency is maxed out, Airflow tasks wait for a pool slot, a sensor polls every 10 minutes, a cluster takes 8 minutes to start, or an API allows 10 requests per second. Measure queue time and start-up time separately from run time. Tracing tools and orchestration timelines show where the gaps are.

**Python-level profiling**

cProfile gives call counts and time per function with low setup effort; sort by tottime to find hot functions and by cumtime to see which high-level step is expensive. py-spy samples a running process without code changes, which is useful in production. Memory profilers such as tracemalloc show which lines allocate the most.

**Tell-tale signs in an interview story**

Describe the evidence, not the guess: "the task summary showed a max of 18 minutes against a median of 20 seconds, and the input for that task was 6 GB against 80 MB, all for customer_id null". That sentence alone shows you know how to find bottlenecks.

**Classify a symptom**

```python
def diagnose(cpu, max_over_median, spill_gb, queue_min):
    if queue_min > 5:
        return "waiting for capacity"
    if max_over_median > 5:
        return "skew or a huge file"
    if spill_gb > 0:
        return "memory per task too small"
    return "compute bound" if cpu > 0.8 else "waiting on I/O or an external system"

print([diagnose(0.9, 1.2, 0, 0), diagnose(0.3, 12, 0, 0), diagnose(0.6, 1.5, 40, 0), diagnose(0.2, 1.1, 0, 0)])
```

**Output:** ['compute bound', 'skew or a huge file', 'memory per task too small', 'waiting on I/O or an external system']

**Find the hot key behind a straggler**

```sql
CREATE TABLE ev AS SELECT CASE WHEN i % 10 < 6 THEN NULL ELSE i % 5000 END AS customer_id FROM range(100000) t(i);
SELECT customer_id, count(*) AS n FROM ev GROUP BY customer_id ORDER BY n DESC LIMIT 2;
```

**Result:** (None, 60000) first, then customers with only 20 rows each. Sixty percent of rows have a NULL key, so they all land in one task: filter them or handle them separately.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Infrastructure metrics | CloudWatch, Container Insights | Cloud Monitoring, GKE metrics |
| Code profiling | CodeGuru Profiler (check current availability) | Cloud Profiler |
| Distributed traces | X-Ray, OpenTelemetry | Cloud Trace, OpenTelemetry |

## Examples

**Python: find the step that dominates**

```python
steps = {"extract": 310, "parse": 95, "join": 1240, "aggregate": 180, "write": 420}
total = sum(steps.values())
top = max(steps, key=steps.get)
print(total, top, round(100 * steps[top] / total))
```

**Output:** 2245 join 55. The join takes 55 percent of the time, so it is the first target.

**Python: spot a straggler task**

```python
import statistics

tasks = [12, 11, 13, 12, 14, 11, 12, 190]
med = statistics.median(tasks)
print(med, [t for t in tasks if t > 3 * med])
```

**Output:** 12.0 [190]. One task takes 16 times the median: classic skew or one huge file.

**Python: cProfile finds the hot function**

```python
import cProfile, pstats, io

def parse(rows):
    return [r.split(",") for r in rows]

def slow_lookup(rows):
    keys = list(range(3000))
    found = 0
    for r in rows:
        if int(r[0]) in keys:
            found += 1
    return found

def job():
    rows = parse([f"{i},x" for i in range(3000)])
    return slow_lookup(rows)

pr = cProfile.Profile()
pr.enable()
job()
pr.disable()
s = io.StringIO()
stats = pstats.Stats(pr, stream=s)
top = max(stats.stats.items(), key=lambda kv: kv[1][2])
print(top[0][2])
```

**Output:** slow_lookup. Sorted by own time (tottime), the hot function is slow_lookup, because each membership test scans a list (O(n)). Making keys a set fixes it. Sorted by cumulative time, the whole job would come first.

## Common Pitfalls

- Looking at averages, which hide one slow task
- Adding workers when the bottleneck is an external API or a single task
- Blaming the engine before checking input size and data skew
- Profiling on a laptop sample that has no skew

## Interview Questions

**1. Most tasks finish in seconds and one takes 20 minutes. What is wrong?**

Usually data skew on a key or one very large unsplittable file; salt the key, split the file or use adaptive skew handling.

**2. CPU is low but the job is slow. Why?**

The job is waiting: on I/O, the network, a database, an API, locks or scheduling.

**3. How do you find a slow step in Python code?**

Profile it with cProfile or py-spy and look at cumulative time per function.

## Interview Answers in Depth

**How do you find the bottleneck in a slow Spark job?**

**Strong answer:** Open the Spark UI, find the stage that takes the most time, and check its task summary: skew if max time and input are far above the median, spills and GC time for memory, shuffle read and write sizes for shuffle cost. Then check the SQL tab for the physical plan: join strategies, scans without pruning, and exchanges. I fix the largest problem first and measure again.

**Follow-up: everything looks balanced but it is still slow.** Then it may be compute-bound (UDFs, parsing, compression) or simply too much input; read fewer columns and partitions or add parallelism.

**Trap:** increasing executors for a skewed job; the one large task still runs on one core.

**A pipeline spends most of its time waiting. How do you speed it up?**

**Strong answer:** Identify what it waits for: an API rate limit, a database, queue slots or a cluster start. Then use concurrency within limits, batch requests, pre-warm or reuse clusters, change sensors to event triggers, and separate workloads so critical jobs do not queue behind ad hoc queries.

## Links

- Spark Tuning Checklist
- Spark UI, Debugging and Testing
- Shuffles and Data Skew
