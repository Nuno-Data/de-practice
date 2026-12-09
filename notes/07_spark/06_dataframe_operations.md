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

## Deep Dive

**A DataFrame is a sentence about data**

Each operation adds a clause to a sentence: from orders, where paid, with the city cleaned, grouped by city. Nothing is computed until someone asks. Thinking this way helps you write code that can be read, reviewed and optimized, rather than a sequence of steps that happen to work.

**Column expressions are not Python values**

F.col("total") > 50 does not produce True or False. It produces an expression. That is why if df.total > 50 raises an error, and why you use &, | and ~ with parentheses instead of and, or and not. Python's operator precedence makes the parentheses necessary: df.a > 1 & df.b < 5 is not parsed as you expect. This confusion is behind many beginner errors.

**select, withColumn and the size of plans**

withColumn is convenient for a few columns. In a loop over hundreds it creates a plan with hundreds of nested projections, and analysis becomes slow. A single select with a list of expressions does the same in one step. It also makes the output schema explicit, which protects downstream code from unexpected columns.

**Choosing which row survives**

dropDuplicates on a key keeps an arbitrary row. If rows differ in other columns, the result can change between runs. When a particular row must win, use a window with a full ordering, or an aggregation such as max over a struct that begins with the ordering columns. The struct trick often avoids a sort, because it is a normal aggregation: max of (version, city) returns the row with the highest version together with its city.

**Union is positional**

union matches columns by position. If two DataFrames have the same columns in a different order, values land in the wrong columns without an error when the types match. unionByName is safer, and allowMissingColumns fills absent ones with nulls. Neither removes duplicates.

**Nulls behave as in SQL**

A filter of city != 'Porto' drops null cities. Use eqNullSafe or explicit conditions. Aggregates skip nulls. count("*") and count("column") differ. fillna changes meaning and should be a deliberate choice, not a cleanup reflex.

**Arrays, structs and maps**

Nested data is natural in Spark. explode creates one row per element and drops rows with empty or null arrays, while explode_outer keeps them. After an explode the grain has changed, so parent measures repeat. Often you do not need to explode: transform, filter, aggregate and exists work inside the array, keep the grain, and avoid a later groupBy and its shuffle. Knowing these higher-order functions is a sign of experience.

**Pivot**

pivot turns values into columns. Without an explicit list of values, Spark runs an additional job to find them, and the schema of your output depends on the data of the day. Provide the list. Remember that a pivot is an aggregation, so combinations that do not exist become null.

**Types and casting**

Under ANSI mode, which newer Spark versions enable by default, an invalid cast or an overflow raises an error instead of returning null. That is better for correctness, but migrated jobs may start failing. Use try_cast where bad input is expected and handled. Use decimals for money and state precision and scale: multiplying decimals increases precision, and results may be rounded.

**Writing code that can be tested**

Structure a job as functions that take and return DataFrames: clean_orders(df), add_revenue(df), daily_sales(df). Reading and writing stay at the edges. Each function can be tested with five rows in memory. chained with transform, the job reads like a table of contents. Monolithic notebooks cannot be tested and cannot be explained.

**Know the cost of each verb**

| Operation | Moves data? |
|---|---|
| select, filter, withColumn, explode | No |
| union | No |
| groupBy, distinct, dropDuplicates | Yes |
| join | Usually, unless broadcast |
| orderBy | Yes, all rows |
| repartition | Yes |
| coalesce | Not normally |
| limit | Little |

**Latest row without a window**

```python
df = spark.createDataFrame([(1, 1, "Porto"), (1, 2, "Lisbon"), (2, 1, "Faro")], ["id", "version", "city"])
latest = df.groupBy("id").agg(F.max(F.struct("version", "city")).alias("r")).select("id", "r.version", "r.city")
print([tuple(row) for row in latest.orderBy("id").collect()])
orders = spark.createDataFrame([(10, [5, 20, 30])], ["order_id", "amounts"])
total = orders.select("order_id", F.aggregate(F.filter("amounts", lambda x: x > 10), F.lit(0).cast("long"), lambda a, x: a + x).alias("total"))
print(tuple(total.first()))
```

**Output:** [(1, 2, 'Lisbon'), (2, 1, 'Faro')], then (10, 50) without any explode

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

## Interview Answers in Depth

**How do you deduplicate in Spark?**

**Strong answer:** I define the business key and the survival rule. For exact copies, dropDuplicates is fine. If a specific row must win, I use row_number over a window with a deterministic order, or max of a struct, which avoids sorting. For very large data I also check the key distribution, because the shuffle is by key.

**Trap:** dropDuplicates on a key when the remaining columns differ.

**What is the difference between explode and a higher-order function?**

**Strong answer:** explode changes the grain to one row per element, and usually leads to a later aggregation and shuffle. Higher-order functions compute inside the array and keep one row. I use them when I need a result per parent.

**How do you structure a PySpark job for testing?**

**Strong answer:** Pure functions from DataFrame to DataFrame, explicit schemas, I/O at the edges, parameters instead of globals. I test with small DataFrames including nulls, duplicates and empty input, compare schema and rows without relying on order, and add a few integration tests with real storage.

## Links

- Window Functions in Spark
- Joins and Broadcast Joins
