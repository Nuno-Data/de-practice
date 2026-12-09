# Redshift Fundamentals

## Summary

Redshift is an AWS analytical warehouse. Learn **loading, distribution, sorting, schemas, permissions and workload behavior**.

## Key Concepts

| Feature | Purpose |
|---|---|
| Provisioned cluster | Managed warehouse capacity |
| Serverless | Warehouse without managing clusters |
| COPY | Bulk load |
| SUPER | Semi-structured data |
| Data sharing | Share live data |
| Spectrum | Query files in S3 |

- Primary and foreign keys are informational, so test integrity
- Redshift supports QUALIFY, MERGE and ROLLUP

## Deep Dive

**What is inside**

A leader node plans and coordinates. Compute nodes are divided into slices, each owning part of the rows. RA3 and newer nodes keep data in Redshift managed storage (S3 behind) with local SSD cache. Serverless hides nodes and measures RPUs. Draw leader, nodes, slices, storage and say that parallelism is per slice.

**Distribution**

KEY: rows with equal key on one slice, joins on it are local. ALL: copy on every node, for small dimensions. EVEN: round robin. AUTO: Redshift starts with ALL for small tables and changes as it grows. Choosing the key of the biggest join with even values. The plan shows DS_DIST_NONE (good), DS_BCAST_INNER (broadcast), DS_DIST_BOTH (worst). If you know these three you can read most plans.

**Sort**

Compound sort keys work by leading column, zone maps skip 1 MB blocks. Interleaved exists but is seldom advised. AUTO chooses from queries. Unsorted rows after loading reduce the effect until automatic vacuum sorts them.

**COPY is the way to load**

Parallel over slices. File count a multiple of slices, similar size (1 MB to 1 GB compressed, Parquet or compressed CSV). One large gzip file uses one slice: 16 slices, 15 idle. Example calculates it. Auto-copy from S3 can watch a path. INSERT row by row is the classic anti-pattern: each is a commit, and commits are serialized.

**Upsert**

MERGE, or staging plus delete plus insert in one transaction. Deleted rows are marked and need vacuum. Serializable isolation by default in older setups: concurrent transactions touching the same tables may fail with error 1023. Snapshot isolation is now available and often default for new databases. Know that error.

**Constraints**

Primary and foreign keys are not enforced but used by the planner. A false unique declaration can give wrong results, as duplicates are assumed impossible. NOT NULL is enforced. Test keys.

**SUPER and semi-structured**

PartiQL navigation, unnest arrays. Type into columns when stable. Numbers in SUPER may lose precision with large values.

**Spectrum and federation**

External schemas over Glue catalog for S3 data, pay per TB scanned (provisioned), federated queries to RDS and Aurora, zero-ETL from several sources. Use Spectrum for cold history, local tables for hot data. A view with no schema binding may union both.

**Data sharing**

Producer and consumer warehouses read the same live data with separate compute. Isolates BI from ETL without copies. Multi-warehouse writes exist too.

**Security**

Roles, row-level security, dynamic masking, IAM authentication, Lake Formation for shared data. COPY with an IAM role, not keys.

**Single-node facts**

Queries compile code on first run, so the first is slower. Result cache on the leader. Know these when benchmarking.

**Files and slices**

```python
import math

def load_minutes(total_gb, files, slices, gb_per_min_per_slice=1):
    per_file = total_gb / files
    rounds = math.ceil(files / slices)
    return rounds * per_file / gb_per_min_per_slice

print(load_minutes(64, 1, 16), load_minutes(64, 16, 16), load_minutes(64, 17, 16) > load_minutes(64, 16, 16))
```

**Output:** 64.0 4.0 True. One file uses one slice, and 17 files need a second round. Simplified: some formats can be split.

**A false key gives a wrong answer**

```sql
CREATE OR REPLACE TABLE d AS SELECT * FROM (VALUES (1, 'A'), (1, 'A')) AS t(id, name);
CREATE OR REPLACE TABLE f AS SELECT * FROM (VALUES (1, 10)) AS t(id, amount);
SELECT SUM(amount) AS with_join FROM f JOIN d USING (id);
SELECT COUNT(*) - COUNT(DISTINCT id) AS duplicate_keys FROM d;
```

**Result:** 20 although sales are 10, and 1 duplicate key that nobody prevented

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Warehouse | Redshift | BigQuery |
| File queries | Spectrum, Athena | External tables |
| Semi-structured | SUPER | JSON, STRUCT, ARRAY |

## Examples

**SQL: aggregate in DuckDB**

```sql
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 'Porto', 50), (2, 'Porto', 30), (3, 'Lisbon', 20)) AS t(id, city, total);
SELECT city, SUM(total) FROM orders GROUP BY city ORDER BY city;
```

**Result:** Lisbon 20, Porto 80

**SQL: test an informational key**

```sql
CREATE TABLE staged AS SELECT * FROM (VALUES (1), (1), (2)) AS t(id);
SELECT id, COUNT(*) FROM staged GROUP BY id HAVING COUNT(*) > 1;
```

**Result:** ID 1 appears twice.

**SQL: keep the latest row**

```sql
CREATE TABLE changes AS SELECT * FROM (VALUES (1, 'Porto', 1), (1, 'Lisbon', 2)) AS t(id, city, version);
SELECT id, city FROM changes QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY version DESC) = 1;
```

**Result:** 1 Lisbon

**Redshift: COPY Parquet**

```text
COPY staging.orders
FROM 's3://example-data/orders/'
IAM_ROLE 'arn:aws:iam::123456789012:role/RedshiftLoad'
FORMAT AS PARQUET;
```

## Common Pitfalls

- Assuming declared keys are enforced
- Loading rows one at a time
- Ignoring distribution and sort behavior

## Interview Questions

**1. Serverless or provisioned?**

Compare workload patterns, controls, capacity and operations.

**2. What does COPY do?**

Loads data in parallel from supported sources.

**3. Are Redshift keys enforced?**

Primary and foreign keys are informational.

## Interview Answers in Depth

**How do you choose distribution and sort keys in Redshift?**

**Strong answer:** I start with AUTO and look at workload. The distribution key is the column of the largest join with many even values. Small dimensions ALL. Sort key is the common range filter, usually the date. I check skew, plan movement and unsorted percentage.

**Follow-up: what does DS_BCAST_INNER mean?** The inner table is sent to all nodes, fine if small, bad if large.

**How do you load 100 million rows daily?**

**Strong answer:** Split compressed files or Parquet, COPY to staging, check, then transaction with MERGE or replace by date, analyze if needed, manifest for exact files, idempotent by batch.

**Trap:** INSERT statements from an application.

**Provisioned or serverless?**

**Strong answer:** Provisioned for steady use with reservations, serverless for variable use and little operation, with a maximum RPU-hours limit. I compare on the real pattern.

## Links

- Loading Strategies
- BigQuery Fundamentals
