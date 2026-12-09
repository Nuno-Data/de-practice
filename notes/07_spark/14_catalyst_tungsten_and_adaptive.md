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

## Deep Dive

**Three answers to three questions**

Catalyst answers: what is the best way to express this work? Tungsten answers: how can this machine execute it efficiently? Adaptive execution answers: now that we see real data, was the plan right? Knowing which one is responsible helps you diagnose: a missing pushdown is Catalyst, heavy garbage collection points to objects that escape Tungsten's format, and a bad join size is where AQE can help.

**Catalyst: rules and costs**

Your code becomes a tree. The analyzer resolves names and types. Then rules rewrite the tree again and again until nothing changes: push filters down, remove unused columns, combine projections, simplify constants, convert some outer joins to inner joins when a later filter rejects nulls, and reorder inner joins when statistics exist. Finally the planner produces physical alternatives and picks by cost. Because it works on expressions, anything it cannot see into, such as a UDF or a typed lambda, stops these rules.

**Examples of what it rescues**

- You filter after a join, and it filters before
- You select 3 of 100 columns at the end, and it reads only 3
- You write two filters, and it combines them
- You sort and then aggregate, and it may drop the useless sort

**What it cannot rescue**

It cannot know that two columns are correlated, that your key is unique unless told, or that your Python function is a simple comparison. It cannot fix a wrong grain. It does not reorder across some outer joins, because that would change the result.

**Tungsten: respect the hardware**

JVM objects are wasteful: a four-letter string may occupy about 48 bytes, and millions of objects keep the garbage collector busy. Tungsten stores rows in compact binary form in managed memory. It sorts using prefixes that fit in processor caches. Whole-stage code generation fuses several operators into one loop, which avoids virtual calls per row. In plans, an asterisk with a number marks these fused sections. Vectorized readers process Parquet columns in batches. Some platforms go further with native engines written in C++ or Rust that replace parts of the JVM execution.

**Why UDFs hurt Tungsten too**

A typed lambda needs real objects, so the binary row is decoded, your function is called, and the result is encoded again. The fused loop is interrupted. Built-in expressions avoid all of this.

**Adaptive Query Execution**

Static plans rely on estimates. After a shuffle, Spark knows the exact size of each partition. AQE pauses at these points and replans the remainder. It can combine many tiny partitions into fewer, change a sort-merge join into a broadcast join when a side turned out small, and split skewed partitions in supported joins. It is enabled by default since Spark 3.2.

**Limits of AQE**

It acts only at exchange boundaries. If there is no shuffle, there is nothing to learn from. It cannot undo a scan of data that should have been pruned. It splits skew in joins, not in windows or in aggregations of one key. A switch to broadcast happens after the map side of the shuffle was already done, so part of the cost is already paid. And plans shown before execution are initial plans: look at the final plan after running.

**Dynamic partition pruning**

In a star query with a filter on the date dimension, the fact's partitions are not filtered directly. Spark can run the dimension filter first and use its result to skip fact partitions at runtime. It works when the fact is partitioned by the join key and the dimension side is selective. It can turn a full scan into a small one, so make sure that your layout allows it.

**Statistics still matter**

AQE reduces the damage of missing statistics, but join order is decided early. Collecting table and column statistics on important tables helps the first plan be good.

**How to read a plan as a story**

Start at the scans: which files, columns and filters? Go up: where are the exchanges, and could any be avoided? Which joins, with what build side? Are partial and final aggregates present? After execution, compare rows out of each node with your expectation. A node that outputs far more rows than expected usually means a join multiplication.

**When to disable or override**

Rarely. If a plan regresses after an upgrade, compare old and new plans and find the rule or estimate that changed. Forcing settings globally to fix one query often harms ten others. Prefer fixing statistics, layout or the query itself.

**See columns and filters disappear from the read**

```python
df = spark.range(1000).selectExpr("id", "id * 2 AS a", "id * 3 AS b", "id * 4 AS c")
q = df.where("a > 100").select("a").where("a < 110")
optimized = q._jdf.queryExecution().optimizedPlan().toString()
print(q.count(), "* 3" in optimized, "* 4" in optimized)
```

**Output:** 4 False False. The unused columns are never computed.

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

## Interview Answers in Depth

**What is the Catalyst optimizer?**

**Strong answer:** It is Spark's extensible optimizer. It resolves the plan, applies rules such as predicate pushdown, column pruning and constant folding, and chooses physical operators with costs. It works on structured expressions, so UDFs limit it.

**Follow-up: give an example of something it cannot optimize.** A Python UDF filter cannot be pushed to Parquet.

**What does AQE do?**

**Strong answer:** It uses runtime statistics at shuffle boundaries to coalesce small partitions, switch join strategies and split skewed join partitions. It reduces manual tuning but does not fix bad layout, window skew or wasteful scans.

**Trap:** claiming AQE solves all skew.

**Why is Spark efficient despite running on the JVM?**

**Strong answer:** Tungsten keeps data in compact binary form with managed memory, which avoids many objects, uses cache-friendly algorithms, and generates code that fuses operators. Vectorized columnar reading helps as well.

## Links

- Query Plans and Optimization
- Joins and Broadcast Joins
