# Joins and Broadcast Joins

## Summary

Joins often require a shuffle. A **broadcast join** copies a small input to executors, which can avoid shuffling the large input.

## Key Concepts

| Strategy | Good for |
|---|---|
| Broadcast hash | One suitably small side |
| Shuffle hash | Hash tables that fit per partition |
| Sort merge | Large equality joins |
| Broadcast nested loop | Small input or non-equality condition |
| Cartesian | Every combination, used carefully |

- Adaptive execution can change a strategy using runtime sizes
- A broadcast must fit in driver and executor memory
- Check join keys for nulls, duplicates and skew

## Deep Dive

**The fundamental constraint**

To join two rows, they must be on the same machine. There are only two ways to achieve this: send the small table to everyone, or send both tables so that equal keys meet. Everything about Spark joins is a variation of these.

**Broadcast hash join, step by step**

The small side is collected to the driver, built into a hash table, and distributed to every executor. Each task then streams its part of the large side and looks up matches. The large table does not move, no sort is needed, and skew in the large side's key does not create a hot partition. This is the best join whenever it is possible. The limits: the small side must fit in the driver and in each executor, after decompression and as a hash table, which can be several times its size on disk. The default automatic threshold is 10 MB by estimated size. Broadcasting 2 GB because the file is 300 MB compressed is a classic way to kill a driver.

**Sort-merge join**

Both sides are shuffled by key, sorted within each partition, and merged. It handles two huge tables and can spill to disk, so it rarely fails outright. It is also the slowest, because it shuffles and sorts both sides.

**Shuffle hash join**

Both sides are shuffled, then the smaller one of each partition is built into a hash table. It avoids sorting and is good when one side is much smaller but not small enough to broadcast. If a partition's build side is too large for memory, it can fail.

**Nested loop and Cartesian**

Without an equality condition, Spark cannot hash or merge by key. It compares many pairs. If you see BroadcastNestedLoopJoin or CartesianProduct in a plan, ask whether an equality condition is missing. For range joins, such as finding the price valid at a time, add an equality on a bucket, such as the day, so that only candidates are compared.

**Which side can be broadcast depends on the join type**

In a left outer join, only the right side can be broadcast. If Spark broadcast the left side, each task could not know whether a left row was matched somewhere else, so unmatched rows could not be decided correctly. For a full outer join, a broadcast hash join is not possible. If your hint is ignored, this is often the reason.

**Skewed keys**

In a shuffle join, all rows with one key go to one task. If key 0 has 40 percent of rows, one task does 40 percent of the work. Options, from simplest: remove rows that cannot match, such as null keys. Broadcast the other side. Let adaptive execution split the skewed partition, which works when it is detected and the join type allows it. Join hot keys separately and union the results. Salt: add a random bucket to the large side, and replicate the small side once per bucket.

Salting costs: with 20 buckets the other side becomes 20 times larger. So salt only the hot keys when you can.

**Null keys**

Rows with a null key never match in an equality join. In a left join they must be kept, so they are all shuffled to the same partition and sit there. Splitting them off and adding them back with union can remove hours.

**Joining many dimensions to a fact**

Filter each dimension first and broadcast it. With dynamic partition pruning, a filter on a dimension can prevent reading fact partitions at all, if the fact is partitioned by the join key. This is one of the largest gains available for star queries.

**Bucketing and storage-partitioned joins**

If two large tables are stored bucketed by the join key with compatible bucketing, Spark can join without shuffling. The cost moves to write time and to maintaining the layout. It pays off when the same large join is repeated often.

**Row multiplication still applies**

Performance tuning does not fix a wrong grain. If the key is not unique on either side, the output explodes and every join algorithm becomes slow. A sudden slowdown of a join is often a duplicate key that appeared upstream. Check uniqueness before you tune.

**How to choose**

| Situation | Approach |
|---|---|
| One side small after filtering | Broadcast |
| Both large, balanced keys | Sort-merge, with AQE |
| Both large, one hot key | Split or salt |
| No equality | Rewrite or bucket the range |
| Same join every day | Consider bucketed layout |

**Salting keeps the result and spreads the work**

