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

## Links

- MERGE and Upserts
- Incremental Models
