# Design: Lakehouse on the Cloud

## Summary

Prompt: **build a cloud lakehouse for raw, curated and serving data used by SQL analysts, data scientists and several engines**. The design uses object storage with an open table format, a catalog with fine-grained access control, medallion layers, and engines chosen per workload.

## Key Concepts

| Layer | Choice | Notes |
|---|---|---|
| Storage | S3, Cloud Storage, ADLS | Cheap, durable, separate from compute |
| Table format | Iceberg or Delta | ACID, schema evolution, time travel |
| Catalog | Glue, Unity Catalog, Polaris, BigLake metastore | One source of table metadata and permissions |
| Bronze | Raw data as received | Append only, replayable |
| Silver | Cleaned, deduplicated, conformed | Quality checks |
| Gold | Business marts and features | Consumer-facing |
| Engines | Spark, Trino, warehouse SQL, DuckDB | Same tables, many engines |
| Maintenance | Compaction, snapshot expiry, clustering | Scheduled jobs |

**Design points**

- Partition by date plus clustering or sort for common filters
- Compaction to avoid small files from streaming
- Governance in the catalog: row and column rules, lineage
- Multi-engine writes need a catalog with proper commit coordination

## Deep Dive

**A model answer**

Requirements: a company wants one platform for raw data from many sources (200 TB today, growing 50 TB a year), SQL analytics for 300 analysts, data science with Python and Spark, some streaming data, strict access control on customer data, and freedom to use several engines.

**Storage and format**

Object storage in one primary region with versioning and lifecycle rules. Apache Iceberg (or Delta) tables for everything beyond the landing area, because they give atomic commits, schema evolution, partition evolution, time travel and multi-engine support. One file format underneath: Parquet with sensible file sizes (128 MB to 1 GB).

**Catalog and governance**

A single catalog is the control point: Unity Catalog, Glue with Lake Formation, Apache Polaris, BigLake metastore. It stores table metadata, coordinates commits from multiple engines, and enforces permissions on catalogs, schemas, tables, rows and columns with tags. Engines must access data through the catalog's credentials (credential vending) rather than broad bucket permissions, otherwise access rules are bypassed.

**Layers**

Bronze: raw data as received, append-only, including CDC change records and streaming events. Silver: cleaned, typed, deduplicated, conformed keys, with data quality checks. Gold: business-level marts, aggregates and feature tables. Each layer has owners, SLAs and retention. Some teams skip silver for simple sources; keep it where cleaning is shared.

**Ingestion and processing**

Batch loads and CDC with Spark or managed connectors, streaming with Spark Structured Streaming or Flink writing Iceberg tables in micro-batches. Transformations in Spark for heavy work and SQL engines (with dbt) for modeling. Orchestration with Airflow or Dagster, triggered by table updates.

**Engines per workload**

Analysts use a SQL engine (warehouse with Iceberg support, Trino, Athena, Databricks SQL) with workload isolation; data scientists use Spark and notebooks; light exploration with DuckDB on extracts. All read the same tables.

**Table maintenance**

Compaction of small files, rewriting with sort orders or clustering for common filters, expiring old snapshots, deleting orphan files, and updating statistics. Schedule them per table based on write patterns; streaming tables need frequent compaction.

**Performance**

Partition by date for large append tables, avoid high-cardinality partitions, use clustering or sort orders on frequent filter columns, and keep metadata small. Materialize gold aggregates for dashboards.

**Cost and operations**

Separate compute per workload with auto-scaling and auto-suspend; storage lifecycle to cheaper tiers for old bronze data; tag everything for cost attribution; infrastructure as code for catalogs, permissions and jobs.

**Risks to mention**

Multi-engine writes with incompatible catalog support, governance gaps when users access storage directly, and operational load of maintenance. Mitigate with a clear "write engines" policy and managed table services.

**Snapshot expiry keeps storage in check**

