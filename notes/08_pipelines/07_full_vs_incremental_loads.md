# Full vs Incremental Loads

## Summary

A **full load** rebuilds the target. An **incremental load** processes changes. Incremental loads save work but need careful state, updates and deletes.

## Key Concepts

| Method | Good for | Main risk |
|---|---|---|
| Full replace | Small data and easy rebuild | Cost and partial replacement |
| Append | Immutable events | Duplicates |
| Upsert | Changing keyed data | Late or stale updates |
| Partition replace | Recomputed time ranges | Missing data in the partition |
| Snapshot compare | Sources without change tracking | Compute cost |

- A high-water mark can miss equal timestamps and late changes
- Use overlap, tie-breakers and deduplication

## Deep Dive

**Two philosophies of truth**

A full load says: the source is the truth now, copy it. An incremental load says: the target plus the changes equals the truth. The first can only be wrong for one run. The second can be wrong for ever, because each run builds on the last. That is the real difference, and it should make you careful.

**The strengths of the full load**

It needs no state, includes late changes and deletes, and repairs anything. Its logic is simple to test. It fails when the data is too large for the time window, too expensive to read, too heavy for the source, or when you must keep history the source has overwritten. Note the last one: a full load that replaces a table destroys the previous state. If history matters, keep snapshots.

**How can you know what changed?**

| Signal | Misses | Notes |
|---|---|---|
| Increasing ID | Updates and deletes | Good for append-only events |
| updated_at | Deletes, and changes that skip the column | Verify it |
| Change log, CDC | Little | More operations |
| Row hash comparison | Nothing, if the snapshot is complete | Reads everything |
| Partition date | Late changes to older partitions | Needs look-back |

There is no perfect one. Choose by what the source guarantees, and compensate for what it misses.

**Watermarks in detail**

Using strictly greater than the last maximum loses rows with the same timestamp that were not visible earlier. Using greater or equal repeats them, which is fine if the load is an upsert. Overlap covers late commits. The size of the overlap comes from measurement: how late do changes become visible, at the 99.9th percentile? Then add a margin, and reconcile for the rest.

Take the watermark from the data you actually loaded or from a fixed upper bound chosen before the query. Using the current time at the end of the run skips everything that arrived during the run.

**Deletes**

If the source deletes physically and you load by updated_at, deleted rows stay in your target and inflate every report. Options: soft-delete flags, CDC, a periodic comparison of complete key lists, or replacing whole partitions. When comparing keys, protect yourself: if the source list is suspiciously small, stop. A failed extraction that returns 1,000 of 1,000,000 keys would otherwise delete nearly everything.

**Partition replacement: the sweet spot**

Recompute the last N days and replace them. Late data within N days is included, deletes in those days disappear, and reruns are safe. It is simple and robust. Choose N from lateness. Anything older needs a separate correction process. Make sure the source can still provide the complete data for those days, or you will replace good data with partial data.

**Incremental aggregates**

Adding today's count to yesterday's total is fast and fragile. A corrected record from last week changes nothing. Recompute affected groups instead: find which days or customers had changes, rebuild those completely, and replace them.

**Joins make incremental logic harder**

If a fact is joined to customers, a change in a customer affects old facts even though the facts did not change. Filtering only on the fact's timestamp misses it. Either detect changes on both sides, accept values as of load time, or rebuild. This is the most common hidden bug in incremental models.

**Drift detection**

Each week, compare keys, totals per month and a sample of hashes with the source, or rebuild into a shadow table and compare. If drift is found, rebuild from raw, and fix the cause. If you cannot rebuild, you have discovered a larger problem.

**A safe default design**

Incremental with overlap and upsert for daily speed, replacement of recent partitions, a monthly full comparison, and a documented full-refresh procedure that has been tested.

**The change on the other side of a join**

```sql
CREATE TABLE facts AS SELECT * FROM (VALUES (1, 7, 1), (2, 7, 5)) AS t(order_id, customer_id, updated_at);
CREATE TABLE customers AS SELECT * FROM (VALUES (7, 'Lisbon', 9)) AS t(customer_id, city, updated_at);

SELECT COUNT(*) AS found_by_fact_only FROM facts WHERE updated_at > 8;

SELECT COUNT(*) AS found_by_both FROM facts AS f JOIN customers AS c USING (customer_id) WHERE f.updated_at > 8 OR c.updated_at > 8;
```

