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

## Links

- Shuffles and Data Skew
- Spark UI, Debugging and Testing
