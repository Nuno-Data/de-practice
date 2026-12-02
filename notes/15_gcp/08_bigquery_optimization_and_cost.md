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

## Links

- Partitioning and Clustering
- Query Optimization Checklist