**Result:** 0, then 2. The customer moved, so both old orders need an update.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Upsert | Redshift MERGE | BigQuery MERGE |
| Replace files | Iceberg table operations | Iceberg table operations |
| Incremental transforms | dbt on Redshift, Glue bookmarks | dbt or Dataform on BigQuery |

## Examples

**SQL: full replacement in a transaction**

```sql
CREATE TABLE source_orders (id INTEGER PRIMARY KEY, total REAL);
CREATE TABLE target_orders (id INTEGER PRIMARY KEY, total REAL);
INSERT INTO source_orders VALUES (1, 20), (2, 30);
INSERT INTO target_orders VALUES (99, 1);
BEGIN;
DELETE FROM target_orders;
INSERT INTO target_orders SELECT * FROM source_orders;
COMMIT;
SELECT COUNT(*), SUM(total) FROM target_orders;
```

**Result:** 2 rows totaling 50

**SQL: incremental upsert with overlap**

```sql
CREATE TABLE changes (id INTEGER, city TEXT, updated_at TEXT);
CREATE TABLE customers (id INTEGER PRIMARY KEY, city TEXT, updated_at TEXT);
INSERT INTO customers VALUES (1, 'Porto', '2026-01-02');
INSERT INTO changes VALUES (1, 'Lisbon', '2026-01-03'), (2, 'Faro', '2026-01-02');
INSERT INTO customers
SELECT id, city, updated_at FROM changes
WHERE updated_at >= DATE('2026-01-02', '-1 day')
ON CONFLICT (id) DO UPDATE SET city = excluded.city, updated_at = excluded.updated_at
WHERE excluded.updated_at > customers.updated_at;
SELECT id, city FROM customers ORDER BY id;
```

**Result:** 1 Lisbon, 2 Faro

**SQL: replace one partition**

```sql
CREATE TABLE daily_sales (day TEXT, store_id INTEGER, total REAL, PRIMARY KEY (day, store_id));
INSERT INTO daily_sales VALUES ('2026-01-01', 1, 10), ('2026-01-02', 1, 99);
BEGIN;
DELETE FROM daily_sales WHERE day = '2026-01-02';
INSERT INTO daily_sales VALUES ('2026-01-02', 1, 20);
COMMIT;
SELECT day, total FROM daily_sales ORDER BY day;
```

**Result:** 10 for January 1, and 20 for January 2

**SQL: find deletes with a complete snapshot**

```sql
CREATE TABLE snapshot_ids (id INTEGER PRIMARY KEY);
INSERT INTO snapshot_ids VALUES (2);
SELECT c.id AS deleted_id FROM customers AS c
WHERE NOT EXISTS (SELECT 1 FROM snapshot_ids AS s WHERE s.id = c.id);
```

**Result:** 1. Never infer deletes from a partial extract.

**dbt: incremental model**

```text
{{ config(materialized='incremental', unique_key='id') }}

select id, city, updated_at
from {{ ref('stg_customers') }}
{% if is_incremental() %}
where updated_at >= (select max(updated_at) from {{ this }}) - interval '2 days'
{% endif %}
```

## Common Pitfalls

- Using only greater than the last timestamp
- Forgetting deletes
- Saving a watermark before loading
- Replacing a partition with incomplete data

## Interview Questions

**1. When do you use an incremental load?**

When full processing is too slow or costly and changes can be identified reliably.

**2. Why overlap a watermark?**

To include late or equal-timestamp changes.

**3. How do you handle deletes?**

Use CDC, deletion markers or a complete snapshot comparison.

## Interview Answers in Depth

**How do you implement an incremental load?**

**Strong answer:** I choose a reliable change signal, read a bounded window with overlap, deduplicate to one row per key by version, upsert atomically, and save the watermark after success. I handle deletes explicitly and reconcile regularly. I also keep a tested full refresh, because incremental errors accumulate.

**Follow-up: how large should the overlap be?** Measured lateness plus a margin, and reconciliation for the remainder.

**Trap:** forgetting deletes and joined dimensions.

**The target slowly diverges from the source. What do you investigate?**

**Strong answer:** I measure where: which dates, keys and columns. Missing rows suggest watermark gaps or late commits. Extra rows suggest deletes or duplicates. Different values suggest updates that did not change the timestamp, or joined changes. I rebuild in shadow, fix the mechanism and add drift monitoring.

**Would you ever choose a daily full load of a large table?**

**Strong answer:** Yes, if it fits the window and cost and the source can bear it, because it is simplest and self-correcting. I keep snapshots if history matters, and publish with a swap.

## Links

- MERGE and Upserts
- Incremental Models
