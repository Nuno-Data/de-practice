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

## Deep Dive

**Choose from four facts**

Does the source only add, or also change and delete? Can it tell me what changed? How large is the table and its change? How fresh must it be? A 2-million-row table that changes everywhere is simplest as a full load. A 5-billion-row event table with only additions is an append. A 500-million-row order table where 1 percent changes is a merge. Start from these, not from a preferred tool.

**Full load is underrated**

It is stateless, deletes are handled, errors repair themselves next day, and the code is short. If it takes 4 minutes, do it. Protect it: refuse to publish when the new row count is far below the old one. A source that returned an empty result with status 200 has emptied many warehouses.

**Merge, step by step**

Load changes to staging. Reduce to the last version per key, using a sequence and not only a timestamp. Merge, updating only when the incoming version is newer. Apply deletes as a flag or remove. Check that source keys are unique: when two source rows match one target row, some engines raise an error and some give an unpredictable result. Limit the target scan with a partition condition when possible.

**Why merges are expensive**

Columnar blocks are immutable. Updating 1,000 rows spread over 1,000 blocks rewrites 1,000 blocks. Updating 1,000 rows in two recent partitions rewrites little. So the cost depends on where the changes are, not on how many. If old rows change widely, consider appending versions and choosing the latest on read, then compacting nightly.

**Partition replacement**

For daily facts, recompute the day and replace the partition atomically. Running it twice gives the same result, backfill is the same code with other dates, and there is no key to maintain. Late data means replacing several recent days: look at real lateness, for example 99.9 percent within 3 days, and run a monthly correction for the rest.

**Files and parallelism**

Warehouses load files in parallel, so one 50 GB file uses one reader in many formats, while 250 files of 200 MB use many. 500,000 files of 100 KB spend the time opening files. Common guidance is about 100 to 250 MB compressed per file. Parquet keeps types. CSV needs explicit delimiter, quote, encoding and null rules, or it will surprise you.

**Exactly one load per file**

Snowflake remembers files loaded by COPY into a table for 64 days. A plain Redshift COPY does not remember. BigQuery load jobs allow you to supply a job ID, so a retry with the same ID does not load twice. Do not depend on one feature: keep your own log of file, size or hash, and batch, and write it in the same transaction as the data when you can.

**Rejected rows**

Skip bad rows silently and totals are wrong. Stop at the first bad row and one comma blocks the company. The middle: send rejects to a table with reason, allow a small limit, fail above it, and alert. 12 bad of 10 million is an issue to review. 2 million bad is a format change.

**Streaming inserts**

Use them when minutes or less matter. They cost more, make many small pieces that need compaction, and need deduplication. Micro-batches every few minutes satisfy most "real-time" requests. Ask what decision depends on the freshness.

**Schema change during load**

A new column: accept and alert. A missing or retyped column: stop. Map by name, not position, whenever the format allows. A swapped pair of numeric columns loads without any error.

**Order of work**

Land, record, validate, merge, test, publish, then save the watermark. If the watermark is saved before publishing and the job dies, that window is lost forever without an error.

**Protect a full load**

```python
def may_publish(old, new, max_drop=0.10):
    return new > 0 and (old == 0 or new >= old * (1 - max_drop))

print(may_publish(1000, 980), may_publish(1000, 0), may_publish(1000, 600), may_publish(0, 50))
```

**Output:** True False False True

**A merge that ignores old versions and can run twice**

```sql
CREATE OR REPLACE TABLE tgt (id INTEGER, city VARCHAR, seq INTEGER);
INSERT INTO tgt VALUES (1, 'Porto', 5), (2, 'Faro', 2);
CREATE OR REPLACE TABLE src AS SELECT * FROM (VALUES
    (1, 'Old', 4), (2, 'Braga', 3), (2, 'Lagos', 4), (3, 'Evora', 1)
) AS t(id, city, seq);
CREATE OR REPLACE TABLE latest AS SELECT * FROM src
QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY seq DESC) = 1;
MERGE INTO tgt USING latest AS s ON tgt.id = s.id
WHEN MATCHED AND s.seq > tgt.seq THEN UPDATE SET city = s.city, seq = s.seq
WHEN NOT MATCHED THEN INSERT VALUES (s.id, s.city, s.seq);
MERGE INTO tgt USING latest AS s ON tgt.id = s.id
WHEN MATCHED AND s.seq > tgt.seq THEN UPDATE SET city = s.city, seq = s.seq
WHEN NOT MATCHED THEN INSERT VALUES (s.id, s.city, s.seq);
SELECT * FROM tgt ORDER BY id;
```

**Result:** 1 Porto 5, 2 Lagos 4, 3 Evora 1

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

## Interview Answers in Depth

**How would you load a table of 500 million rows where 1 percent changes daily?**

**Strong answer:** I would get changes by CDC or a reliable updated column, land them, reduce to the newest version per key, and merge with a version condition. I would look at where the changes fall, because scattered updates rewrite many blocks. Deletes need CDC or a periodic key comparison. I reconcile counts and sums, and run a full comparison weekly or by range.

**Follow-up: no updated column and no CDC?** Compare hashes per partition, reload recent partitions, or agree a contract with the source.

**How do you make a load safe to run again?**

**Strong answer:** A stable batch identity, replacement of a partition or a merge with keys, a log written with the data, and the watermark saved last. Then I test it by killing it at each step.

**Trap:** append-only inserts with a retry.

**What do you do with bad rows?**

**Strong answer:** Store them with the reason, continue under a limit, stop above it, and tell the source owner. Counts must reconcile: received equals loaded plus rejected plus duplicates.

## Links

- Full vs Incremental Loads
- MERGE and Upserts
