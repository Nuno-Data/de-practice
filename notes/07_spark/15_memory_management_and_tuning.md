# Memory Management and Tuning

## Summary

Spark memory supports execution, cached storage and application objects. Tune after identifying **where memory is used**, because adding executor memory is not always the right fix.

## Key Concepts

| Area | Used for |
|---|---|
| Execution | Joins, sorts, aggregations and shuffles |
| Storage | Cached blocks and broadcasts |
| User memory | Application objects |
| Reserved memory | Spark internals |
| Memory overhead | Native, off-heap and container needs |

- Execution and storage share unified memory
- PySpark worker memory can be outside the JVM heap
- Spill can prevent some failures but adds disk and serialization work

## Deep Dive

**Where memory goes in one executor**

A container has a total limit. Inside is the JVM heap. Outside the heap are overhead such as thread stacks, network buffers and native libraries, optional off-heap memory, and Python workers for PySpark. Inside the heap, Spark reserves about 300 MB, then divides the rest: by default 60 percent is unified memory for execution and storage, and 40 percent is user memory for your own objects and metadata. If the total process memory exceeds the container's limit, the operating system or cluster manager kills it, even when the heap has room.

**Execution and storage share**

Execution memory holds hash tables, sort buffers and shuffle data. Storage memory holds cached blocks and broadcasts. They borrow from each other. Execution may evict cached data beyond a protected part, but storage cannot evict execution, because running tasks need their memory. This is why a cache shrinks under pressure while a join continues.

**Memory per task is what matters**

An executor with 16 GB of heap has about 9.4 GB of unified memory. With 4 tasks running, each gets roughly 2.4 GB. With 8, about 1.2 GB. So reducing cores per executor gives each task more memory without buying anything. Equally, more partitions make each task need less. These two levers come before adding memory.

**Four kinds of out-of-memory, four different fixes**

| Symptom | Likely cause | First action |
|---|---|---|
| Driver: Java heap space | collect, broadcast, huge plan or file listing | Return less, broadcast less |
| Executor: Java heap space | Large partition, skew, big records, user objects | More partitions, fix skew |
| Container killed for exceeding memory | Off-heap, Python, overhead | Raise overhead, reduce Python memory |
| GC overhead limit exceeded | Too many objects, large cache | Fewer objects, smaller cache |

Saying we increased memory until it worked is the answer interviewers hope not to hear.

**Diagnose before tuning**

Who died: driver or executor? Which stage? One task or many? How large was its input and shuffle read against the median? Was it a Python process? The log usually says. One task with 50 times the data means skew. All tasks failing means partitions that are generally too big, or records that explode, such as a cross join or a large explode.

**Records that explode**

A row with an array of 5 million elements, or a 300 MB JSON value, breaks everything. It cannot be split across partitions, because a row is indivisible. Find the maximum record size, and filter, truncate or split such records upstream.

**Garbage collection**

High GC time, visible in the UI, means many short-lived objects or a heap that is nearly full. Use DataFrame expressions instead of RDD objects and UDFs, reduce caching, use serialized storage, and avoid very large heaps unless the collector suits them. Two executors of 20 GB often behave better than one of 40.

**PySpark specifics**

Each concurrent Python task may have its own worker process with its own libraries and data. Eight tasks with pandas groups of 1 GB need more than 8 GB outside the heap. toPandas brings everything to the driver. applyInPandas holds an entire group in memory. Set an explicit Python memory limit where supported, and lower concurrency.

**Broadcast memory**

A broadcast table lives in the driver while being built, and on each executor. It is shared by tasks of the same executor. A table that is 500 MB as compressed Parquet can become several gigabytes as a hash relation. Check the size in memory, not on disk.

**A tuning order that works**

1. Read less: columns, filters, partitions
1. Fix row multiplication and skew
1. Choose better joins and earlier aggregation
1. Set partition size
1. Remove useless caches and UDFs
1. Adjust cores and memory per executor
1. Add machines

The first four change the amount of work. The last two only change how fast you do unnecessary work.

