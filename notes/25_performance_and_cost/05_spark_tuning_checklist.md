# Spark Tuning Checklist

## Summary

Tune Spark in order: **read less data**, **avoid or reduce shuffles**, **fix skew**, **size partitions** (about 100 to 200 MB each), **right-size executors**, and only then adjust memory settings. Keep **Adaptive Query Execution** on and use the Spark UI to confirm every change.

## Key Concepts

| Area | Check | Typical fix |
|---|---|---|
| Input | Columns and partitions read, file sizes | Select columns, filter on partitions, compact |
| Joins | Large shuffles for a small table | Broadcast the small side |
| Skew | One task much longer than others | AQE skew join, salting, separate handling of hot keys |
| Partitions | Tasks too small or too large | spark.sql.shuffle.partitions, AQE coalescing, repartition |
| UDFs | Python UDFs row by row | Built-in functions or pandas UDFs |
| Caching | Reused data recomputed | cache or persist, then unpersist |
| Executors | Idle cores or out-of-memory errors | About 4 to 5 cores per executor, enough memory per core |
| Memory | Spills and GC pauses | More memory per task, fewer cores per executor, less data per partition |
| Output | Many small files | Coalesce or repartition before writing, optimize write |

**Important settings**

- spark.sql.adaptive.enabled (on by default since Spark 3.2)
- spark.sql.autoBroadcastJoinThreshold (default 10 MB)
- spark.sql.shuffle.partitions (default 200)
- spark.executor.memory, spark.executor.cores, spark.dynamicAllocation.enabled

## Deep Dive

**Start from the Spark UI**

Every tuning session starts with the slowest stage, not a list of settings. The Jobs and Stages tabs show where time goes; the SQL tab shows the physical plan with exchanges (shuffles), join types and scan details; the Executors tab shows GC time, failures and memory. Look at shuffle read and write sizes, spill (memory and disk), and the task duration distribution.

**Input first**

Reading less is the biggest win. Select columns early so Parquet column pruning works, filter on partition columns, and check in the plan that PushedFilters and PartitionFilters appear in the scan. Many small files make many tiny tasks; compact them or let Spark combine them with spark.sql.files.maxPartitionBytes (default 128 MB).

**Shuffles and joins**

A shuffle writes data to disk and moves it over the network, so it is the most expensive operation. Broadcast the small side of a join when it fits comfortably in executor memory; Spark does this automatically under spark.sql.autoBroadcastJoinThreshold (10 MB by default) and AQE can switch to a broadcast at runtime when the real size is small. Pre-partition or bucket large tables that are joined repeatedly on the same key. Avoid unnecessary repartition calls and wide transformations.

**Skew**

AQE's skew join handling splits partitions that are much larger than the median (controlled by spark.sql.adaptive.skewJoin settings). For aggregations, use two-step aggregation with a salt; for joins, salt the hot keys and replicate the other side, or process the top keys separately with a broadcast join. NULL keys are a frequent hidden cause: filter them before the join if they cannot match.

**Partition sizing**

spark.sql.shuffle.partitions defaults to 200, which is too many for small data and far too few for terabytes. With AQE, set a generous initial number and let coalescing merge small partitions toward the advisory size (spark.sql.adaptive.advisoryPartitionSizeInBytes, 64 MB by default). Aim for partitions roughly 100 to 200 MB and a number of tasks that is a few times the core count.

**Executors and memory**

Executors with 4 to 5 cores balance parallelism and I/O throughput; very large executors suffer long GC pauses, very small ones waste memory on overhead. Executor memory is split into overhead (off-heap, Python workers) and the JVM heap, which is split again into unified execution and storage memory. PySpark jobs with pandas UDFs need more overhead memory. Dynamic allocation scales executors with the work and releases idle ones, which saves cost.

**Code-level wins**

Prefer built-in functions to Python UDFs, which serialize every row to a Python process; pandas UDFs with Arrow are much faster when a UDF is needed. Cache only data reused several times, and unpersist it. Avoid collect() and toPandas() on large data. Write output with a sensible number of files.

**Before and after shuffle size with broadcasting**

```python
big_gb, small_gb = 400, 0.03
shuffle_join = big_gb + small_gb
broadcast_join = small_gb * 200
print(shuffle_join, broadcast_join)
```