```python
facts = spark.createDataFrame([("hot", n) for n in range(90)] + [("cold", n) for n in range(10)], ["key", "v"])
dims = spark.createDataFrame([("hot", "H"), ("cold", "C")], ["key", "name"])
salted = facts.withColumn("salt", F.pmod(F.xxhash64("v"), F.lit(8)))
spread = dims.withColumn("salt", F.explode(F.sequence(F.lit(0), F.lit(7))))
print(facts.join(dims, "key").count(), salted.join(spread, ["key", "salt"]).count())
print(salted.where("key = 'hot'").select("salt").distinct().count() > 1)
```

**Output:** 100 100, then True. The same rows result, and the hot key is spread over several groups.

## AWS and GCP

| Service | What to inspect |
|---|---|
| AWS EMR or Glue | Spark UI, executor memory and shuffle |
| GCP Managed Service for Apache Spark | Spark history, executor memory and shuffle |

## Examples

**Broadcast a dimension**

```python
orders = spark.createDataFrame([(10, 1, 50), (11, 99, 20)], ["order_id", "customer_id", "total"])
customers = spark.createDataFrame([(1, "Ana")], ["customer_id", "name"])
joined = orders.join(F.broadcast(customers), "customer_id", "left")
print([tuple(row) for row in joined.select("order_id", "name").orderBy("order_id").collect()])
print("BroadcastHashJoin" in joined._jdf.queryExecution().executedPlan().toString())
```

**Output:** [(10, 'Ana'), (11, None)], then True

**Anti join**

```python
print([row["order_id"] for row in orders.join(customers, "customer_id", "left_anti").collect()])
```

**Output:** [11]

**Check uniqueness before joining**

```python
keys = spark.createDataFrame([(1,), (1,), (2,)], ["customer_id"])
print([tuple(row) for row in keys.groupBy("customer_id").count().where("count > 1").collect()])
```

**Output:** [(1, 2)]

**Avoid ambiguous columns**

```python
left = spark.createDataFrame([(1, "old")], ["id", "status"]).alias("l")
right = spark.createDataFrame([(1, "new")], ["id", "status"]).alias("r")
result = left.join(right, F.col("l.id") == F.col("r.id")).select(
    F.col("l.id").alias("id"),
    F.col("l.status").alias("old_status"),
    F.col("r.status").alias("new_status"),
)
print(tuple(result.first()))
```

**Output:** (1, 'old', 'new')

**Match nulls deliberately**

```python
a = spark.createDataFrame([(None,), ("x",)], "a STRING")
b = spark.createDataFrame([(None,), ("x",)], "b STRING")
print(a.join(b, a["a"] == b["b"]).count(), a.join(b, a["a"].eqNullSafe(b["b"])).count())
```

**Output:** 1 2

## Common Pitfalls

- Broadcasting an input that is too large
- Joining duplicate keys without expecting multiplication
- Filtering an outer-join result in a way that removes unmatched rows
- Leaving ambiguous column names

## Interview Questions

**1. When do you broadcast?**

When one side is small enough for driver and executor memory and the join type supports it.

**2. What is a sort-merge join?**

Spark partitions and sorts both sides, then merges matching keys.

**3. Why might a join create too many rows?**

Keys match several rows on one or both sides.

## Interview Answers in Depth

**Which join strategies does Spark have, and how does it choose?**

**Strong answer:** Broadcast hash, shuffle hash, sort-merge, and nested loop or Cartesian for non-equality. It considers the join type, whether there is an equality condition, estimated sizes against the broadcast threshold, hints, and, with AQE, the real sizes at runtime. I prefer broadcast when one side is truly small in memory.

**Follow-up: why was my broadcast hint ignored?** The join type may not allow that side, or the table exceeds hard limits.

**Trap:** raising the broadcast threshold to 1 GB as a general solution.

**One task takes an hour while others take seconds. Fix it.**

**Strong answer:** I confirm skew by comparing shuffle read per task, then find the hot keys, including null. I filter impossible matches, try broadcast, rely on AQE skew handling, and only then split hot keys or salt. I verify that row counts and totals are unchanged.

**How would you join two 5 TB tables?**

**Strong answer:** I reduce first: needed columns, filters, pre-aggregation, uniqueness. Then a sort-merge join with enough partitions so that each task handles a reasonable size, checking skew and spill. If it is frequent, I change the layout so they are bucketed or clustered by the key, or I maintain the joined result incrementally.

## Links

- Joins
- Shuffles and Data Skew
