# Athena and Lake Formation

## Summary

Athena queries data in supported sources, especially S3 lakes. Lake Formation governs **table, column, row and cell access where supported**.

## Key Concepts

| Feature | Purpose |
|---|---|
| Workgroup | Separate settings and cost controls |
| CTAS | Create data from a query |
| Partition projection | Calculate supported partitions |
| Iceberg support | Managed open tables |
| LF-Tag | Tag-based data permissions |
| Data location | Governed storage path |

- Compressed columnar data can reduce scanning
- Direct S3 access can bypass intended query controls if not restricted

## Deep Dive

**How Athena bills and what follows**

Per TB scanned, 10 MB minimum per query, or by provisioned capacity (DPUs). So compressing, columnar, partitioned data reduces the bill directly. DDL is free, failed queries are free, cancelled queries pay the scanned part. A dashboard refreshing 20 queries of 50 GB every 5 minutes scans 288 TB a day. Calculate this before connecting BI.

**Layout gains**

CSV 1 TB = 5 (illustrative). Gzip about 1.25. Parquet with 4 of 40 columns 0.1 or less. Partition on one day of 365 again by 365. Multiply rather than choose. The example does.

**Partitions**

Catalog partitions must be registered (MSCK is slow with many). Partition projection calculates them from rules: no catalog calls, good for dates. Error: a wrong range returns no rows and no error. Iceberg tables need neither. For most new tables Iceberg is the answer, with MERGE, UPDATE, time travel and OPTIMIZE.

**CTAS and INSERT**

Up to 100 partitions per statement for Hive-style writes, so loop for more. Bucketing for high-cardinality filters. Output files may be small: use bucketed_by or OPTIMIZE for Iceberg.

**Workgroups**

Separate teams, output location, encryption, maximum scanned per query and per workgroup, result reuse, engine version, tags. Put a 1 TB limit for analysts. Query results accumulate in S3: lifecycle rule.

**Errors to recognize**

HIVE_BAD_DATA: type mismatch between catalog and file. HIVE_PARTITION_SCHEMA_MISMATCH. EXHAUSTED_RESOURCES: too large a join or sort, so filter, reorder, approximate, CTAS in steps. Slow Down from S3: too many small files.

**Lake Formation idea**

Grant SELECT on tables, columns, rows (data filters) to principals. Engines ask Lake Formation for permission and get temporary credentials for the files. IAM then gives only coarse permission to call the services. Replaces hundreds of bucket policies.

**LF-Tags**

Tag databases, tables, columns: domain=sales, sensitivity=pii. Grant by expression. 500 tables and 20 teams: 10,000 direct grants or 20 tag grants. New tables inherit database tags. That calculation is the argument.

**IAMAllowedPrincipals**

A compatibility setting that gives everyone with IAM access to the table. As long as it exists, Lake Formation controls nothing. Remove it per database, after checking. The most frequent misconfiguration.

**Bypass**

A role with direct s3:GetObject on the bucket reads files regardless. Register the location, remove direct S3 access, allow only the Lake Formation role, and test with a user.

**Cross-account**

Share databases and tables through RAM with resource links, or tag-based sharing. Both accounts need settings, and KMS permission again.

**Column security caveat**

Some engines or versions do not support row and cell filters and refuse or bypass. Verify each consumer engine.

**Layout gains multiply**

```python
csv = 5.0
gzip = csv * 0.25
parquet = csv * (4 / 40) * 0.2
parquet_day = parquet / 365
print(csv, gzip, round(parquet, 2), round(parquet_day, 5))
```

**Output:** 5.0 1.25 0.1 0.00027. Illustrative cost per query, before the 10 MB minimum.

**Direct grants or tags**

```python
tables, teams = 500, 20
tag_grants = teams
print(tables * teams, tag_grants, 20 * 12 * 24 * 50 / 1000)
```

**Output:** 10000 20 288.0. The last number is the TB scanned per day by the dashboard described above.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Serverless SQL | Athena | BigQuery |
| Data permissions | Lake Formation | IAM and BigQuery data policies |
| Open tables | S3 Tables, Glue Iceberg | Lakehouse Iceberg |

## Examples

**Python: estimate scan reduction**

```python
csv_gb, parquet_gb, columns_read, total_columns = 100, 25, 3, 10
print(csv_gb, parquet_gb * columns_read / total_columns)
```

**Output:** 100 7.5 GB in an illustrative equal-column case

**SQL: create a columnar result in DuckDB**

```python
import duckdb, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = (Path(folder) / "result.parquet").as_posix()
    with duckdb.connect() as db:
        db.execute(f"COPY (SELECT range AS id, range % 2 AS city FROM range(100)) TO '{path}' (FORMAT parquet)")
        print(db.execute("SELECT COUNT(*) FROM read_parquet(?) WHERE city = 1", [path]).fetchone()[0])
```

**Output:** 50

**Python: tag permission (simulation)**

```python
table_tags = {"domain": "sales", "sensitivity": "internal"}
grant = {"domain": {"sales"}, "sensitivity": {"public", "internal"}}
print(all(table_tags[key] in values for key, values in grant.items()))
```

**Output:** True

**Athena: CTAS**

```text
CREATE TABLE analytics.daily_sales
WITH (format = 'PARQUET', partitioned_by = ARRAY['order_date']) AS
SELECT city, SUM(total) AS revenue, order_date
FROM analytics.orders
GROUP BY city, order_date;
```

## Common Pitfalls

- Querying large raw CSV repeatedly
- Giving broad S3 access alongside restricted tables
- Creating too many partitions

## Interview Questions

**1. How do you reduce Athena scanning?**

Use columnar compressed data, select columns, partition and materialize repeated work.

**2. What does Lake Formation do?**

Manages governed access to supported data lake resources.

**3. Athena or Redshift?**

Athena suits serverless lake queries. Redshift suits warehouse workloads, with overlap to test.

## Interview Answers in Depth

**How do you reduce Athena cost?**

**Strong answer:** Parquet or Iceberg, partitions that match filters, compaction, select columns, summary tables for dashboards, result reuse, workgroup limits, and provisioned capacity if use is steady. I sort queries by scanned bytes from history.

**Trap:** LIMIT.

**Explain Lake Formation.**

**Strong answer:** A permission layer over the Glue catalog and registered S3 locations: database, table, column and row grants, often by tags, with temporary credentials for engines. It works if direct S3 access and the compatibility grants are removed.

**Follow-up: a user still sees all columns. Why?** IAMAllowedPrincipals, direct S3 access, admin rights, or an engine without support.

**A query returns zero rows although data exists.**

**Strong answer:** Partition not registered or projection range wrong, location mismatch, case of paths, filter type, snapshot or row filter. I check the file path and partitions first.

## Links

- Query Engines: Trino, Athena, Spark
- Row and Column-Level Security
