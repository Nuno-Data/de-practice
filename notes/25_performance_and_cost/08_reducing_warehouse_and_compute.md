# Reducing Warehouse and Compute Costs

## Summary

The cheapest work is work not done. Cut cost by **scanning less** (partitioning, clustering, fewer columns), **computing less** (incremental models, pre-aggregation, fewer refreshes), **paying less per unit** (right size, auto-suspend, spot, commitments) and **storing less** (retention, lifecycle). Measure cost per query and per model to find the top spenders.

## Key Concepts

| Lever | Example |
|---|---|
| Scan less | Partition filters required, cluster on filter columns, no SELECT * |
| Incremental models | Process only new partitions instead of full rebuilds |
| Fewer refreshes | Hourly instead of every 5 minutes when nobody looks |
| Pre-aggregate | Summary tables for dashboards |
| Right-size | Smaller warehouse or cluster that still meets the SLA |
| Auto-suspend and auto-stop | Stop idle warehouses and clusters quickly |
| Spot capacity | For fault-tolerant batch jobs |
| Commitments | Savings plans or slot reservations for steady load |
| Storage lifecycle | Move old data to cheaper classes, delete expired data |
| Guardrails | Query cost limits, quotas, timeouts |

**Finding the top spenders**

- Rank queries, users and models by cost or bytes scanned
- The top 10 often account for most of the cost
- Remove unused tables and dashboards

## Deep Dive

**Know your pricing model**

Optimizations depend on how you pay. On BigQuery on-demand, cost follows bytes scanned, so column selection and partition filters matter most. On capacity models (BigQuery editions slots, Snowflake warehouses, Redshift RPUs or nodes, Databricks DBUs), cost follows compute time, so query efficiency, warehouse size, auto-suspend and concurrency matter. Many teams mix both: reservations for steady load and on-demand or autoscaling for peaks.

**Find the top spenders**

Query history tables show who ran what and how much it cost: INFORMATION_SCHEMA.JOBS in BigQuery, ACCOUNT_USAGE views in Snowflake, SYS views in Redshift, system tables in Databricks. Group by query fingerprint, user, dashboard and dbt model. Cost is usually concentrated: a small number of scheduled queries, refreshes or models account for most of the spend, and they are often fixable.

**Scan less**

Require partition filters on large tables, cluster on common filter columns, avoid SELECT * in views and dashboards, and build narrow summary tables for frequently used metrics. Use materialized views or BI caching layers for hot queries.

**Compute less**

Make large dbt models incremental, rebuild full history only on purpose, and remove models nobody uses (check lineage and query logs before deleting). Lower refresh frequency where the business does not need it: a dashboard viewed in the morning does not need a refresh every 5 minutes overnight.

**Pay less per unit**

Right-size warehouses: a bigger warehouse may finish faster and cost the same, but only if the query actually scales. Set short auto-suspend times for warehouses and auto-termination for interactive clusters. Use job clusters instead of all-purpose clusters for scheduled work. Use spot or preemptible workers for fault-tolerant batch jobs, keeping the driver on regular capacity.

**Guardrails**

Maximum bytes billed per query, workgroup scan limits, statement timeouts, resource monitors with credit quotas, and alerts on unusual daily spend stop one bad query or runaway job from costing thousands. Development environments should use small warehouses and sampled data.

**Storage costs**

Storage is usually cheaper than compute but grows forever. Set retention and table expiration for temporary and staging data, lifecycle rules to move old objects to colder classes, and expire old table snapshots and time travel where not needed. Beware of minimum storage durations and retrieval fees on archive classes.

**Refresh frequency and cost**

```python
scan_gb = 40
price_per_tb = 6.0
for minutes in (5, 60, 1440):
    runs = 30 * 24 * 60 // minutes
    print(minutes, round(runs * scan_gb / 1024 * price_per_tb))
```

**Output:** 5 2025 / 60 169 / 1440 7. A 40 GB query costs about 2,000 dollars a month every 5 minutes, 169 hourly and 7 daily, at an illustrative 6 dollars per TB scanned.

