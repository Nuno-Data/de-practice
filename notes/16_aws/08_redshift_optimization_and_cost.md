# Redshift Optimization and Cost

## Summary

Optimize Redshift through **less scanning, less movement, balanced data and controlled workloads**. Measure before changing keys or capacity.

## Key Concepts

| Area | Control |
|---|---|
| Sort key | Skip and order blocks |
| Distribution | Balance and join locality |
| Compression | Reduce storage and I/O |
| Materialized view | Reuse results |
| WLM or serverless limits | Control work |
| Concurrency scaling | Extra capacity where applicable |

- Automatic choices can be a good start
- Data movement can dominate joins

## Deep Dive

**Find first**

SYS_QUERY_HISTORY and SYS_QUERY_DETAIL (or STL and SVL views on provisioned) give time in queue, compile, execution, spill, rows. Sort by total time per query pattern and not by single worst query. 10,000 queries of 3 seconds are 8 hours and one query of 20 minutes is 20 minutes.

**The five causes**

Scan too much: sort key, columns, predicates with functions. Movement: distribution. Skew: one slice 10 times others. Disk spill: memory per query, too wide intermediate. Waiting: queue or locks. Each has a measure: blocks read, DS_ labels, max against avg per slice, is_diskbased, queue time. A classification like this shows competence.

**Skew numbers**

With 16 slices and 160 million rows, 10 million each is ideal. If one slice has 80 million (null customer), the query takes eight times the ideal. SVV_TABLE_INFO skew_rows shows the ratio. Treat null keys: generate a different value, or EVEN distribution.

**Statistics**

Stale statistics cause wrong join order. Auto analyze helps, but after a large load in the same transaction run ANALYZE. svv_table_info stats_off above 10 is a warning.

**Vacuum**

Automatic, in quiet time. Deleted rows still occupy blocks and are read. A table with 60 percent deleted rows reads 2.5 times as many blocks. Deep copy (create, insert, rename) is often quicker than vacuum for heavily changed tables. TRUNCATE instead of DELETE without condition, and remember that TRUNCATE commits in Redshift.

**Compression**

ENCODE AUTO, AZ64 for numbers and dates, ZSTD for text. The leading sort key column often RAW, so that skipping is efficient.

**Workload management**

Automatic WLM with priorities, query monitoring rules (abort over 10 minutes for analysts, log above 1 TB scanned), short query acceleration, concurrency scaling with one free hour per day accrued for provisioned clusters. Separate warehouse through data sharing when isolation must be real.

**Materialized views**

Auto refresh, incremental for many queries, automatic rewriting, and AutoMV created by the system. Streaming ingestion from Kinesis and MSK creates a materialized view over the stream, with low latency and no S3 step.

**Cost levers**

Pause or use serverless for development, reserved nodes for the base, RPU limit for serverless, Spectrum scanned bytes by Parquet and partitions, snapshots retention, cross-region copies, unload cold data to S3. Serverless bills while any query runs with a 60-second minimum: a monitoring query every minute keeps it active day and night. A wonderful trap. The example shows it.

**Concurrency with locks**

Long transactions hold versions and block DDL. svv_transactions shows. Do not mix heavy DDL with loading.

**A keep-alive query costs all day**

```python
rpu, price = 8, 0.36
full_day = rpu * price * 24
real_use_hours = 2
print(round(full_day, 2), round(rpu * price * real_use_hours, 2))
```

**Output:** 69.12 5.76. Illustrative daily cost with a check every minute, and with two hours of real use.

**Skew and deleted rows**

```python
slices = [10] * 15 + [80]
ideal = sum(slices) / len(slices)
deleted_share = 0.6
print(round(max(slices) / ideal, 1), round(1 / (1 - deleted_share), 1))
```

**Output:** 5.6 2.5. The slowest slice against the average, and how much more is read with 60 percent deleted rows.

## AWS and GCP

| Need | AWS Redshift | GCP BigQuery |
|---|---|---|
| Layout | Sort and distribution | Partitioning and clustering |
| Workload control | WLM, serverless controls | Reservations and query limits |
| Query history | System views | Jobs views |

## Examples

**Python: measure distribution skew**

```python
rows = [100, 110, 90, 700]
print(round(max(rows) / (sum(rows) / len(rows)), 2))
```

**Output:** 2.8

**Python: choose join movement (illustrative)**

```python
large_gb, small_gb, nodes = 1000, 0.2, 8
broadcast, redistribute = small_gb * nodes, large_gb + small_gb
print(broadcast, redistribute, "broadcast" if broadcast < redistribute else "redistribute")
```

**Output:** 1.6 1000.2 broadcast

**SQL: compare daily work**

```sql
CREATE TABLE jobs AS SELECT * FROM (VALUES ('report', 30, 20), ('dashboard', 2, 500), ('backfill', 600, 1)) AS t(name, seconds_each, runs);
SELECT name, seconds_each * runs AS total_seconds FROM jobs ORDER BY total_seconds DESC;
```

**Result:** dashboard 1000, report 600, backfill 600. Order of the last two may vary.

**Redshift: inspect a plan**

```text
EXPLAIN
SELECT customer_id, SUM(total)
FROM analytics.orders
WHERE order_date >= '2026-01-01'
GROUP BY customer_id;
```

## Common Pitfalls

- Adding capacity before fixing heavy scans
- Choosing a skewed distribution key
- Ignoring frequent small queries

## Interview Questions

**1. Sort key or distribution key?**

Sort affects data order and skipping. Distribution affects node placement and joins.

**2. How do you find skew?**

Compare node or slice data and work.

**3. How do you reduce cost?**

Tune major work, choose suitable compute, limit use and attribute cost.

## Interview Answers in Depth

**A Redshift query became slow. What do you do?**

**Strong answer:** Compare to history: queue, compile, execution. In detail: rows per step, movement, skew, spill, blocks read. Check statistics, vacuum, plan changes, data volume, locks, concurrent jobs. Fix the cause, verify the result is identical.

**Trap:** resizing first.

**BI users wait while ETL is running. What can you do?**

**Strong answer:** Priorities and short query acceleration, concurrency scaling, ETL schedule and smaller transactions, materialized views, and finally separate warehouses with data sharing. I measure p95 queue time.

**How do you cut Redshift cost by a third?**

**Strong answer:** Use profile by hour, right size or serverless, reservations for the base, remove unused tables and jobs, move cold data to S3, fix the top queries, stop keep-alive queries, limit exploration.

**Follow-up: how do you show it?** Cost per month and per business unit before and after, with performance unchanged.

## Links

- MPP and Columnar Execution
- Reducing Warehouse and Compute Costs
