# Spark SQL

## Summary

Spark SQL and DataFrame expressions share the same optimizer. Choose the form that makes a transformation **clear and testable**.

## Key Concepts

| Object | Scope |
|---|---|
| DataFrame | Current application |
| Temporary view | Current Spark session |
| Global temporary view | Spark application |
| Table | Catalog, according to its lifecycle |
| View | Saved query in a catalog |

- Use parameters for values
- ANSI mode affects casts and invalid operations
- Catalog access and permissions depend on the platform

## Deep Dive

**One engine, several languages**

A SQL string, a Python DataFrame and a Scala DataFrame become the same logical plan. Asking which is faster is like asking whether a route is shorter when described in English or Portuguese. If two forms produce different plans, they said different things. Choose for clarity: SQL for relational logic that analysts read, DataFrame code for reusable functions, parameters and tests.

**The journey of a query**

1. The parser checks syntax and builds an unresolved plan
1. The analyzer resolves tables, columns and types with the catalog
1. The optimizer rewrites the plan with rules and statistics
1. The planner chooses physical operators
1. Adaptive execution may revise the plan while it runs

Knowing the step helps you read errors. A parse error is syntax. An analysis error is a missing column or wrong type, and it appears immediately. A runtime error is in the data.

**Views: names for plans**

A temporary view is a name for a plan in your session. It stores no data. Querying it three times computes it three times. A global temporary view is visible to other sessions of the same application. A catalog view persists its definition. A cached table stores data, but only for the lifetime of the cluster. A materialized view, where the platform offers it, stores results and refreshes them. Confusing these is a common reason for slow notebooks.

**The catalog matters**

Tables are found through a catalog, such as Hive metastore, Glue, Unity Catalog or an Iceberg catalog. It stores schema, location, partitions and, with luck, statistics. If files are added behind its back, partitions may be missing from queries until they are registered. Table formats avoid this by tracking files themselves.

**Statistics and cost-based decisions**

Without statistics, Spark guesses sizes from file sizes and simple rules. ANALYZE TABLE can collect row counts and column statistics, which help choose join order and broadcasts. Adaptive execution corrects some bad guesses using real shuffle sizes, but it cannot undo a wasteful scan that already happened.

**Parameters and injection**

Never build SQL by joining user text into a string. spark.sql accepts named parameters, which are treated as values. For identifiers, such as table names chosen by configuration, validate against an allowed list. An internal tool is also an attack surface, and quotes in a customer name can break a job even without an attacker.

**ANSI mode: correctness by default**

Older Spark returned null for an invalid cast and wrapped around on integer overflow. With ANSI mode on, these raise errors. If you migrate, expect failures that reveal data problems that were always there. Use try_cast, try_divide or explicit checks where bad input is a normal case, and let the rest fail.

**Dialect differences to remember**

Spark SQL offers QUALIFY in recent versions, LATERAL VIEW and explode, higher-order functions with lambdas, struct and map types, and MERGE for table formats that support it. It lacks some features of transactional databases. Code that uses functions such as date_format depends on Spark patterns that differ from PostgreSQL or BigQuery. When porting queries, verify results on edge dates, nulls and integer division rather than only syntax.

**Hints are requests, not commands**

BROADCAST, MERGE, SHUFFLE_HASH and REPARTITION hints influence the planner. They freeze a decision that may be right today and wrong when the data grows. Use them when you understand why the optimizer is wrong, write a comment, and review them. First try to fix the cause, such as missing statistics.

**Reading EXPLAIN**

Use the formatted mode. Read from the bottom, where the scans are. Look for PushedFilters and PartitionFilters, ReadSchema with only needed columns, Exchange nodes, which are shuffles, the join type, and AdaptiveSparkPlan. An asterisk and number mark operators compiled together. An Exchange that could be avoided is usually your best opportunity.

**When SQL becomes hard to maintain**

A 600-line query with ten CTEs is hard to test. Split it into named models or views with checks between them. If you find yourself generating SQL strings in loops, use DataFrame functions or a tool such as dbt instead.

