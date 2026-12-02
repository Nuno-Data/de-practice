# DataFrame Operations

## Summary

DataFrame operations select, transform, combine and summarize columns. Prefer **built-in expressions**, because Spark can optimize them.

## Key Concepts

| Need | Operation |
|---|---|
| Choose columns | select |
| Add or replace | withColumn, withColumns |
| Filter | where or filter |
| Aggregate | groupBy and agg |
| Remove duplicates | dropDuplicates |
| Combine rows | unionByName |
| Nested data | explode, struct, transform |

- Use a window when choosing a specific duplicate
- Column expressions are evaluated by Spark, not as ordinary Python values

## Examples

**Select and calculate**

```python
df = spark.createDataFrame([(1, " porto ", 50), (2, "Lisbon", 20)], ["id", "city", "total"])
clean = df.select(
    "id",
    F.initcap(F.trim("city")).alias("city"),
    F.when(F.col("total") >= 40, "large").otherwise("small").alias("size"),
)
print([tuple(row) for row in clean.orderBy("id").collect()])
```

**Output:** [(1, 'Porto', 'large'), (2, 'Lisbon', 'small')]

**Aggregate**

```python
df = spark.createDataFrame([("Porto", 50), ("Porto", 30), ("Lisbon", 20)], ["city", "total"])
result = df.groupBy("city").agg(
    F.count("*").alias("orders"),
    F.sum("total").alias("revenue"),
    F.avg("total").alias("average"),
)
print([tuple(row) for row in result.orderBy("city").collect()])
```

**Output:** Lisbon has 1, 20 and 20. Porto has 2, 80 and 40.

**Keep the latest row deterministically**

```python
df = spark.createDataFrame([(1, 1, "Porto"), (1, 2, "Lisbon"), (2, 1, "Faro")], ["id", "version", "city"])
window = Window.partitionBy("id").orderBy(F.desc("version"), F.asc("city"))
latest = df.withColumn("rn", F.row_number().over(window)).where("rn = 1").drop("rn")
print([tuple(row) for row in latest.orderBy("id").collect()])
```

**Output:** [(1, 2, 'Lisbon'), (2, 1, 'Faro')]

**Explode nested items**

```python
df = spark.createDataFrame([(10, ["A1", "B2"]), (11, [])], "order_id INT, items ARRAY<STRING>")
print([tuple(row) for row in df.select("order_id", F.explode_outer("items").alias("item")).orderBy("order_id", "item").collect()])
```

**Output:** A1 and B2 for order 10, and null for order 11

**Combine changing schemas**

```python
old = spark.createDataFrame([(1,)], ["id"])
new = spark.createDataFrame([(2, "Porto")], ["id", "city"])
print([tuple(row) for row in old.unionByName(new, allowMissingColumns=True).orderBy("id").collect()])
```

**Output:** [(1, None), (2, 'Porto')]

**Pivot**

```python
df = spark.createDataFrame([("Porto", "paid"), ("Porto", "new"), ("Lisbon", "paid")], ["city", "status"])
result = df.groupBy("city").pivot("status", ["new", "paid"]).count().fillna(0)
print([tuple(row) for row in result.orderBy("city").collect()])
```

**Output:** [('Lisbon', 0, 1), ('Porto', 1, 1)]

## Common Pitfalls

- Using union when column order may differ
- Adding many columns in a long loop
- Using dropDuplicates when a specific row must win
- Using explode when empty parents must remain

## Interview Questions

**1. select or withColumn?**

select defines an output. withColumn adds or replaces one column.

**2. How do you keep the latest record?**

Use row_number with a complete ordering and filter to one.

**3. explode or explode_outer?**

explode_outer keeps parents whose array is empty or null.

## Links

- Window Functions in Spark
- Joins and Broadcast Joins
