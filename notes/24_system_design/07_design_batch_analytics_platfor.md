# Design: Batch Analytics Platform

## Summary

Classic question: **design a platform that loads data from operational databases, SaaS tools and files every day, models it, and serves dashboards**. A strong answer is an ELT design with a raw layer, incremental transformations, data quality gates, orchestration, and a semantic layer for consistent metrics.

## Key Concepts

| Layer | Choice | Notes |
|---|---|---|
| Sources | Postgres, Salesforce, CSV from partners | Batch extracts or CDC, SaaS connectors |
| Ingestion | Managed connectors, custom Python for APIs | Land raw data unchanged with load metadata |
| Raw storage | Object storage or warehouse raw schema | Keep history for reprocessing |
| Transform | dbt in the warehouse | Staging, intermediate, marts, incremental models |
| Quality | dbt tests, freshness checks, contracts | Block publishing on failures |
| Orchestration | Airflow or Dagster | Dependencies, retries, backfills, SLAs |
| Serving | BI tool, semantic layer | Certified metrics, row-level security |

**Key design points**

- Idempotent daily partitions, so reruns and backfills are safe
- Separate raw, staging and marts with clear ownership
- Write-audit-publish: build, test, then expose
- Cost: incremental models, partitioning and clustering, auto-suspend compute

## Deep Dive

**A model answer, step by step**

Requirements: finance and operations dashboards, daily by 07:00, data from an orders Postgres database (50 GB, 2 million new orders per day), a CRM SaaS, and partner CSV files; history of customer changes; PII in customer data; a team of four engineers fluent in SQL and Python. Estimates: a few GB of new data per day, a warehouse problem, not a big data problem.

**Ingestion**

For Postgres, log-based CDC or incremental extracts on an updated timestamp with a lookback window; CDC is better if deletes matter. For the CRM, a managed connector, or a custom Python extractor with pagination, rate limiting and incremental cursors. Partner files land in an object storage bucket; an event or sensor triggers loading, with validation of file names, schemas and duplicates (checksums). All raw data lands unchanged with metadata: source, extracted_at, batch ID, file name.

**Storage layers**

Raw (as received, append-only, long retention), staging (typed, renamed, deduplicated, one model per source table), intermediate (business logic, joins), marts (facts and dimensions for consumers). Dimensional models with SCD type 2 for customers, built with dbt snapshots or MERGE logic.

**Transformation**

dbt in the warehouse: incremental models with partition overwrite, tests (unique, not null, relationships, accepted values, custom business rules), source freshness, contracts on marts, documentation and lineage. CI builds changed models on pull requests with data diffs.

**Orchestration**

Airflow (or Dagster) runs ingestion, then dbt in dependency order, with retries, SLAs and alerts. Data-aware scheduling: marts run when their sources are fresh, not at fixed times only. Backfills by date range with the same code.

**Quality and publishing**

Write-audit-publish: build into staging tables, run tests, then swap. Severity levels: errors block publishing, warnings notify. Reconcile key totals with the source (order counts and revenue per day). Dashboards show a freshness timestamp.

**Serving and semantic layer**

BI connects to marts through a semantic layer, so revenue means the same everywhere. Row-level security for regional managers. Extracts for partners through scheduled exports.

**Security and governance**

PII in a restricted schema; marts use masked or tokenized columns; role-based access; audit logs; data catalog with owners and descriptions.

**Cost**

Partitioned and clustered fact tables, incremental processing, auto-suspend compute, query monitoring for expensive dashboards, materialized aggregates for popular queries.

**Scaling up**

If volume grows tenfold, keep the design; tune partitioning and move heavy transformations to Spark only if the warehouse becomes too slow or costly.

**Lookback window for late updates**

