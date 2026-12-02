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

## Links

- Joins
- Shuffles and Data Skew
