# Window Functions in Spark

## Summary

Spark windows calculate across related rows without reducing detail. They often require **partitioning and sorting**, so key choice matters.

## Key Concepts

| Function | Use |
|---|---|
| row_number | Choose one row |
| rank and dense_rank | Rank ties |
| lag and lead | Compare rows |
| sum over | Running totals |
| first and last | Boundary values |

- rowsBetween counts rows
- rangeBetween uses ordering values
- A missing partitionBy can move all data to one partition

## Deep Dive

**Same meaning as SQL, different consequences**

The logic of windows is identical to SQL. What changes is where the rows must be. To compute a window for customer 7, all of customer 7's rows must be in one partition, sorted. So a window means a shuffle by the PARTITION BY columns and a sort inside each partition. Once you see that, all performance advice follows.

**The most dangerous window has no PARTITION BY**

Window.orderBy("date") without partitionBy moves the entire dataset to a single partition, because there is one group. Spark prints a warning. With a million rows it works. With a billion it fails or takes hours. If you need a global row number, ask why. Often a unique ID, a hash, or a range-partitioned calculation is enough. For a global running total, you can compute totals per partition range first, then add the offset of earlier ranges.

**Memory and buffering**

For functions such as row_number and lag, Spark can stream through the sorted rows. For frames that look ahead, such as unboundedFollowing, or for aggregates over the whole partition, it must buffer rows. A single key with 50 million rows then becomes a memory or spill problem. The issue is not the number of rows in total, but the largest group.

**Skew in windows**

Adaptive execution can split skewed partitions for many joins, but it cannot split a window group, because the result depends on seeing the entire group in order. So skewed windows need your help: remove the meaningless key, such as null or a test account, treat the giant key separately with another method, or reduce rows before the window by a filter or aggregation.

**Reuse the same specification**

Several functions over the same partition and order share one shuffle and one sort. Functions with different specifications need more. Reordering your code to group identical windows, or choosing a common ordering, can remove a whole stage.

**Replace windows when you only need one row**

For the latest row per key, a window sorts every group fully, although you need just the maximum. max of a struct, or max_by, is a plain aggregation: it combines partial results before the shuffle, so much less data moves. On large data this can be dramatically cheaper. Keep the window when you need top N or several related columns from different positions.

Recent Spark versions also recognize a filter such as row_number <= N and can limit the rows per group before the shuffle. Do not count on it. Check the plan.

**Frames, precisely**

rowsBetween counts rows relative to the current one. rangeBetween uses the values of the ordering column, so it can express seven days if you order by a number of seconds or days. With an ORDER BY and no frame, the default is a range up to the current row including ties, which makes running totals jump on equal values. Without ORDER BY, the frame is the entire partition. State the frame explicitly.

**Sessionization at scale**

Use lag to find the previous event per user, flag a new session when the gap exceeds the limit, and cumulative sum the flags. Both windows use the same specification, so there is one shuffle. For a daily batch, read some hours before the day, so that sessions crossing midnight are correct, and recompute affected users when late events arrive. Structured Streaming has session windows for the streaming version.

**Batch and streaming differ**

In Structured Streaming, general analytic windows such as row_number over an unbounded stream are not supported, because the result would never be final. You work with time windows, stateful operators, or foreachBatch, where each micro-batch is a normal DataFrame.

**Determinism**

If the ordering has ties, row_number may differ between runs, and a retry of a task can even produce a different choice from the first attempt. If you write partial results and something is recomputed, you may get inconsistent output. Always add a unique tie-breaker.

**A checklist**

1. Is there a PARTITION BY?
1. How large is the largest group?
1. Is the ordering unique?
1. Is the frame stated?
1. Would an aggregation be enough?

**Compare two ways to get the latest row**

