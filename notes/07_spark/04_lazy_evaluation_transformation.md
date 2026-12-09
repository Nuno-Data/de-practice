# Lazy Evaluation: Transformations and Actions

## Summary

Spark **transformations** describe work, while **actions** run it. Lazy evaluation lets Spark optimize the combined plan.

## Key Concepts

| Transformations | Actions |
|---|---|
| select, where, withColumn | count, collect, take |
| join, groupBy | write, foreach |
| repartition | show, reduce |

- Some apparent transformations can start work, such as schema inference while reading
- Calling two actions may recompute the same data unless it is reused or cached

## Deep Dive

**Planning a trip before driving**

If you drive as each instruction arrives, you may visit the same street three times. If you read the whole list first, you can choose a good route. Spark reads the whole list. Transformations only extend a plan. An action, such as count, write or collect, asks for a result, and then Spark optimizes everything at once.

**What laziness makes possible**

Suppose you read a 200-column table, join it, then select 3 columns and filter one day. Executed literally, Spark would read all columns and all days. Because it sees the whole plan, it reads 3 columns plus the join key, skips other days' partitions, and filters before joining. You wrote the query in a convenient order, and the engine ran it in an efficient one.

**What laziness costs you**

First, errors appear late. A bad cast in line 10 may surface at the write in line 200, with a stack trace that points to the action. Some errors, such as a missing column, are found immediately when the plan is analyzed. Data errors are found only when rows are processed. Second, work can be repeated. Each action runs the plan again from the beginning.

**The classic waste**

Reading a large table, transforming it, calling count to log the rows, calling show to look at it, and then writing it. That is three executions of the same plan. If it takes 20 minutes, you may have turned it into nearly an hour. Either cache when the reuse is worth it, or collect the count from the written output or from observed metrics.

**Not every action runs everything**

show and take need only some rows, so Spark may process few partitions. A job that works with show(5) can fail on write because the bad row is in another partition. Conversely, an ORDER BY with a limit must look at all data. first on an unsorted DataFrame returns any row.

**Hidden actions**

Some calls that look like transformations trigger work. Reading CSV or JSON with inferred schema reads data. pivot without explicit values runs a query to find the distinct values. Sorting by range samples the data. checkpoint with eager mode runs immediately. If notebooks feel slow before any visible action, look for these.

**Narrow and wide**

A narrow transformation needs a bounded number of parent partitions: select, filter, union. A wide one needs data from many: groupBy, join, distinct, repartition. Wide ones create shuffles and stage boundaries. coalesce is narrow when reducing the number of partitions, which is why it is cheap, and also why it can reduce the parallelism of the computation before it.

**Long plans**

In a loop that adds a column 500 times with withColumn, each call creates another projection. The plan becomes enormous, and the driver may spend minutes optimizing before any task starts. Build all columns in a single select or withColumns. For iterative algorithms, cut the plan with a checkpoint or by writing and reading an intermediate table.

**Functions with side effects**

Because transformations may be run zero times, once or several times, never put essential effects in them. A map that sends an email may send none if nobody calls an action, or several if a task is retried. Put effects in a controlled action, such as foreachPartition, and make them idempotent.

**Nondeterminism and recomputation**

If a plan contains rand or current_timestamp, or relies on an unspecified order, and is executed twice, the two executions may differ. A sample that you count and then write may not be the same sample. Use a seed and fixed values, or materialize the result.

**Deterministic does not mean stable**

Even without random functions, the assignment of row numbers on ties or monotonically increasing IDs can change between executions, because they depend on partitioning. IDs that must be stable need to come from the data itself.

**Repeated execution made visible**

```python
counter = spark.sparkContext.accumulator(0)
def tracked(value):
    counter.add(1)
    return value

data = spark.sparkContext.parallelize(range(10), 2).map(tracked)
data.count()
data.sum()
print(counter.value)
cached = spark.sparkContext.parallelize(range(10), 2).map(tracked).cache()
cached.count()
cached.sum()
print(counter.value - 20)
cached.unpersist()
```

**Output:** 20 calls without caching, for two actions. Then 10 with caching.

## Examples

**Build, then run**

```python
df = spark.range(10)
even = df.where(F.col("id") % 2 == 0).select((F.col("id") * 10).alias("value"))
print([row["value"] for row in even.collect()])
```

**Output:** [0, 20, 40, 60, 80]

**Prove that a transformation is delayed**

```python
calls = spark.sparkContext.accumulator(0)
def track(value):
    calls.add(1)
    return value

delayed = spark.sparkContext.parallelize([1, 2, 3]).map(track)
print(calls.value)
delayed.count()
print(calls.value)
```

**Output:** 0, then 3. Accumulators can be counted again when tasks are retried.

**Inspect the optimized filter**

```python
df = spark.range(100).where("id >= 20").where("id < 30")
print(df.count(), "Filter" in df._jdf.queryExecution().optimizedPlan().toString())
```

**Output:** 10 True. Use df.explain("formatted") in normal work.

**Limit what returns to the driver**

```python
print([row["id"] for row in spark.range(1_000_000).take(3)])
```

**Output:** [0, 1, 2]

## Common Pitfalls

- Calling count only to check that data exists
- Debugging with collect on large data
- Assuming a failed line is where a lazy problem began
- Performing important side effects inside transformations

## Interview Questions

**1. Transformation or action?**

A transformation describes a new dataset. An action requests a result or side effect.

**2. Why is Spark lazy?**

To combine and optimize work before running it.

**3. How do you test whether data exists?**

Use isEmpty or take(1), depending on the API and need.

## Interview Answers in Depth

**What is lazy evaluation and why does Spark use it?**

**Strong answer:** Transformations build a plan and actions execute it. Seeing the whole plan lets Spark prune columns, push down filters, combine narrow steps, choose join strategies and avoid work whose result is not needed. The downside is that errors appear late and repeated actions recompute, so I cache or materialize when it pays.

**Trap:** listing definitions without an example of what is optimized.

**Why did adding a count make my job twice as slow?**

**Strong answer:** count is an action and executes the plan. The later write executes it again. If I need the count, I can cache when the reuse justifies it, read the number from the write metrics, or count the output.

**Follow-up: is caching always better?** No. It uses memory or disk, and writing the cache has a cost. It helps only if recomputation costs more.

**The job fails at the write, but the error is about parsing. Why?**

**Strong answer:** The parse was only planned. It ran when the write triggered execution. I find the failing expression from the plan and the task log, isolate bad rows with a safe cast, and quarantine them.

## Links

- Catalyst, Tungsten and Adaptive Query Execution
- Caching and Persistence