```sql
CREATE TABLE src AS SELECT * FROM (VALUES (1, TIMESTAMP '2026-12-03 23:50', 'paid'), (2, TIMESTAMP '2026-12-04 00:10', 'paid'), (1, TIMESTAMP '2026-12-04 01:00', 'refunded')) AS t(order_id, updated_at, status);
CREATE TABLE tgt AS SELECT * FROM src WHERE updated_at < TIMESTAMP '2026-12-04 00:00';
SET VARIABLE last_run = TIMESTAMP '2026-12-04 00:00';
CREATE TABLE batch AS SELECT * FROM src WHERE updated_at >= getvariable('last_run') - INTERVAL 2 HOUR QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY updated_at DESC) = 1;
DELETE FROM tgt WHERE order_id IN (SELECT order_id FROM batch);
INSERT INTO tgt SELECT * FROM batch;
SELECT order_id, status FROM tgt ORDER BY order_id;
```

**Result:** order 1 refunded, order 2 paid. The overlapping window catches changes that commit late, and deleting by key before inserting keeps reruns idempotent.

**Reconciliation before publishing**

```python
source = {"2026-12-03": (20145, 1_830_220.50)}
mart = {"2026-12-03": (20145, 1_830_220.50)}
ok = all(source[d] == mart.get(d) for d in source)
print("publish" if ok else "hold and alert")
```

**Output:** publish. Counts and revenue match the source, so the swap goes ahead.

## AWS and GCP

| Layer | AWS | GCP |
|---|---|---|
| Ingestion | AppFlow, DMS, Glue | Data Transfer Service, Datastream |
| Warehouse | Redshift | BigQuery |
| Orchestration | MWAA | Managed Service for Apache Airflow |
| BI | QuickSight | Looker, Looker Studio |

## Examples

**Python: daily dependency order**

```python
from graphlib import TopologicalSorter

dag = {"stg_orders": {"raw_orders"}, "stg_customers": {"raw_customers"}, "fct_orders": {"stg_orders", "stg_customers"}, "dashboard_refresh": {"fct_orders"}, "raw_orders": set(), "raw_customers": set()}
order = list(TopologicalSorter(dag).static_order())
print(order[-2:])
```

**Output:** ['fct_orders', 'dashboard_refresh']

**SQL: write-audit-publish**

```sql
CREATE TABLE fct_orders AS SELECT 1 AS id, 10.0 AS amount;
CREATE TABLE fct_orders_staging AS SELECT * FROM (VALUES (1, 10.0), (2, 25.0)) AS t(id, amount);
SELECT COUNT(*) FILTER (WHERE amount < 0 OR id IS NULL) AS bad_rows FROM fct_orders_staging;
CREATE OR REPLACE TABLE fct_orders AS SELECT * FROM fct_orders_staging;
SELECT COUNT(*) FROM fct_orders;
```

**Result:** 0 bad rows, then 2 rows published. Data becomes visible only after the audit passes.

## Common Pitfalls

- Transforming during ingestion, so raw data is lost
- Full reloads of large tables every day
- No freshness monitoring, so dashboards silently show old data
- Metrics defined differently in every dashboard

## Interview Questions

**1. Walk me through your batch design.**

Connectors land raw data, dbt builds staging and marts incrementally, tests gate publishing, Airflow orchestrates with SLAs, BI reads certified marts.

**2. How do you handle a backfill of a year?**

Idempotent partition logic, run in chunks by date, validate counts, and notify consumers.

**3. How do you keep it cheap?**

Incremental models, partitioning, clustering, auto-suspend compute, and monitoring of expensive queries.

## Interview Answers in Depth

**How would you design the daily reporting platform for this company?**

**Strong answer:** Land raw data from CDC, connectors and files with metadata, model it with dbt into staging, intermediate and marts with SCD2 customers, gate publishing with tests and reconciliation, orchestrate with Airflow using data-aware schedules and SLAs, serve through a semantic layer with row-level security, and control cost with incremental, partitioned models.

**Follow-up: a source sends corrected data for last week.** Reprocess those partitions idempotently from raw, rerun downstream models, and tell consumers.

**Why keep raw data if you have the marts?**

**Strong answer:** To rebuild after logic bugs, audit, and support new use cases.

**How do you make sure dashboards are not silently stale?**

**Strong answer:** Freshness checks and SLAs with alerts, and freshness timestamps visible in dashboards.

**Trap:** a design with no answer for late or corrected data.

## Links

- Deployment, CI and Slim CI
- Warehouse Architecture and Layers