```python
snapshots_per_day, days_kept, mb_rewritten_per_snapshot = 96, 7, 300
retained_gb = snapshots_per_day * days_kept * mb_rewritten_per_snapshot / 1024
never_expired_tb_year = snapshots_per_day * 365 * mb_rewritten_per_snapshot / 1024 / 1024
print(round(retained_gb), round(never_expired_tb_year, 1))
```

**Output:** 197 10.0. With 7 days of snapshots about 197 GB of old files are kept; without expiry, about 10 TB of unreachable history accumulates per year for one busy table.

**Partition pruning on date**

```sql
CREATE TABLE events AS SELECT DATE '2026-01-01' + INTERVAL (i % 365) DAY AS event_date, i AS id FROM range(365000) t(i);
SELECT COUNT(DISTINCT event_date) AS partitions_total, COUNT(DISTINCT event_date) FILTER (WHERE event_date BETWEEN DATE '2026-12-01' AND DATE '2026-12-07') AS partitions_read FROM events;
```

**Result:** 365 partitions in total, 7 read for a one-week query: about 2 percent of the data is scanned.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Storage and tables | S3, S3 Tables (Iceberg) | Cloud Storage, BigLake Iceberg tables |
| Catalog | Glue Data Catalog, Lake Formation | BigLake metastore, Knowledge Catalog |
| Engines | Athena, EMR, Redshift | BigQuery, Managed Spark |

## Examples

**Python: small files after streaming and compaction**

```python
import math

files_per_hour, avg_mb = 120, 4
daily_files = files_per_hour * 24
target_mb = 256
after = math.ceil(daily_files * avg_mb / target_mb)
print(daily_files, after)
```

**Output:** 2880 45. Compacting a day of streaming output reduces 2,880 tiny files to 45 files of about 256 MB.

**SQL: time travel style query on snapshots**

```sql
CREATE TABLE snapshots AS SELECT * FROM (VALUES (1, TIMESTAMP '2026-12-03 23:00', 1000), (2, TIMESTAMP '2026-12-04 01:00', 1250), (3, TIMESTAMP '2026-12-04 02:00', 900)) AS t(snapshot_id, committed_at, row_count);
SELECT snapshot_id, row_count FROM snapshots WHERE committed_at <= TIMESTAMP '2026-12-04 01:30' ORDER BY committed_at DESC LIMIT 1;
```

**Result:** snapshot 2 with 1250 rows: what the table looked like before the bad load at 02:00.

## Common Pitfalls

- Several engines writing to the same tables without a shared catalog
- Never expiring snapshots, so storage grows forever
- Too many partitions on high-cardinality columns
- Permissions on buckets instead of on tables

## Interview Questions

**1. Why an open table format?**

ACID commits, schema evolution, time travel and multi-engine access on cheap storage.

**2. What maintenance does a lakehouse need?**

Compaction, snapshot and orphan file cleanup, clustering, statistics.

**3. How do you govern access?**

In the catalog: table, row and column permissions, tags and lineage, not bucket policies alone.

## Interview Answers in Depth

**Design a lakehouse for analytics and data science.**

**Strong answer:** Object storage with Iceberg tables, one governed catalog with fine-grained permissions and credential vending, bronze, silver and gold layers with owners and quality checks, Spark and streaming for ingestion and heavy processing, SQL engines with dbt for modeling, separate compute per workload, and scheduled maintenance: compaction, clustering, snapshot expiry and orphan cleanup.

**Follow-up: why not just a warehouse?** Open formats for multiple engines and ML, lower storage cost for huge raw data; many companies still add a warehouse for BI.

**How do you stop users bypassing the catalog permissions?**

**Strong answer:** No direct bucket access for users; engines get short-lived credentials from the catalog for permitted tables only.

**What goes wrong in lakehouses without maintenance?**

**Strong answer:** Small files slow queries, snapshots and orphan files grow storage, and statistics become stale.

**Trap:** partitioning by a high-cardinality column like user ID.

## Links

- Zones and Medallion Architecture
- Open Table Formats Overview
