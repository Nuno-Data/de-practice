# Batch Ingestion

## Summary

Batch ingestion loads a defined set of data at intervals. Each batch needs a **stable boundary, identity and completion rule**.

## Key Concepts

| Step | Purpose |
|---|---|
| Select boundary | Define included data |
| Extract | Read consistently |
| Land | Preserve source input |
| Check | Verify counts and checksums |
| Publish | Make complete data visible |
| Record | Save state after success |

- Use half-open intervals to prevent overlap
- A manifest can list expected files and counts

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed extraction | DMS, Glue | Datastream for CDC, BigQuery Data Transfer Service |
| Bulk load | Redshift COPY | BigQuery load jobs |
| Large transfer | DataSync | Storage Transfer Service |

## Examples

**Python: build non-overlapping windows**

```python
from datetime import date, timedelta

start = date(2026, 1, 1)
windows = [(start + timedelta(days=n), start + timedelta(days=n + 1)) for n in range(3)]
print(all(left[1] == right[0] for left, right in zip(windows, windows[1:])))
print(windows[0][0], windows[0][1])
```

**Output:** True, then 2026-01-01 2026-01-02

**SQL: extract one window**

```sql
CREATE TABLE source_orders (id INTEGER, ordered_at TEXT, total REAL);
INSERT INTO source_orders VALUES (1, '2026-01-01 00:00:00', 20), (2, '2026-01-01 23:59:59', 30), (3, '2026-01-02 00:00:00', 40);
SELECT COUNT(*), SUM(total) FROM source_orders
WHERE ordered_at >= '2026-01-01' AND ordered_at < '2026-01-02';
```

**Result:** 2 rows totaling 50

**SQL: reconcile before publishing**

```sql
CREATE TABLE batch_manifest (batch_id TEXT, expected_rows INTEGER, expected_total REAL);
CREATE TABLE staged_orders (batch_id TEXT, id INTEGER, total REAL);
INSERT INTO batch_manifest VALUES ('b1', 2, 50);
INSERT INTO staged_orders VALUES ('b1', 1, 20), ('b1', 2, 30);
SELECT m.batch_id,
    COUNT(s.id) = m.expected_rows AND SUM(s.total) = m.expected_total AS complete
FROM batch_manifest AS m LEFT JOIN staged_orders AS s ON s.batch_id = m.batch_id
GROUP BY m.batch_id, m.expected_rows, m.expected_total;
```

**Result:** b1 is complete.

**Redshift: bulk load**

```text
COPY staging.orders
FROM 's3://my-bucket/orders/batch_id=b1/'
IAM_ROLE 'arn:aws:iam::123456789012:role/LoadRole'
FORMAT AS PARQUET;
```

**BigQuery: load files**

```text
LOAD DATA INTO staging.orders
FROM FILES (format = 'PARQUET', uris = ['gs://my-bucket/orders/batch_id=b1/*.parquet']);
```

## Common Pitfalls

- Using inclusive end times that overlap
- Marking success before publishing
- Reading changing source rows without a consistent snapshot
- Loading row by row

## Interview Questions

**1. How do you avoid missing batch data?**

Use stable boundaries, overlap where needed, deduplication and reconciliation.

**2. Why use a manifest?**

To know which files, counts or checksums make a batch complete.

**3. When do you save progress?**

After the data is durably loaded, ideally in the same transaction.

## Links

- Full vs Incremental Loads
- Scheduling, Intervals and Time Zones
