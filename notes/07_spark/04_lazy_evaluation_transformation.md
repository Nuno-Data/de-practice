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

## Links

- Catalyst, Tungsten and Adaptive Query Execution
- Caching and Persistence
