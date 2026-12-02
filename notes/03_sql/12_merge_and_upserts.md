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

## Links

- Slowly Changing Dimensions
- Idempotency and Reprocessing
