# Databricks SQL

## Summary

Databricks SQL provides SQL warehouses, queries, dashboards and BI access over governed data. Design **stable models and limits** before adding dashboards.

## Key Concepts

| Item | Purpose |
|---|---|
| SQL warehouse | Query compute |
| Saved query | Reusable SQL |
| Dashboard | Present results |
| Alert | Notify on a condition |
| Materialized view | Maintained result |

- Control warehouse size, scaling and stop time
- Free Edition has one 2X-Small SQL warehouse

## Deep Dive

**What it is for**

SQL analysts, dashboards and BI tools on lakehouse tables, with compute tuned for concurrency. Photon runs queries, result and disk caches help, and autoscaling adds clusters for more users. It competes with warehouses. Compare honestly by testing your dashboards.

**Warehouse types**

Classic, pro and serverless. Serverless starts within seconds, so it can stop after a few minutes. Classic and pro need minutes, so teams leave them running. For BI with gaps serverless often costs less in spite of a higher price per unit. Calculate: 10 hours always on against 3 hours real use.

**Size or scaling**

Size (2X-Small to 4X-Large) speeds one heavy query. Number of clusters (min to max) supports more simultaneous queries. Roughly, one cluster handles about ten concurrent queries before queueing. If the queue time is high, add clusters. If a single query spills or is long, increase the size. The same rule as elsewhere, and interviewers check that you know it.

**Finding the slow query**

Query history shows duration split into waiting, optimizing, executing and fetching. Query profile shows operators, rows, time, spill, files pruned and read. First number: files read against pruned. Second: rows out of join against in. Third: spill. A long fetch time means a dashboard asked for 2 million rows.

**Design for BI**

Gold tables with daily grain, star schema, integer keys, statistics, clustering by date and main filter. Declared primary and foreign keys, even if informational, help the optimizer remove joins and BI tools find relations. Do not point BI at bronze.

**Import or direct query**

Import copies into the BI tool: fast, stale, limited size. Direct: current, every click is a query and pays. Mixed models exist. Decide per table by size and freshness.

**Materialized views and streaming tables in SQL**

CREATE MATERIALIZED VIEW with a schedule, refreshed by serverless pipelines, incremental if possible. Check in the event log whether a refresh was incremental or full, as the cost differs enormously.

**Metric views**

Define measures and dimensions once in Unity Catalog, and query with MEASURE(). AI assistants and dashboards then share a definition. Compare to the dbt semantic layer. The important thing is one owner of the definition.

**Caching layers**

Result cache: same query, same data, immediate. Disk cache: Parquet data on SSD of the warehouse, lost on stop. A dashboard that has now() in SQL never hits the result cache.

**Limits and cost**

Statement timeout, warehouse per group, tags, budgets, alerts. Queries from a schedule every minute for a dashboard that nobody opens are typical waste. Query history by dashboard shows it.

**Genie and natural language**

Business users ask in words, with SQL generated over selected tables. Quality depends on descriptions, metrics, example questions and small scope. Treat answers as assisted analysis with visible SQL.

**Always on or serverless**

```python
def daily(units_per_hour, price, hours):
    return round(units_per_hour * price * hours, 2)

print(daily(12, 0.55, 10), daily(12, 0.70, 3.5))
```

**Output:** 66.0 29.4. An illustrative pro warehouse for 10 hours, and a dearer serverless price for the 3.5 hours used.

**Where did the time go?**

```sql
CREATE OR REPLACE TABLE q AS SELECT * FROM (VALUES ('a', 40, 3, 1), ('b', 1, 55, 1), ('c', 1, 4, 60)) AS t(query, wait_s, exec_s, fetch_s);
SELECT query, CASE GREATEST(wait_s, exec_s, fetch_s) WHEN wait_s THEN 'add clusters' WHEN exec_s THEN 'tune or larger size' ELSE 'return fewer rows' END AS action
FROM q ORDER BY query;
```

**Result:** a add clusters, b tune or larger size, c return fewer rows

## AWS and GCP

| Alternative | AWS | GCP |
|---|---|---|
| Warehouse SQL | Redshift | BigQuery |
| Serverless lake SQL | Athena | BigQuery |
| BI | AWS Quick Sight | Looker |

## Examples

**SQL: business metric in DuckDB**

```sql
CREATE TABLE orders AS SELECT * FROM (VALUES
    (DATE '2026-01-01', 'paid', 50), (DATE '2026-01-01', 'cancelled', 20), (DATE '2026-01-02', 'paid', 70)
) AS t(day, status, total);
CREATE VIEW daily_revenue AS SELECT day, SUM(CASE WHEN status = 'paid' THEN total ELSE 0 END) AS revenue FROM orders GROUP BY day;
SELECT revenue FROM daily_revenue ORDER BY day;
```

**Result:** 50, then 70

**SQL: top row per group**

```sql
CREATE TABLE sales AS SELECT * FROM (VALUES ('Porto', 'Book', 50), ('Porto', 'Pen', 20), ('Lisbon', 'Book', 30)) AS t(city, product, amount);
SELECT city, product FROM sales
QUALIFY ROW_NUMBER() OVER (PARTITION BY city ORDER BY amount DESC, product) = 1
ORDER BY city;
```

**Result:** Book for Lisbon and Porto

**SQL: alert condition**

```sql
SELECT COUNT(*) AS invalid_days FROM daily_revenue WHERE revenue < 0;
```

**Result:** 0. An alert could trigger when this exceeds zero.

**Databricks SQL: read files for exploration**

```text
SELECT * FROM read_files('/Volumes/main/raw/orders/', format => 'json') LIMIT 20;
```

## Common Pitfalls

- Building dashboards on raw tables
- Leaving warehouses running
- Giving every dashboard a different metric definition

## Interview Questions

**1. What is a SQL warehouse?**

Compute for SQL analytics.

**2. How do you control cost?**

Choose size, scaling, stop time, query limits and efficient tables.

**3. Where should metrics be defined?**

In shared governed models or a semantic layer.

## Interview Answers in Depth

**Dashboards on Databricks SQL are slow. What do you do?**

**Strong answer:** Query history first: waiting, executing or fetching. Waiting: more clusters or isolate. Executing: profile for pruning, joins, spill, then gold model, clustering, materialized views. Fetching: aggregate and limit rows. I confirm with p95 over a week.

**Trap:** raising the size for a queue.

**Serverless or pro SQL warehouse?**

**Strong answer:** I compare actual use hours, start delay, network needs and price. With gaps in use serverless generally wins, with constant load the difference may reverse. I measure for two weeks.

**Is Databricks SQL a replacement for a data warehouse?**

**Strong answer:** For many workloads yes, above all if the data is already there. I would test concurrency, latency, governance, BI compatibility and cost with real queries, and consider multi-table transaction needs.

**Follow-up: what would convince you not to?** Very high concurrency at sub-second latency, or a working warehouse without a problem to solve.

## Links

- Semantic Layer and Metrics
- Window Functions
