# BigQuery Optimization and Cost

## Summary

Optimize BigQuery by **reading less, moving less and controlling capacity**. Measure bytes, slots, queue time and correctness.

## Key Concepts

| Control | Purpose |
|---|---|
| Partitioning | Prune data |
| Clustering | Skip related blocks |
| Column selection | Read fewer columns |
| Materialization | Reuse expensive results |
| Maximum bytes billed | Reject oversized queries |
| Reservation | Allocate capacity |

- The on-demand rate and free allowance checked for these notes were USD 6.25 per TiB after the first 1 TiB each month
- Prices can change and differ by location or agreement
- Dry runs estimate work without running the query

## Deep Dive

**Know which model you pay**

On demand: bytes processed per query, from the columns and partitions referenced. Capacity (editions): slots over time, with baseline and autoscaling in steps, billed per second with a one-minute minimum. Optimizing for bytes does not save money in capacity and optimizing slot time does not in on demand. Ask first which model. That is the answer interviewers hope for.

**What counts as bytes**

Columns referenced anywhere, in partitions not pruned. LIMIT does not reduce on unclustered tables. SELECT * on 2 TB is 2 TB. Minimum 10 MB per table referenced. Cached results are free. Dry run shows an upper estimate, and for clustered tables the real value may be lower.

**Partitioning rules**

Time or integer range, up to 10,000 partitions. A filter must be usable before execution: a constant or parameter is good. WHERE day = (SELECT MAX(day) FROM other) may not prune. Use a script variable: DECLARE d DEFAULT (SELECT ...), then use d. That trick solves real bills. require_partition_filter protects large tables.

**Clustering rules**

Up to four columns, order matters, automatic reclustering at no charge. Good with high cardinality and filters on the first columns. Effective for tables above about 1 GB or partitions with good size. It also improves joins and aggregations on these columns.

**Reading the execution plan**

For each stage: records read and written, slot time, wait, read, compute, write ratios, average against maximum. Maximum far above average means skew. Records out much more than in means an exploding join. Bytes spilled to disk means memory pressure. Query insights flags slot contention and changes of input size.

**Patterns that save most**

Aggregate before joining. Filter both sides of a join. Replace self-join by window. Use approximate functions for distinct counts. Do not ORDER BY huge results without LIMIT, since the last step is on one worker. Split a repeated CTE into a temporary table, because a CTE referenced three times may run three times. Use QUALIFY for latest row or ARRAY_AGG ... LIMIT 1, which is often lighter in memory.

**Incremental work**

A dashboard reading 1 TB 200 times a day is 200 TB. A daily table of 2 GB built once for 1 TB, then read 200 times, is 1.4 TB. That is 99 percent less. The example does it. This type of calculation convinces managers.

**Materialized views and BI Engine**

Smart tuning can rewrite queries to a materialized view. BI Engine keeps hot data in memory. max_staleness trades freshness for cost.

**Capacity planning**

Find slot use per minute from INFORMATION_SCHEMA.JOBS_TIMELINE. Baseline about the steady need, maximum for peaks. Separate reservations for ETL and BI, with idle sharing between them. Commit for the baseline only.

**Controls**

maximum_bytes_billed per query or default, custom daily quota per user and project, labels on jobs, scheduled query review. Storage: unused tables expire, long-term price automatically after 90 days without modification (a small DML resets that partition), and logical or physical billing choice per dataset.

**Daily table instead of repeated scans**

```python
raw_tb, reads, daily_gb = 1.0, 200, 2
before = raw_tb * reads
after = raw_tb + reads * daily_gb / 1000
print(before, round(after, 1), round(100 * (1 - after / before), 1), round((before - after) * 6.25, 2))
```

**Output:** 200.0 1.4 99.3 1241.25. TB before and after, percent saved, and the daily saving at the illustrative 6.25 per TB.

**Latest row with less memory**

```sql
CREATE OR REPLACE TABLE ev AS SELECT * FROM (VALUES (1, 1, 'a'), (1, 3, 'c'), (2, 2, 'b')) AS t(id, v, val);
SELECT id, ARG_MAX(val, v) AS latest FROM ev GROUP BY id ORDER BY id;
```

**Result:** 1 c, 2 b. In BigQuery the same idea is ARRAY_AGG(val ORDER BY v DESC LIMIT 1)[OFFSET(0)] or MAX_BY.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Scan pricing | Athena | BigQuery on-demand |
| Reserved or provisioned compute | Redshift | BigQuery editions and reservations |
| Query history | Redshift system views | INFORMATION_SCHEMA jobs views |

## Examples

**Python: estimate on-demand cost from the checked example rate**

```python
processed_tib, free_tib, rate = 3, 1, 6.25
print(max(0, processed_tib - free_tib) * rate)
```

**Output:** 12.5 in USD, before other charges and assuming the checked rate applies

**Python: compare partition pruning**

```python
full_days, selected_days, gb_per_day = 365, 7, 10
print(full_days * gb_per_day, selected_days * gb_per_day)
```

**Output:** 3650 70 GB

**SQL: find expensive invented queries**

```sql
CREATE TABLE jobs AS SELECT * FROM (VALUES ('daily', 2.0, 30), ('dashboard', 0.1, 200), ('explore', 5.0, 2)) AS t(name, tib_each, runs);
SELECT name, ROUND(tib_each * runs, 1) AS total_tib FROM jobs ORDER BY total_tib DESC;
```

**Result:** daily 60.0, dashboard 20.0, explore 10.0

**BigQuery: partitioned and clustered table**

```text
CREATE TABLE sales.orders_partitioned
PARTITION BY order_date
CLUSTER BY customer_id
OPTIONS (require_partition_filter = TRUE)
AS SELECT * FROM sales.orders;
```

**Python client: dry run and limit**

```text
from google.cloud import bigquery

client = bigquery.Client()
config = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)
job = client.query("SELECT order_id FROM `project.sales.orders`", job_config=config)
print(job.total_bytes_processed)

limited = bigquery.QueryJobConfig(maximum_bytes_billed=1_000_000_000)
```

## Common Pitfalls

- Assuming LIMIT always reduces bytes read
- Wrapping partition fields in unsuitable expressions
- Buying capacity before fixing expensive queries

## Interview Questions

**1. How do you reduce cost?**

Select columns, prune, cluster, materialize, limit and attribute usage.

**2. Partition or cluster?**

Partition for broad filters and lifecycle, then cluster for selective fields.

**3. How do you stop an accidental scan?**

Use dry runs, maximum bytes billed, policies and review.

## Interview Answers in Depth

**How do you reduce BigQuery cost?**

**Strong answer:** I check the pricing model and find the top queries by bytes or slot time from the jobs view, grouped by a normalized text. Then select columns, partition filters, clustering, summary tables, schedules, duplicates and limits. On capacity, slot usage, baselines and idle sharing. I show the saving after a week.

**Follow-up: does LIMIT help?** Generally not for bytes.

**A partitioned query scans the full table. Why?**

**Strong answer:** Filter on another column, function or cast, dynamic subquery, OR, or a view that hides the partition column. I use the dry run, rewrite with constants or a script variable, and require a filter.

**Trap:** adding clustering to fix it.

**On demand or editions?**

**Strong answer:** Unpredictable and low: on demand with limits. Steady and large: capacity with baseline for constant use and autoscaling. I simulate both with last month's jobs.

## Links

- Partitioning and Clustering
- Query Optimization Checklist
