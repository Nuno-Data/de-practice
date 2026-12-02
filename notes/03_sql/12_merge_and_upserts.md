# MERGE and Upserts

## Summary

An **upsert** updates an existing row or inserts a new one. **MERGE** can express several matched and unmatched actions, making it common in warehouse loads.

## Key Concepts

| Platform | Common approach |
|---|---|
| PostgreSQL | INSERT ON CONFLICT or MERGE |
| SQLite | INSERT ON CONFLICT |
| MySQL | INSERT ON DUPLICATE KEY UPDATE |
| SQL Server | UPDATE and INSERT, or MERGE |
| Snowflake, BigQuery, Delta Lake | MERGE |

- Deduplicate source rows to one per target key
- Use a unique key to protect against duplicates
- Compare versions or timestamps to reject stale changes

## Deep Dive

**The real problem is repeatability**

A pipeline will run twice. A task is retried, a file is delivered again, someone reruns a day. If loading means INSERT, a second run doubles the data. An upsert makes the second run harmless, because it describes the state you want: this key should have these values. That property, idempotency, is the reason upserts are everywhere in data engineering.

**Three conditions for a correct upsert**

1. The target key is truly unique
1. The source has at most one row per key
1. There is a rule for which version wins

If the first fails, one source row updates several target rows. If the second fails, the outcome depends on order, or the statement fails. If the third fails, an old message that arrives late overwrites newer data. Checking these three explains most upsert incidents.

**Which version wins**

Last to arrive is the simplest rule and usually the wrong one. Networks and retries reorder messages. Prefer a source version number or a reliable change timestamp, and update only when the incoming version is newer. Beware of timestamps from several machines, whose clocks differ, and of equal timestamps: add a sequence number or a log position as a tie-breaker.

**Deletes are the forgotten third operation**

An upsert never removes anything. If the source deletes a customer, your target keeps them forever. You need a delete event, a deletion flag, or a full comparison. WHEN NOT MATCHED BY SOURCE DELETE is powerful and dangerous: if the source is only today's changes, it deletes everything else. Use it only when the source is complete, and protect it with a sanity check on row counts.

**Concurrency: what MERGE does not promise**

Two sessions can both find that a key is missing and both try to insert it. A unique constraint turns this into an error or conflict you can handle. Without the constraint you get duplicates. Single-statement INSERT ON CONFLICT in PostgreSQL is designed for concurrent inserts. Behavior of MERGE under concurrency differs across databases, and lakehouse tables may reject one of two conflicting commits, so retry logic is required.

**Cost: why merging gets slower every month**

A merge must find matches in the target. If the target is not partitioned or clustered by something in the condition, the engine scans it all, however small the change set. In columnar tables, changing one row means rewriting a whole block or file, or writing a deletion marker that readers must apply later. To control the cost, restrict the target to the affected partitions in the condition, batch changes, skip rows that did not really change, and compact regularly.

The partition restriction has a trap: if a row's partition value changes, the old copy lies outside the restricted range and stays there. Use a partition column that never changes for a key.

**Do not update rows that did not change**

Comparing a hash or the tracked columns avoids useless writes, keeps file rewrites small, and keeps updated_at meaningful. Otherwise downstream incremental models think everything changed every day.

**Alternatives**

| Pattern | Better than MERGE when |
|---|---|
| Replace partition | A whole period is recomputed |
| Append and deduplicate on read | Writes are frequent and reads are few |
| Full rebuild | Data is small |
| Type 2 history | Past versions are needed |

**A merge that resists duplicates, stale data and reruns**

```sql
CREATE TABLE target (id INTEGER PRIMARY KEY, city VARCHAR, version INTEGER);
CREATE TABLE changes AS SELECT * FROM (VALUES (1, 'Porto', 1), (1, 'Lisbon', 3), (1, 'Faro', 2), (2, 'Braga', 1)) AS t(id, city, version);
INSERT INTO target VALUES (1, 'Coimbra', 2);

INSERT INTO target
SELECT * FROM changes QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY version DESC) = 1
ON CONFLICT (id) DO UPDATE SET city = excluded.city, version = excluded.version WHERE excluded.version > target.version;

INSERT INTO target
SELECT * FROM changes QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY version DESC) = 1
ON CONFLICT (id) DO UPDATE SET city = excluded.city, version = excluded.version WHERE excluded.version > target.version;

SELECT * FROM target ORDER BY id;
```

**Result:** 1 Lisbon version 3 and 2 Braga version 1, even after running it twice

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Warehouse upsert | Redshift MERGE | BigQuery MERGE |
| PostgreSQL upsert | RDS or Aurora ON CONFLICT | Cloud SQL or AlloyDB ON CONFLICT |
| Lake upsert | Iceberg with Athena or EMR | Iceberg with Spark |
| Change capture | DMS | Datastream |

