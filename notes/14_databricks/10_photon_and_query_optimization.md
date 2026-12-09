# Photon and Query Optimization

## Summary

Photon is Databricks' native vectorized query engine for supported work. Optimize **data read, movement, skew and plans** before relying on an engine setting.

## Key Concepts

| Problem | Response |
|---|---|
| Too much data | Filter and select |
| Poor layout | Improve clustering and files |
| Large shuffle | Aggregate or broadcast carefully |
| Skew | Find and treat hot keys |
| Stale estimates | Update statistics where appropriate |

- Unsupported operations may use another execution path
- Compare runtime, resources and correctness

## Deep Dive

**What Photon is**

A vectorized engine in C++ which replaces parts of Spark's JVM execution. It works on column batches, uses CPU instructions better and avoids garbage collection. Strong in scans, filters, aggregations, hash joins and Delta writes such as MERGE. Weak or absent in Python UDFs, RDD code and some expressions: then the plan goes back to the JVM, with conversion cost.

**It costs DBUs**

Photon compute has a higher DBU rate. If a job becomes 2.5 times faster at double the rate, you save 20 percent plus machine time. If only 20 percent of the plan uses Photon, you may pay more. So measure the cost per run and not only duration. The example does this.

**Read the plan for Photon**

Operators named Photon..., and the UI shows the share of time in Photon. Look for the boundary where rows convert. A Python UDF in the middle of a query often breaks it. Replace it by built-in functions or at least a pandas UDF.

**Adaptive query execution**

After each shuffle, Spark knows real sizes. It merges small partitions, changes sort-merge to broadcast joins, and splits skewed partitions. It cannot fix a bad grain, an explosion by duplicate keys, or a skew in an aggregation without a join. Explain both what it does and does not.

**Data skipping on Databricks**

Statistics per file, dynamic file pruning (values from the small side of a join prune files of the large), clustering, and bloom-like indexes in special cases. Dynamic pruning works when the large table is clustered or partitioned by the join key and the small side is filtered. A star schema with a filter on a dimension profits most.

**A method that always works**

One: reproduce with fixed input. Two: note time, cost, bytes read, shuffle, spill. Three: find the stage with the most time. Four: classify: scan, shuffle, skew, spill, driver, UDF, write. Five: change one thing. Six: compare results for equality, then time and cost, three times. Seven: document. Interviewers look for this order.

**Typical gains**

Filter early and select columns: often the greatest. Remove duplicate keys before a join. Replace a UDF. Broadcast a small table. Fix small files. Cluster. Increase partitions when tasks spill. Only then hardware.

**count and display are work**

Each action recalculates the lineage. Five counts for logging on an uncached frame read the source five times. Use metrics from the write, observe(), or a cached intermediate when it is really reused.

**Caching**

Delta/disk cache is automatic on SSD, safe. df.cache() takes memory, can be stale, and is needed only for repeated use. Persisting everything slows down.

**Writing side**

Optimized writes and auto compaction make good file sizes by extra shuffle. For many small appends they help. For large well-partitioned writes they only cost time.

**Statistics**

ANALYZE TABLE gives row counts and distinct values for join order. Predictive optimization may do it automatically. Wrong estimates lead to wrong join order, visible as estimated 1,000 and actual 80 million.

**Faster is not always cheaper**

```python
def cost(minutes, dbu_rate, dbu_price, vm_hour):
    return round(minutes / 60 * (dbu_rate * dbu_price + vm_hour), 2)

base = cost(60, 10, 0.15, 4)
print(base, cost(24, 20, 0.15, 4), cost(52, 20, 0.15, 4))
```

**Output:** 5.5 2.8 6.07. Photon at 2.5 times speed saves half, going only from 60 to 52 minutes it costs more. Illustrative prices.

**Repeated actions read again**

```python
reads = 0

def source():
    global reads
    reads += 1
    return [1, 2, 3, 4]

for _ in range(3):
    sum(1 for x in source() if x > 1)
lazily = reads
cached = source()
for _ in range(3):
    sum(1 for x in cached if x > 1)
print(lazily, reads - lazily)
```

**Output:** 3 1

## AWS and GCP

| Performance tool | AWS alternative | GCP alternative |
|---|---|---|
| Spark plans | EMR and Glue Spark UI | Managed Service for Apache Spark history |
| Warehouse plans | Redshift system views | BigQuery execution details |

## Examples

**Python: batch processing idea**

```python
import pyarrow as pa
import pyarrow.compute as pc

values = pa.array([10, -1, 20, None])
print(pc.sum(pc.filter(values, pc.greater(values, 0))).as_py())
```

**Output:** 30

**SQL: reduce before joining**

```sql
CREATE TABLE facts AS SELECT range % 100 AS customer_id, range AS amount FROM range(10000);
CREATE TABLE customers AS SELECT range AS customer_id, 'C' || range AS name FROM range(100);
WITH totals AS (SELECT customer_id, SUM(amount) AS total FROM facts GROUP BY customer_id)
SELECT COUNT(*), SUM(total) FROM totals JOIN customers USING (customer_id);
```

**Result:** 100 rows, with total 49995000

**Python: compare a controlled change**

```python
before = {"seconds": 40, "bytes": 1000, "rows": 50}
after = {"seconds": 25, "bytes": 400, "rows": 50}
print(before["rows"] == after["rows"], round(before["seconds"] / after["seconds"], 2))
```

**Output:** True 1.6

**Databricks SQL: inspect a plan**

```text
EXPLAIN FORMATTED
SELECT city, SUM(total) FROM main.sales.orders GROUP BY city;
```

## Common Pitfalls

- Comparing cold and warm cache results unfairly
- Adding compute before checking the plan
- Assuming every operation uses Photon

## Interview Questions

**1. What is Photon?**

A native vectorized engine for supported Databricks work.

**2. How do you optimize a query?**

Check correctness and baseline, inspect the plan, reduce the main work and measure again.

**3. Why compare bytes as well as time?**

Runtime alone may be affected by cache or concurrent work.

## Interview Answers in Depth

**A Spark job on Databricks went from 20 to 90 minutes. How do you find the reason?**

**Strong answer:** Compare two runs: input size, code version, runtime, cluster. In the Spark UI find the stage that grew. Check skew, spill, files read, join type and rows out of the join. Often data volume per key or a changed plan. I fix one cause, check equality of results, and add an alert on duration per GB.

**Follow-up: code and volume are the same?** Small files, statistics, cloud throttling, spot loss, or a neighbor on shared compute.

**Is Photon always worth it?**

**Strong answer:** No, I measure cost per run. It is strong for scans, joins, aggregates and merges, and weak with Python UDFs. Price and speed both matter.

**Trap:** answering only "it is faster".

**What does AQE do?**

**Strong answer:** Uses runtime statistics after shuffles to coalesce partitions, switch join strategy and split skewed join partitions. It does not correct wrong logic or skewed aggregation.

## Links

- Catalyst, Tungsten and Adaptive Query Execution
- Performance Tuning Method
