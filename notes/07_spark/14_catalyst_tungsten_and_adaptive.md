# Catalyst, Tungsten and Adaptive Query Execution

## Summary

**Catalyst** plans queries, **Tungsten** improves memory and execution, and **AQE** changes suitable parts of a plan using runtime statistics.

## Key Concepts

| Plan | Meaning |
|---|---|
| Parsed | Initial logical structure |
| Analyzed | Names and types resolved |
| Optimized | Logical improvements applied |
| Physical | Concrete operators chosen |
| Adaptive | Plan updated during execution |

- Catalyst can prune columns, push filters and simplify expressions
- Tungsten uses efficient memory layouts and code generation
- AQE can combine partitions, change joins and handle some skew

## Examples

**Inspect an optimized plan**

```python
df = spark.range(100).select("id", (F.col("id") * 2).alias("unused")).where("id < 5").select("id")
plan = df._jdf.queryExecution().optimizedPlan().toString()
print("unused" not in plan, df.count())
```

**Output:** True 5. Use explain("formatted") in normal work.

**See Parquet filter pushdown**

```python
import tempfile
import pyarrow as pa
import pyarrow.parquet as pq
from pathlib import Path

path = str(Path(tempfile.mkdtemp()) / "data.parquet")
pq.write_table(pa.table({"id": list(range(100)), "text": ["x"] * 100}), path)
df = spark.read.parquet(path).where("id = 7").select("id")
plan = df._jdf.queryExecution().executedPlan().toString()
print("PushedFilters" in plan, "text" not in plan)
```

**Output:** True True

**See adaptive execution**

```python
df = spark.range(1000).groupBy((F.col("id") % 10).alias("group")).count()
df.collect()
print("AdaptiveSparkPlan" in df._jdf.queryExecution().executedPlan().toString())
```

**Output:** True

**Print each plan**

```text
df.explain(mode="extended")
df.explain(mode="formatted")
```

## Common Pitfalls

- Assuming every filter reaches the data source
- Disabling AQE without measuring
- Treating estimated and runtime plans as identical
- Hiding simple logic inside UDFs

## Interview Questions

**1. What does Catalyst do?**

It analyzes, optimizes and plans structured queries.

**2. What does AQE do?**

It changes suitable execution choices using runtime information.

**3. What is predicate pushdown?**

Applying a filter at or near the data source.

## Links

- Query Plans and Optimization
- Joins and Broadcast Joins