Redshift does not allow a WITH clause inside MERGE, so prepare the source in a staging table.

## Examples

**Basic upsert (SQLite and PostgreSQL)**

```sql
CREATE TABLE customers (id INTEGER PRIMARY KEY, city TEXT, updated_at TEXT);
INSERT INTO customers VALUES (1, 'Porto', '2026-01-01');
INSERT INTO customers VALUES (1, 'Lisbon', '2026-02-01')
ON CONFLICT (id) DO UPDATE SET city = excluded.city, updated_at = excluded.updated_at;
SELECT * FROM customers;
```

**Result:** customer 1 is now in Lisbon.

**Ignore stale updates**

```sql
INSERT INTO customers VALUES (1, 'Braga', '2026-01-15')
ON CONFLICT (id) DO UPDATE SET city = excluded.city, updated_at = excluded.updated_at
WHERE excluded.updated_at > customers.updated_at;
SELECT city FROM customers WHERE id = 1;
```

**Result:** Lisbon

**Deduplicate, then upsert**

```sql
CREATE TABLE staged (id INTEGER, city TEXT, updated_at TEXT);
INSERT INTO staged VALUES (2, 'Faro', '2026-01-01'), (2, 'Coimbra', '2026-02-01'), (3, 'Braga', '2026-01-01');
INSERT INTO customers (id, city, updated_at)
SELECT id, city, updated_at FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY id ORDER BY updated_at DESC) AS rn FROM staged
) AS x WHERE rn = 1
ON CONFLICT (id) DO UPDATE SET city = excluded.city, updated_at = excluded.updated_at
WHERE excluded.updated_at > customers.updated_at;
SELECT id, city FROM customers ORDER BY id;
```

**Result:** Lisbon, Coimbra, Braga

**Update and insert in one transaction**

```sql
CREATE TABLE changes (id INTEGER PRIMARY KEY, city TEXT, updated_at TEXT);
INSERT INTO changes VALUES (1, 'Evora', '2026-03-01'), (4, 'Aveiro', '2026-03-01');
BEGIN;
UPDATE customers
SET city = (SELECT city FROM changes WHERE changes.id = customers.id),
    updated_at = (SELECT updated_at FROM changes WHERE changes.id = customers.id)
WHERE EXISTS (SELECT 1 FROM changes WHERE changes.id = customers.id AND changes.updated_at > customers.updated_at);
INSERT INTO customers
SELECT * FROM changes WHERE NOT EXISTS (SELECT 1 FROM customers WHERE customers.id = changes.id);
COMMIT;
SELECT id, city FROM customers ORDER BY id;
```

**Result:** customer 1 is in Evora, and customer 4 is added in Aveiro.

**Warehouse MERGE (Snowflake, BigQuery and Delta style)**

```text
MERGE INTO customers AS t
USING changes AS s
ON t.id = s.id
WHEN MATCHED AND s.updated_at > t.updated_at THEN
    UPDATE SET city = s.city, updated_at = s.updated_at
WHEN NOT MATCHED THEN
    INSERT (id, city, updated_at) VALUES (s.id, s.city, s.updated_at);
```

Check your platform's documentation for exact syntax and concurrency behavior.

## Common Pitfalls

- Having several source rows for one target key
- Matching on a non-unique key
- Letting late data overwrite newer data
- Treating missing source rows as deletes in an incremental load

## Interview Questions

**1. What is an upsert?**

Insert a new key or update an existing one.

**2. How do you make a load idempotent?**

Use stable keys, deterministic deduplication and repeatable changes.

**3. Why can MERGE fail with duplicates?**

Several source rows may try to change the same target row.

## Interview Answers in Depth

**How do you make a load idempotent?**

**Strong answer:** I define a stable business key, deduplicate the batch deterministically to one row per key, and upsert only when the incoming version is newer. Alternatively I replace a whole partition in one transaction. I record the batch after the data is committed, ideally in the same transaction. Then I prove it by running the load twice and comparing counts and totals.

**Follow-up: what about side effects such as emails?** They need their own idempotency key or an outbox, because the database cannot undo them.

**MERGE fails with "multiple source rows matched". What do you do?**

**Strong answer:** The source has duplicates for a target key. I find them, decide whether they are errors or versions, and keep one with ROW_NUMBER and a deterministic order. I add a uniqueness test before the merge. I do not hide it with DISTINCT, because the rows may differ.

**Your daily MERGE takes longer every week although the changes are small. Why?**

**Strong answer:** It probably scans or rewrites more of the growing target. I check the plan and files, partition or cluster by a stable column, add it to the merge condition so the engine can prune, skip unchanged rows, and compact small files. If whole days are recomputed, I switch to partition replacement.

**Trap:** only increasing the compute size.

## Links

- Slowly Changing Dimensions
- Idempotency and Reprocessing
