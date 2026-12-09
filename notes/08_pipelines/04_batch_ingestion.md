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

## Deep Dive

**Batch is about boundaries**

A stream never ends, so it has no natural completeness. A batch has an edge, and the art is to draw it so that no record is lost and none is counted twice. Most batch bugs are boundary bugs: the last second of the day, the record updated during extraction, the file that arrived while you were listing.

**Choosing the boundary column**

Event time says when it happened. Update time says when the record last changed. Ingestion time says when you received it. For loading changes, you need update or ingestion time, because event time misses late corrections. For reporting, you need event time. Confusing them is common: a load filtered on order date never sees yesterday's change to last month's order.

**Half-open windows and the moving edge**

Use start included and end excluded. Choose an end slightly in the past, because transactions that are still open may commit later with an earlier timestamp. A row stamped 10:00:00 that commits at 10:00:07 is invisible to a query run at 10:00:05, and then lies before your new watermark. An overlap, for example re-reading the last hour and deduplicating by key, closes this gap.

**Landing: keep what you received**

Write the raw response or file before interpreting it, with a batch ID, the source, the time and a checksum. If your parsing has a bug, you can repeat it without asking the source again, which may no longer have the data. Be careful with personal data: raw retention needs a purpose, access control and a deletion date.

**Completeness: how do you know it is everything?**

Absence is hard to see. Options are a manifest with expected files and counts, a control total from the source, a final marker file, or comparison with history. Without any of these, a batch that contains 60 percent of the data looks perfectly successful.

**Bulk loading**

Loading with COPY or a load job parallelizes by file. One 50 GB file may use one worker, while 100 files of 500 MB use many. Very small files waste effort. Compressed, columnar and reasonably equal files are a good default. Load into a staging table without constraints, validate, then publish in one transaction.

**Transactions and partial loads**

If a load of 10 files fails at the seventh, what remains? Some systems are atomic for one command and not across several. Use a staging table per batch, or mark rows by batch ID and make them visible only when complete.

**Scheduling against reality**

A job at 02:00 assumes that the source is finished by 02:00. Depend on evidence instead: a marker, a source status, a count that has stopped changing. If you must use time, add a check that fails early and clearly when the input is not complete.

**Capacity and the source**

A full extraction of 500 million rows through one connection at 50,000 rows per second takes almost 3 hours. Four connections may reduce it to 45 minutes, or overload the database and everything else. Measure with the owner, prefer replicas or exports, and run in an agreed window.

**Catching up after an outage**

If the pipeline was down for three days, should it run three daily windows or one large one? Separate windows keep the same logic, checks and outputs, and can be restarted. One large window may exceed memory or time. Design runs so that each window is independent, then catching up is simply running more of them.

**The commit that arrived late**

```sql
CREATE TABLE src AS SELECT * FROM (VALUES (1, 100, 101), (2, 105, 106), (3, 104, 112)) AS t(id, updated_at, visible_at);

SELECT COUNT(*) AS first_run FROM src WHERE updated_at > 0 AND updated_at <= 110 AND visible_at <= 110;

SELECT COUNT(*) AS second_run_no_overlap FROM src WHERE updated_at > 110 AND visible_at <= 120;

SELECT COUNT(*) AS second_run_with_overlap FROM src WHERE updated_at > 110 - 20 AND visible_at <= 120;
```

**Result:** 2, then 0, then 3. Without overlap row 3 is lost for ever. With overlap, all are read again and deduplicated by key.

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

## Interview Answers in Depth

**How do you guarantee you do not miss records in an incremental batch?**

**Strong answer:** I use a reliable change column or log position, half-open windows, an end slightly in the past, and an overlap with deduplication, because transactions can commit out of order. I save the watermark only after the data is published. Then I reconcile counts and totals periodically, since no watermark is perfect.

**Trap:** simply using greater than the last maximum timestamp.

**The daily file sometimes arrives incomplete. How do you handle it?**

**Strong answer:** I ask for a manifest or control totals and process only when they match. Until then I compare volume with history, wait for a stable size or a marker, and quarantine suspicious batches. I publish atomically, so that a late correction replaces the day.

**Load 1 TB daily into a warehouse. Design it.**

**Strong answer:** Export in parallel to object storage as compressed columnar files of sensible size, with a manifest. Bulk load to a staging table, check counts, keys and totals, then replace the day's partition in one transaction. 1 TB in 2 hours is about 140 MB per second, so I check source, network and load parallelism against that number. I keep the raw files for replay and alert early if the time budget is at risk.

## Links

- Full vs Incremental Loads
- Scheduling, Intervals and Time Zones