**See that both forms give the same plan**

```python
df = spark.range(1000).withColumn("city", (F.col("id") % 3).cast("string"))
df.createOrReplaceTempView("numbers")
a = df.where("id > 10").groupBy("city").count()
b = spark.sql("SELECT city, count(1) AS count FROM numbers WHERE id > 10 GROUP BY city")
print(sorted(map(tuple, a.collect())) == sorted(map(tuple, b.collect())))
print("HashAggregate" in a._jdf.queryExecution().executedPlan().toString(), "HashAggregate" in b._jdf.queryExecution().executedPlan().toString())
```

**Output:** True, then True True. Both use the same operators.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Catalog | Glue Data Catalog | Lakehouse runtime catalog |
| Serverless SQL alternative | Athena, Redshift Serverless | BigQuery |
| Governance | Lake Formation | Knowledge Catalog and IAM |

## Examples

**Query a temporary view**

```python
orders = spark.createDataFrame([("Porto", 50), ("Porto", 30), ("Lisbon", 20)], ["city", "total"])
orders.createOrReplaceTempView("orders")
result = spark.sql("SELECT city, SUM(total) AS revenue FROM orders GROUP BY city ORDER BY city")
print([tuple(row) for row in result.collect()])
```

**Output:** [('Lisbon', 20), ('Porto', 80)]

**Pass a value as a parameter**

```python
result = spark.sql("SELECT SUM(total) AS revenue FROM orders WHERE city = :city", args={"city": "Porto"})
print(result.first()["revenue"])
```

**Output:** 80

**Use CTEs and windows**

```python
query = (
    "WITH ranked AS ("
    " SELECT *, ROW_NUMBER() OVER (PARTITION BY city ORDER BY total DESC) AS rn FROM orders"
    ") SELECT city, total FROM ranked WHERE rn = 1 ORDER BY city"
)
print([tuple(row) for row in spark.sql(query).collect()])
```

**Output:** [('Lisbon', 20), ('Porto', 50)]

**Query arrays with a higher-order function**

```python
spark.createDataFrame([(1, [10, 20])], ["id", "amounts"]).createOrReplaceTempView("baskets")
row = spark.sql("SELECT transform(amounts, x -> x * 2) AS doubled FROM baskets").first()
print(row["doubled"])
```

**Output:** [20, 40]

**Compare SQL and DataFrame results**

```python
left = spark.sql("SELECT city, COUNT(*) AS n FROM orders GROUP BY city")
right = orders.groupBy("city").agg(F.count("*").alias("n"))
print(left.exceptAll(right).isEmpty() and right.exceptAll(left).isEmpty())
```

**Output:** True

## Common Pitfalls

- Building SQL by joining untrusted values into strings
- Assuming SQL is faster than equivalent DataFrame code
- Reusing a temporary view name by accident
- Assuming every SQL dialect behaves the same

## Interview Questions

**1. Is Spark SQL faster than DataFrames?**

Equivalent built-in expressions generally use the same engine.

**2. How long does a temporary view live?**

Until it is dropped or its Spark session ends.

**3. How do you compare two DataFrames?**

Compare schemas, counts and differences in both directions, preserving duplicates.

## Interview Answers in Depth

**Is Spark SQL faster than the DataFrame API?**

**Strong answer:** No. Both compile to the same plans. Differences come from what was expressed, such as a UDF or a missing filter. I choose by readability and testability.

**Trap:** repeating that SQL is optimized and DataFrames are not.

**What happens between spark.sql and the result?**

**Strong answer:** Parsing, analysis against the catalog, logical optimization, physical planning with costs, code generation, and execution in stages, with adaptive changes at shuffle boundaries. It is lazy, so execution starts with an action.

**A temporary view is queried by five dashboards and is slow. Why?**

**Strong answer:** A temporary view is only a stored plan, so each query recomputes it. I would materialize it as a table with a refresh rule, or cache it if it is short-lived and reused within one application. I would also check the plan itself.

## Links

- CTEs and Recursive CTEs
- Databricks SQL