**Dynamic allocation**

Spark can request and release executors as stages need them. It saves money in jobs with uneven stages. It requires a way to keep shuffle data when executors leave. In streaming or latency-sensitive work, the start-up time of new executors may be unacceptable.

**Memory per task**

```python
def memory_per_task(heap_gb, cores, reserved_gb=0.3, fraction=0.6):
    return round((heap_gb - reserved_gb) * fraction / cores, 2)

print(memory_per_task(16, 8), memory_per_task(16, 4))
```

**Output:** about 1.18 GB with 8 cores, and 2.35 GB with 4. This is a rough share, not a hard limit.

## AWS and GCP

| Service | Resource controls |
|---|---|
| AWS EMR | Executor, container and instance settings |
| AWS Glue | Worker type and worker count |
| GCP Managed Service for Apache Spark | Cluster workers or serverless resource settings |

## Examples

**Estimate unified memory**

```python
heap_mb, reserved_mb, fraction = 8192, 300, 0.6
print(round((heap_mb - reserved_mb) * fraction))
```

**Output:** 4735 MB with these example settings. Execution and storage share it.

**Estimate container memory**

```python
heap_mb = 8192
overhead_mb = max(384, int(heap_mb * 0.10))
print(heap_mb + overhead_mb)
```

**Output:** 9011 MB. Defaults vary by workload and Spark version, and Python may need more.

**Check active settings**

```python
for key in ["spark.memory.fraction", "spark.memory.storageFraction"]:
    print(key, spark.sparkContext.getConf().get(key, "default"))
```

**Output:** both use their defaults in the tested setup.

**Avoid large driver results**

```python
rows = spark.range(1_000_000).orderBy(F.desc("id")).limit(3).collect()
print([row["id"] for row in rows])
```

**Output:** [999999, 999998, 999997]

**Stream through rows with bounded driver batches**

```python
print(sum(row["id"] for row in spark.range(1000).toLocalIterator()))
```

**Output:** 499500. Large exports should normally be written by executors.

**Example submission**

```text
spark-submit --executor-cores 4 --executor-memory 8g --conf spark.executor.memoryOverhead=1g job.py
```

**Out-of-memory checklist**

1. Identify driver, executor, Python or container memory
1. Check recent collects, broadcasts, caches and large groups
1. Inspect task size, skew and spill
1. Reduce data or change partitioning
1. Adjust memory and measure again

## Common Pitfalls

- Increasing memory before checking skew
- Using very large executors by default
- Collecting or converting large data to pandas
- Forgetting Python and container overhead

## Interview Questions

**1. Driver or executor OOM?**

Driver issues often involve results or plans. Executor issues often involve partitions, joins, aggregation or cache.

**2. What is spill?**

Moving data from memory to disk during execution.

**3. Why can a container fail when heap has space?**

Native, off-heap, Python or other memory may exceed the container limit.

## Interview Answers in Depth

**Your Spark job fails with OutOfMemory. Walk me through it.**

**Strong answer:** I find out whether it is the driver or an executor, and the exact message. For the driver I look for collect, toPandas, large broadcasts or too many files. For an executor I look at the failed task: if it has far more data than the median, it is skew. If all are large, I need more partitions or fewer columns. If the container was killed, it is memory outside the heap, often Python, so overhead or concurrency. I fix the cause, then adjust memory if still needed.

**Trap:** increasing executor memory as the first step.

**Explain Spark's unified memory model.**

**Strong answer:** After reserved memory, a fraction, 60 percent by default, is shared by execution and storage. They can borrow from each other, and execution can evict cached blocks down to a protected threshold. The remaining heap is for user objects. Off-heap and overhead are separate.

**Would you use one big executor per node or several small ones?**

**Strong answer:** Usually several medium ones, about 4 to 5 cores. Very big executors suffer from garbage collection and contention. Very small ones waste overhead and duplicate broadcasts. I validate with the actual workload.

## Links

- Shuffles and Data Skew
- Spark Tuning Checklist
