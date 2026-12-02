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

## Links

- CTEs and Recursive CTEs
- Databricks SQL
