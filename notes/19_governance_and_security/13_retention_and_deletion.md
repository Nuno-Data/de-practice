# Retention and Deletion

## Summary

Retention defines **how long each kind of data is kept and why**. Deletion must reach every copy: tables, files, backups, logs, caches and derived data, within agreed times.

## Key Concepts

| Concept | Meaning |
|---|---|
| Retention schedule | Period per data type with legal or business reason |
| Minimum retention | Law requires keeping, for example accounting records |
| Maximum retention | Privacy requires deleting |
| Legal hold | Suspends deletion for litigation |
| Soft delete | Marked or hidden, still stored |
| Hard delete | Physically removed |
| Crypto-shredding | Delete the key, making data unreadable |

- In Delta and Iceberg, deleted rows stay in old files until vacuum or snapshot expiry
- Backups expire by their own schedule. Document how long deleted data may remain there

## Deep Dive

**Two forces**

Some laws require keeping data: tax and accounting records for years (often 6 to 10 depending on country), financial transaction records, some employment data. Privacy law requires not keeping personal data longer than needed for its purpose. Business wants history for analysis. A retention schedule resolves this per data type: minimum, maximum, reason, owner, and action at expiry (delete, anonymize, archive).

**Keeping data has a cost**

Storage cost is the visible part. Larger risk: every kept record can leak in a breach, must be found for access requests, and is subject to legal discovery. Old data that no one uses is pure liability. Deleting is a feature.

**Anonymize instead of delete**

Analytics often needs history but not identity. At expiry, aggregate or anonymize: keep daily sales per store, drop customer identifiers. This satisfies storage limitation while preserving trends, if anonymization is real (see k-anonymity concerns).

**Implementation in storage**

Object storage: lifecycle rules delete or move objects by age or prefix. Warehouses: partition expiration (BigQuery partition expiration, scheduled deletes in others). Design tables partitioned by the retention date so expiry drops whole partitions cheaply instead of scanning.

**Implementation in table formats**

In Delta and Iceberg a DELETE writes new files and marks old ones as removed, but the old files stay for time travel. Data is physically gone only after VACUUM (Delta) or snapshot expiry and orphan file removal (Iceberg). The retention period of time travel is therefore part of your deletion promise: if VACUUM keeps 7 days, deleted data persists up to 7 days plus the schedule interval. Deletion vectors make deletes cheap but also leave data in files until rewriting.

**Backups and replicas**

Backups usually cannot be edited record by record. Accepted practice: backups have a limited retention, deleted data disappears when they expire, and any restore reapplies the deletion log before use. Document this in the privacy policy and records of processing. Replicas, caches, search indexes, feature stores, extracts, and data shared with partners need their own deletion process: lineage tells where.

**Legal hold**

When litigation or investigation is expected, relevant data must be preserved even if retention says delete. A hold flag on datasets, customers or date ranges must override automated deletion. Deleting held data can have severe legal consequences. Holds need an owner and must be released when no longer needed.

**Immutable storage**

Write-once storage (S3 Object Lock, Cloud Storage Bucket Lock, Azure immutable blobs) prevents deletion and modification for a period. Required by some financial regulations and useful against ransomware. In compliance mode even administrators cannot delete before expiry: be very sure about the period, and never put data under it that might need privacy erasure.

**Crypto-shredding**

Encrypt each person's or tenant's data with its own key, and delete the key to erase. Useful for immutable logs, event streams and backups that cannot be rewritten. Cost: key management at scale, and every reader needs key access. Still, it is the cleanest answer for erasure in append-only systems such as Kafka with long retention.

**Proving deletion**

Keep a deletion log: request or rule, datasets affected, row counts, date of logical deletion, date of physical cleanup. Without the log you cannot show compliance.

**Physical removal waits for vacuum**

```python
from datetime import date, timedelta

deleted_on = date(2026, 12, 1)
vacuum_retention, vacuum_every = timedelta(days=7), timedelta(days=7)
print(deleted_on + vacuum_retention + vacuum_every)
```

