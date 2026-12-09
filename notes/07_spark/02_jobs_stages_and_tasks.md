# Jobs, Stages and Tasks

## Summary

An action starts one or more **jobs**. Spark divides jobs into **stages** at shuffle boundaries, and each stage into **tasks** that process partitions.

## Key Concepts

| Unit | Created by |
|---|---|
| Job | Work triggered by an action |
| Stage | Tasks that can run without a shuffle |
| Task | One stage attempt on one partition |
| Attempt | A try that may be repeated after failure |

- Narrow operations keep each output partition dependent on few input partitions
- Wide operations usually need data movement across the cluster
- Adaptive execution can change stages at runtime

## Deep Dive

**Three levels of one idea**

A job is something you asked for. A stage is as much work as can be done without moving data between machines. A task is that work for one partition. If you can look at a query and predict its stages, you can read the Spark UI like a map.

**Where stage boundaries come from**

Operations such as select, filter and withColumn need only the rows already present in a partition. They can be chained: the engine reads a row or batch and pushes it through all of them without writing anything in between. This is called pipelining, and it is why ten transformations do not mean ten passes over the data. Operations such as groupBy, join without broadcast, distinct, repartition and global sort need rows with the same key or range to meet. They require a shuffle, and a shuffle ends one stage and begins another.

**Trace a query**

Read orders, filter paid, join to a small broadcast table, group by city, sort by revenue, write. Stage 1 reads, filters, joins in place and computes partial totals per partition. Then a shuffle by city. Stage 2 finishes the totals. Then a range shuffle for the sort. Stage 3 sorts and writes. There may also be a separate job that computes the broadcast table, and another small one that samples data to choose ranges for the sort. This is why one action can show several jobs in the UI.

**How many tasks**

The first stage has about one task per input partition. For files, Spark packs data up to a target size, 128 MB by default, so a 10 GB set of splittable files gives roughly 80 tasks. A single 10 GB gzip file gives one, because it cannot be split. After a shuffle, the number is spark.sql.shuffle.partitions, 200 by default, which adaptive execution may reduce. If a stage has exactly 200 tiny tasks, you are looking at the default.

**Why a stage is as slow as its slowest task**

The next stage generally cannot begin before the previous one has finished its map output. 199 tasks of 10 seconds and one task of 10 minutes give a 10-minute stage. So the average is misleading. In the UI, compare the median with the maximum, and look at the input and shuffle read of the slow one. If it read much more data, it is skew. If it read the same amount but took longer, suspect the machine, garbage collection or an external system.

**Task overhead and the right size**

Starting a task costs some milliseconds for scheduling, deserialization and reporting. If tasks run 20 milliseconds, most time is overhead. If they run an hour, a failure is expensive and skew hurts. A task duration of tens of seconds to a few minutes is comfortable. This is a better guide than any fixed partition count.

**Skipped stages are good news**

If shuffle files from an earlier job still exist, Spark can reuse them and marks the stage as skipped. It did not ignore work, it avoided repeating it. But do not rely on this instead of caching, because files can be lost or cleaned.

**Locality**

Spark prefers to run a task where its data is: in the same process if cached, on the same node, or in the same rack. It waits a short time for a preferred place before accepting another. With object storage, there is usually no locality for input, so this matters mainly for cached and shuffle data.

**Retries and stage failure**

When a task fails it is retried on possibly another executor. If a fetch of shuffle data fails, because the executor that held it is gone, Spark may rerun tasks of the earlier stage to recreate it. In the UI you then see a stage attempt 2. Repeated attempts are a warning about memory or unstable nodes, not normal behavior.

**Accumulators and counters**

Because tasks may run several times, a counter updated inside a transformation can count twice. Only updates inside actions have stronger guarantees. Use DataFrame aggregations or observed metrics for numbers that matter.

**Predict the partitions of a file read**

```python
import math

def read_tasks(total_mb, files, splittable=True, target_mb=128):
    return files if not splittable else max(1, math.ceil(total_mb / target_mb))

print(read_tasks(10_240, 10), read_tasks(10_240, 1, splittable=False))
```

**Output:** 80 tasks for splittable data, but only 1 for a single gzip file. This simplified estimate ignores packing of small files.

## AWS and GCP

| Monitor | AWS | GCP |
|---|---|---|
| Spark UI or history | EMR and Glue Spark UI | Managed Service for Apache Spark history |
| Metrics and logs | CloudWatch | Cloud Monitoring and Cloud Logging |

## Examples

**Narrow work followed by a shuffle**

```python
df = spark.createDataFrame([("Porto", 50), ("Lisbon", 20), ("Porto", 30)], ["city", "total"])
filtered = df.where(F.col("total") >= 20)
result = filtered.groupBy("city").agg(F.sum("total").alias("revenue"))
print([tuple(row) for row in result.orderBy("city").collect()])
```

**Output:** [('Lisbon', 20), ('Porto', 80)]

**Inspect partitions**

```python
numbers = spark.range(0, 10, numPartitions=5)
print(numbers.rdd.getNumPartitions())
```

**Output:** 5. A simple scan stage for this data needs up to five tasks.

**Find an exchange in a plan**

```python
plan = result._jdf.queryExecution().executedPlan().toString()
print("Exchange" in plan)
```

**Output:** True. Use result.explain("formatted") for normal inspection.

## Common Pitfalls

- Assuming one action always creates one job
- Treating task failure as application failure immediately
- Ignoring skipped stages that reuse earlier output
- Increasing partitions without considering task overhead

## Interview Questions

**1. Job, stage and task?**

A job contains stages, and a stage contains tasks.

**2. What creates a stage boundary?**

Usually a shuffle exchange.

**3. How many tasks are in a stage?**

Generally one for each partition processed, plus retries if needed.

## Interview Answers in Depth

**Explain jobs, stages and tasks using a real query.**

**Strong answer:** An action such as a write triggers a job. Spark splits the plan at shuffles into stages. Filters and projections are pipelined in one stage, and a groupBy creates a new one after a shuffle. Each stage has one task per partition, executed by a core. For a filter and groupBy there is a map stage with one task per input partition, and a reduce stage with one per shuffle partition.

**Follow-up: can one action create several jobs?** Yes, for example for broadcasts, sampling for a sort, or adaptive execution.

**Trap:** saying each transformation is a stage.

**A stage has 200 tasks and 190 finish in under a second. What does it tell you?**

**Strong answer:** 200 is the default for shuffle partitions, so there are too many for the data, or the data is skewed into the other 10. I look at the size distribution. If all are tiny, I let adaptive execution combine them or lower the number. If 10 are huge, I handle skew.

**How do you read the Spark UI when a job is slow?**

**Strong answer:** I start with the SQL tab to see the plan and which node dominates. Then the slow stage: number of tasks, median against maximum duration, input, shuffle read and write, spill, garbage collection. I check executors for failures. Then I form one hypothesis, such as skew, spill, small files or too little parallelism, and test one change.

## Links

- Shuffles and Data Skew
- Spark UI, Debugging and Testing