**Partition filter saves scanning**

```sql
CREATE TABLE events AS SELECT DATE '2026-01-01' + CAST(i % 365 AS INTEGER) AS day, i AS id FROM range(365000) t(i);
SELECT round(100.0 * count(*) FILTER (WHERE day >= DATE '2026-11-28') / count(*), 1) AS pct_read FROM events;
```

**Result:** 9.3. A query on the last 34 days reads under 10 percent of a partitioned table instead of all of it.

## AWS and GCP

| Lever | AWS | GCP |
|---|---|---|
| Scan less | Athena partitions and Parquet, Redshift sort keys | BigQuery partition filters and clustering |
| Guardrails | Athena workgroup data limits, Redshift query monitoring rules | BigQuery maximum bytes billed, custom quotas |
| Capacity | Redshift Serverless base RPU, reserved nodes | BigQuery editions reservations and autoscaling |
| Storage | S3 lifecycle, Intelligent-Tiering | Cloud Storage lifecycle and Autoclass, table expiration |

## Examples

**SQL: top expensive queries**

```sql
CREATE TABLE jobs AS SELECT * FROM (VALUES ('daily_sales', 120, 0.9), ('ad_hoc_dana', 3, 8.2), ('dashboard_refresh', 2880, 0.05), ('ml_features', 30, 2.0)) AS t(query, runs_month, tb_scanned);
SELECT query, runs_month * tb_scanned AS tb_month FROM jobs ORDER BY tb_month DESC LIMIT 2;
```

**Result:** dashboard_refresh 144.0, daily_sales 108.0. A small query run every 15 minutes costs more than the big daily job.

**Python: auto-suspend savings**

```python
credit_per_hour = 4
busy_hours = 6
print(24 * credit_per_hour, busy_hours * credit_per_hour, 1 - busy_hours / 24)
```

**Output:** 96 24 0.75. A warehouse busy 6 hours a day that never suspends wastes 75 percent of its credits.

**Python: spot savings with retries**

```python
on_demand = 100.0
spot_discount = 0.65
rerun_share = 0.10
spot_cost = on_demand * (1 - spot_discount) * (1 + rerun_share)
print(round(spot_cost, 1))
```

**Output:** 38.5. Even with 10 percent of work rerun after interruptions, spot costs about 39 instead of 100. Illustrative discount.

## Common Pitfalls

- Dashboards refreshing far more often than they are viewed
- Full rebuilds of large tables every run
- Warehouses that never suspend
- Cost cuts that break SLAs without anyone agreeing

## Interview Questions

**1. Your BigQuery bill doubled. What do you do?**

Find the top queries and users in INFORMATION_SCHEMA.JOBS, check partition filters and SELECT *, refresh frequency, and set maximum bytes billed.

**2. When are spot instances a good idea?**

For fault-tolerant, retryable batch work, not for the driver or stateful services.

**3. How do incremental models save money?**

They process only new or changed data instead of the full history.

## Interview Answers in Depth

**Snowflake credits doubled this month. How do you investigate?**

**Strong answer:** Use ACCOUNT_USAGE to break credits down by warehouse, then by query, user and role. Check for warehouses without auto-suspend or upsized recently, new scheduled jobs or dashboards, full refreshes, queries with spills or huge scans, and growth in data volume. Fix the top items, set resource monitors, and add query tags so future cost is attributed.

**Follow-up: one dashboard drives most of it.** Reduce its refresh rate, point it at a pre-aggregated table or materialized view, and use the result cache.

**Trap:** shrinking every warehouse, which can make queries run longer and cost the same or more.

**When would you not optimize cost?**

**Strong answer:** When the saving is smaller than the engineering time, or when it would break an agreed SLA or reliability target. Cost is one requirement among several, so I compare the saving with the risk and effort.

## Links

- Workload Management and Concurrency
- Materialized Views and Caching
- Cloud Cost Basics and FinOps