**Output:** 2026-12-15. Worst case date when the deleted rows are physically gone.

**Retention by schedule with anonymization**

```sql
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 'c7', 'Porto', DATE '2023-05-01', 40.0), (2, 'c8', 'Porto', DATE '2023-05-01', 60.0), (3, 'c7', 'Faro', DATE '2026-11-30', 25.0)) AS t(id, customer, store, day, total);
CREATE TABLE history AS SELECT store, day, COUNT(*) AS orders, SUM(total) AS revenue FROM orders WHERE day < DATE '2026-12-04' - INTERVAL 3 YEAR GROUP BY store, day;
DELETE FROM orders WHERE day < DATE '2026-12-04' - INTERVAL 3 YEAR;
SELECT (SELECT COUNT(*) FROM orders) AS detail_rows, (SELECT revenue FROM history) AS kept_revenue;
```

**Result:** 1 detail row, revenue 100.0 kept as an aggregate without customers

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Object lifecycle | S3 Lifecycle | Cloud Storage Object Lifecycle Management |
| Immutable retention | S3 Object Lock | Bucket Lock, retention policies |
| Table expiry | Iceberg snapshot expiry, Redshift scripts | BigQuery table and partition expiration |

## Examples

**SQL: delete expired partitions by schedule**

```sql
CREATE TABLE events AS SELECT DATE '2026-12-04' - CAST(i * 30 AS INTEGER) AS day, i AS id FROM range(30) t(i);
CREATE TABLE schedule AS SELECT 'events' AS tbl, 365 AS keep_days;
DELETE FROM events WHERE day < DATE '2026-12-04' - (SELECT keep_days FROM schedule WHERE tbl = 'events');
SELECT COUNT(*) AS kept, MIN(day) AS oldest FROM events;
```

**Result:** 13 rows kept, oldest 2025-12-09

**Python: legal hold wins over retention**

```python
def action(age_days, keep_days, legal_hold):
    if legal_hold:
        return "keep (hold)"
    return "delete" if age_days > keep_days else "keep"

print(action(800, 730, False), action(800, 730, True), action(100, 730, False))
```

**Output:** delete keep (hold) keep

**Python: crypto-shredding**

```python
keys = {"user-7": b"k7", "user-8": b"k8"}
store = {"user-7": "encrypted-blob-7", "user-8": "encrypted-blob-8"}
del keys["user-7"]
print([u for u in store if u in keys])
```

**Output:** ['user-8']. User 7's data remains stored but can no longer be decrypted.

## Common Pitfalls

- Keeping everything forever
- Deleting from the table but not from old files, backups and exports
- Retention rules without a reason or owner
- Deletion that ignores legal holds

## Interview Questions

**1. How do you implement retention in a lakehouse?**

Partition by date, delete or overwrite expired partitions, then vacuum or expire snapshots so old files are removed.

**2. What about backups?**

Document their retention, let them expire, and restore only with a re-applied deletion list.

**3. What is crypto-shredding?**

Encrypting each person's data with its own key and deleting the key to erase.

## Interview Answers in Depth

**How do you implement a 3-year retention for customer events in a Delta lake?**

**Strong answer:** Partition or cluster by event date, a scheduled job deletes or aggregates rows older than three years, then VACUUM with a defined retention removes old files, backups expire on their own schedule, downstream copies follow by lineage, legal holds are checked first, and a deletion log records every run.

**Follow-up: when is the data really gone?** After VACUUM retention passes and backups expire, which I document.

**How do you erase a person from Kafka with 1-year retention?**

**Strong answer:** Crypto-shredding with per-person keys, or compacted topics with tombstones for keyed records, and downstream deletion in sinks.

**Trap:** saying Kafka retention will handle it eventually, when the law expects deletion within a month.

**What is a legal hold?**

**Strong answer:** An instruction to preserve data relevant to litigation or investigation, overriding normal deletion until released.

## Links

- Privacy and GDPR
- ACID, Snapshots and Time Travel