**Output:** 400.03 6.0. A sort-merge join shuffles both sides; broadcasting copies the 30 MB table to 200 executors (6 GB of network in total) and does not move the 400 GB side at all.

**Two-step aggregation with a salt**

```python
from collections import Counter

rows = ["hot"] * 10000 + ["cold"] * 50
step1 = Counter((k, i % 16) for i, k in enumerate(rows))
step2 = Counter()
for (k, _), n in step1.items():
    step2[k] += n
print(max(step1.values()), dict(step2))
```

**Output:** 625 {'hot': 10000, 'cold': 50}. The first step spreads the hot key over 16 groups of at most 625 rows; the second step combines the partial counts into the correct totals.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed Spark | EMR, EMR Serverless, Glue | Managed Spark clusters and Serverless for Apache Spark |
| Autoscaling | EMR managed scaling, Glue auto scaling | Autoscaling policies, serverless autoscaling |
| Cheaper capacity | Spot instances | Spot VMs |

## Examples

**Python: shuffle partitions from data size**

```python
import math

shuffle_gb = 300
target_mb = 150
cores = 400
parts = math.ceil(shuffle_gb * 1024 / target_mb)
print(parts, math.ceil(parts / cores))
```

**Output:** 2048 6. About 2,000 partitions of 150 MB, run in 6 waves on 400 cores. The default of 200 would make 1.5 GB partitions and spill.

**Python: executor sizing**

```python
node_cores, node_mem_gb, nodes = 16, 128, 10
cores_per_exec = 5
execs_per_node = (node_cores - 1) // cores_per_exec
mem_per_exec = (node_mem_gb - 8) / execs_per_node
heap = round(mem_per_exec / 1.1)
print(execs_per_node * nodes - 1, heap)
```

**Output:** 29 36. Leave a core and some memory for the operating system, subtract one executor for the driver, and keep about 10 percent for memory overhead. A classic rule of thumb for YARN; managed platforms often size this for you.

**Python: salting a hot key**

```python
import zlib

keys = ["a"] * 9000 + ["b"] * 500 + ["c"] * 500
buckets = 8
salted = {}
for i, k in enumerate(keys):
    sk = (k, i % buckets) if k == "a" else (k, 0)
    salted[sk] = salted.get(sk, 0) + 1
print(max(salted.values()), len(salted))
```

**Output:** 1125 10. The hot key is split across 8 salt values, so the largest group drops from 9,000 to 1,125 rows. The other side of the join must be repeated once per salt value.

## Common Pitfalls

- Adding executors before fixing skew or shuffles
- Leaving 200 shuffle partitions for terabytes of data
- collect() on large data to the driver
- Caching everything and running out of memory
- Python UDFs where built-in functions exist

## Interview Questions

**1. How do you tune a slow Spark job?**

Check the Spark UI for the slowest stage, then reduce input, avoid shuffles with broadcasts, fix skew, size partitions, and only then adjust executors and memory.

**2. What does AQE do?**

At runtime it coalesces small shuffle partitions, switches join strategies and splits skewed partitions using real statistics.

**3. How do you handle a skewed join key?**

AQE skew join, salting the hot key, broadcasting the other side, or processing the hot keys separately.

## Interview Answers in Depth

**Your Spark job fails with out-of-memory errors. What do you do?**

**Strong answer:** First find where: driver or executor. Driver OOM usually means collect(), toPandas(), a huge broadcast or very many tasks. Executor OOM usually means partitions too large or skewed, a large broadcast, or Python memory outside the heap. I would increase partition count or fix skew, lower the broadcast threshold, raise memory overhead for PySpark, and give each task more memory by using fewer cores per executor, before simply asking for larger machines.

**Follow-up: only one task fails, always on the same key.** That is skew; salt or handle that key separately.

**Trap:** raising executor memory again and again without looking at the partition sizes.

**How many shuffle partitions should a job use?**

**Strong answer:** Enough that each is roughly 100 to 200 MB: shuffle size divided by the target size, and at least a few times the number of cores. With AQE I set a high initial number and let it coalesce.

## Links

- Memory Management and Tuning
- Catalyst, Tungsten and Adaptive Query Execution
- Joins and Broadcast Joins
