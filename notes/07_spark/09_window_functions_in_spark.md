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

## Links

- Window Functions
- Shuffles and Data Skew