```python
df = spark.createDataFrame([(k, v, f"c{v}") for k in range(5) for v in range(4)], ["id", "version", "city"])
w = Window.partitionBy("id").orderBy(F.desc("version"))
by_window = df.withColumn("rn", F.row_number().over(w)).where("rn = 1").select("id", "city")
by_agg = df.groupBy("id").agg(F.max_by("city", "version").alias("city"))
print(by_window.exceptAll(by_agg).isEmpty() and by_agg.exceptAll(by_window).isEmpty())
print("Window" in by_window._jdf.queryExecution().executedPlan().toString(), "Window" in by_agg._jdf.queryExecution().executedPlan().toString())
```

**Output:** True, then True False. The second gets the same answer without a window.

## Examples

**Rank rows**

```python
scores = spark.createDataFrame([("Ana", 100), ("Rui", 100), ("Eva", 90)], ["name", "score"])
ordered = Window.orderBy(F.desc("score"))
result = scores.select("name", F.rank().over(ordered).alias("rank"), F.dense_rank().over(ordered).alias("dense"))
print([tuple(row) for row in result.orderBy("name").collect()])
```

**Output:** [('Ana', 1, 1), ('Eva', 3, 2), ('Rui', 1, 1)]

**Running total and previous value**

```python
sales = spark.createDataFrame([("Porto", 1, 10), ("Porto", 2, 20), ("Lisbon", 1, 5)], ["city", "day", "amount"])
window = Window.partitionBy("city").orderBy("day")
result = sales.select(
    "city", "day",
    F.sum("amount").over(window.rowsBetween(Window.unboundedPreceding, Window.currentRow)).alias("running"),
    F.lag("amount").over(window).alias("previous"),
)
print([tuple(row) for row in result.orderBy("city", "day").collect()])
```

**Output:** [('Lisbon', 1, 5, None), ('Porto', 1, 10, None), ('Porto', 2, 30, 10)]

**Moving average**

```python
data = spark.createDataFrame([(1, 10), (2, 20), (3, 60)], ["day", "amount"])
window = Window.orderBy("day").rowsBetween(-2, 0)
print([row["avg"] for row in data.select("day", F.avg("amount").over(window).alias("avg")).orderBy("day").collect()])
```

**Output:** [10.0, 15.0, 30.0]

**Build sessions**

```python
clicks = spark.createDataFrame([(1, 0), (1, 10), (1, 60)], ["user", "minute"])
window = Window.partitionBy("user").orderBy("minute")
marked = clicks.withColumn("new", F.when(F.col("minute") - F.lag("minute").over(window) <= 30, 0).otherwise(1))
sessions = marked.withColumn("session", F.sum("new").over(window.rowsBetween(Window.unboundedPreceding, 0)))
print([row["session"] for row in sessions.orderBy("minute").collect()])
```

**Output:** [1, 1, 2]

## Common Pitfalls

- Forgetting a deterministic tie-breaker
- Creating one huge window partition
- Confusing ROWS with time intervals
- Using the default frame without checking it

## Interview Questions

**1. Window or groupBy?**

A window keeps rows. groupBy reduces them.

**2. Why can windows be expensive?**

They often shuffle, sort and keep a large group together.

**3. How do you get the top N per group?**

Partition, order, number rows and filter.

## Interview Answers in Depth

**Why can window functions be slow in Spark?**

**Strong answer:** They shuffle by the partition keys and sort each group, and all rows of a group must be on one task. Large groups cause spill or memory problems, and AQE cannot split them. I partition properly, filter and select first, reuse specifications, and replace them by aggregations when I need one row.

**Trap:** using orderBy without partitionBy on large data.

**How do you assign a unique sequential ID to a billion rows?**

**Strong answer:** I question the need for sequential. If unique is enough, I use a hash of the business key or a UUID. monotonically_increasing_id is unique within one execution but not consecutive and not stable. If I truly need consecutive numbers, I range-partition, count per partition, compute offsets and add local row numbers.

**One customer has 200 million events and the window job fails. What do you do?**

**Strong answer:** I check whether that customer is real. If it is a test or default key, I exclude it by a documented rule. If it is real, I reduce rows before the window, use a streaming-friendly function, process it separately with another algorithm such as pre-aggregation by hour, or increase memory only for that part.

## Links

- Window Functions
- Shuffles and Data Skew
