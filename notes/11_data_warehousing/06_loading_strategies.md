# Loading Strategies

## Summary

Choose a load from **source change behavior, volume, freshness and recovery**. Use staged bulk loads and publish only checked data.

## Key Concepts

| Strategy | Use |
|---|---|
| Full replacement | Small or fully rebuilt data |
| Append | Immutable events |
| Upsert | Changing records |
| Partition replacement | Rebuilt date ranges |
| Micro-batch | Frequent small loads |
| Streaming | Low-latency events |

- Load into staging, validate, then publish
- Track file, batch or source position
- Avoid many single-row inserts

## AWS and GCP

| Load | AWS Redshift | GCP BigQuery |
|---|---|---|
| Files | COPY | Load jobs or LOAD DATA |
| Streaming | Streaming ingestion | Storage Write API |
| Upsert | MERGE | MERGE |
| Managed replication | Zero-ETL for supported sources | Datastream |

## Examples

**SQL: staged upsert**

```sql
CREATE TABLE target (id INTEGER PRIMARY KEY, city VARCHAR, version INTEGER);
CREATE TABLE staged (id INTEGER, city VARCHAR, version INTEGER);
INSERT INTO target VALUES (1, 'Porto', 1);
INSERT INTO staged VALUES (1, 'Lisbon', 2), (2, 'Faro', 1), (2, 'Braga', 2);
INSERT INTO target
SELECT * FROM staged
QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY version DESC) = 1
ON CONFLICT (id) DO UPDATE SET city = excluded.city, version = excluded.version
WHERE excluded.version > target.version;
SELECT * FROM target ORDER BY id;
```

**Result:** 1 Lisbon, 2 Braga

**SQL: replace one date atomically**

```sql
CREATE TABLE daily_sales (day DATE, store_id INTEGER, total INTEGER);
INSERT INTO daily_sales VALUES (DATE '2026-01-01', 1, 10), (DATE '2026-01-02', 1, 99);
BEGIN;
DELETE FROM daily_sales WHERE day = DATE '2026-01-02';
INSERT INTO daily_sales VALUES (DATE '2026-01-02', 1, 20);
COMMIT;
SELECT SUM(total) FROM daily_sales;
```

**Result:** 30

**SQL: MERGE**

```sql
CREATE TABLE customers (id INTEGER, city VARCHAR);
CREATE TABLE changes (id INTEGER, city VARCHAR, op VARCHAR);
INSERT INTO customers VALUES (1, 'Porto'), (2, 'Faro');
INSERT INTO changes VALUES (1, 'Lisbon', 'U'), (2, NULL, 'D'), (3, 'Braga', 'I');
MERGE INTO customers AS t USING changes AS s ON t.id = s.id
WHEN MATCHED AND s.op = 'D' THEN DELETE
WHEN MATCHED THEN UPDATE SET city = s.city
WHEN NOT MATCHED THEN INSERT (id, city) VALUES (s.id, s.city);
SELECT * FROM customers ORDER BY id;
```

**Result:** 1 Lisbon, 3 Braga

**Snowflake: load staged files**

```text
COPY INTO staging.orders
FROM @orders_stage
FILE_FORMAT = (TYPE = PARQUET)
MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE
ON_ERROR = ABORT_STATEMENT;
```

## Common Pitfalls

- Loading directly into published tables
- Running MERGE with duplicate source keys
- Creating many tiny files
- Saving progress before publishing

## Interview Questions

**1. Why use staging?**

To validate, deduplicate and recover before publishing.

**2. Append or merge?**

Append suits immutable events. Merge suits changing keyed records.

**3. How do you avoid duplicate file loads?**

Track file versions and make the target operation idempotent.

## Links

- Full vs Incremental Loads
- MERGE and Upserts
