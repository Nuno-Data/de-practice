# Design: CDC Replication Platform

## Summary

Prompt: **replicate many operational databases into the analytics platform with minutes of delay, without loading the sources**. The answer uses log-based change data capture, a stream or staging area, MERGE into target tables, schema change handling, and reconciliation.

## Key Concepts

| Step | Choice | Notes |
|---|---|---|
| Capture | Debezium, DMS, Datastream, Fivetran | Reads the transaction log, not queries |
| Initial load | Snapshot then switch to the log | Consistent position between both |
| Transport | Kafka topics per table, or files | Ordered per primary key |
| Apply | MERGE by primary key, deletes as soft or hard | Use the log position to order changes |
| History | Append raw changes, build SCD2 if needed | Keep the change log for audits |
| Schema changes | Registry and alerting | Additive changes automatic, others reviewed |
| Reconciliation | Row counts and checksums vs source | Detect silent drift |

**Hard parts**

- Ordering and duplicates: apply the latest change per key by log sequence number
- Deletes and tombstones
- Large transactions and backlogs after outages
- Log retention on the source: if the connector is down too long, a new snapshot is needed

## Deep Dive

**A model answer**

Requirements: replicate 40 PostgreSQL and MySQL databases (some tables with billions of rows, peak 5,000 changes per second) into the lakehouse and warehouse within 5 minutes; no heavy queries on production; keep deletes; analysts need current tables and, for some tables, history.

**Capture**

Log-based CDC with Debezium on Kafka Connect, or a managed service (DMS, Datastream, commercial tools). The connector reads the write-ahead log or binlog through a replication slot or binlog position, emitting change events with operation type, before and after images, transaction ID and log sequence number. Source preparation: logical replication enabled, a dedicated user with minimal rights, primary keys on all tables (or a substitute), and monitoring of replication slot lag, because an idle or stopped slot makes the source keep log files and can fill its disk.

**Initial snapshot**

For large tables, take a consistent snapshot (or incremental snapshots in chunks, which avoid long locks and can run alongside streaming) and then continue from the log position recorded at snapshot time. Reconcile counts after the snapshot.

**Transport and schema**

Kafka topics per table with a schema registry; or files written per micro-batch for managed services. Ordering per key is preserved by partitioning on the primary key.

**Applying changes**

In the lakehouse: append all changes to a bronze change table, then MERGE into silver tables keeping only the latest version per key by log sequence number, handling deletes (hard delete or soft-delete flag). Micro-batches every few minutes balance latency and file sizes. In warehouses, similar MERGE statements or native CDC ingestion. History tables (SCD2) are built from the change log with valid_from and valid_to from commit timestamps.

**Schema changes**

New columns propagate automatically with additive evolution. Renames, type changes and drops trigger alerts and a reviewed migration, because consumers depend on them. Data contracts with source teams reduce surprises.

**Correctness and reconciliation**

Periodic count and checksum comparisons per table (and per partition for big tables) against the source, using lightweight queries on replicas. Alert on drift. Track end-to-end lag from commit time to availability.

**Failures**

Connector restarts resume from stored offsets; duplicates after restarts are harmless because MERGE by key and sequence is idempotent. Long outages beyond log retention require re-snapshotting. Large transactions can create bursts; size consumers for catch-up speed, not only steady state.

**Security**

Replicated tables carry PII: apply masking and access policies in the target, restrict raw change topics, and propagate deletion for privacy requests.

**Out-of-order changes are resolved by sequence**

```python
changes = [(7, "u", 205, "address B"), (7, "u", 201, "address A"), (9, "d", 204, None)]
state = {7: "address 0", 9: "x"}
latest = {}
for key, op, lsn, value in changes:
    if key not in latest or lsn > latest[key][0]:
        latest[key] = (lsn, op, value)
for key, (lsn, op, value) in latest.items():
    if op == "d":
        state.pop(key, None)
    else:
        state[key] = value
print(state)
```

**Output:** {7: 'address B'}. The change with sequence 201 arrived after 205 but is older, so address B correctly wins; key 9 is deleted.

**Building SCD2 history from the change log**

```sql
CREATE TABLE log AS SELECT * FROM (VALUES (7, 'Lisbon', TIMESTAMP '2026-01-10 09:00'), (7, 'Porto', TIMESTAMP '2026-06-01 12:00'), (7, 'Braga', TIMESTAMP '2026-11-20 08:30')) AS t(customer_id, city, committed_at);
SELECT city, committed_at AS valid_from, LEAD(committed_at) OVER (PARTITION BY customer_id ORDER BY committed_at) AS valid_to FROM log ORDER BY valid_from;
```

**Result:** Lisbon until June, Porto until November, Braga with no end (current). The change log gives exact history for free.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed CDC | DMS | Datastream |
| Target | Redshift, S3 with Iceberg | BigQuery, Cloud Storage with Iceberg |
| Kafka-based | MSK Connect with Debezium | Managed Kafka Connect with Debezium |

## Examples

**SQL: apply the latest change per key**

```sql
CREATE TABLE target (id INTEGER PRIMARY KEY, email VARCHAR);
INSERT INTO target VALUES (1, 'ana@old.example'), (2, 'rui@example.com');
CREATE TABLE changes AS SELECT * FROM (VALUES (1, 'u', 'ana@new.example', 101), (1, 'u', 'ana@newer.example', 105), (2, 'd', NULL, 103), (3, 'c', 'eva@example.com', 104)) AS t(id, op, email, lsn);
CREATE TABLE latest AS SELECT * FROM changes QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY lsn DESC) = 1;
DELETE FROM target WHERE id IN (SELECT id FROM latest WHERE op = 'd');
INSERT OR REPLACE INTO target SELECT id, email FROM latest WHERE op <> 'd';
SELECT * FROM target ORDER BY id;
```

**Result:** (1, ana@newer.example) and (3, eva@example.com). Only the newest change per key is applied, and the deleted row is gone.

**Python: reconciliation**

```python
source = {"orders": 1_204_550, "customers": 88_120}
target = {"orders": 1_204_550, "customers": 88_097}
print({t: source[t] - target[t] for t in source if source[t] != target[t]})
```

**Output:** {'customers': 23}. 23 rows missing: investigate before consumers notice.

## Common Pitfalls

- Polling with updated_at queries, which misses deletes and loads the source
- Applying changes out of order
- Ignoring the source log retention window
- No reconciliation, so silent gaps remain

## Interview Questions

**1. Why log-based CDC instead of queries?**

It captures every change including deletes, with low load on the source and low latency.

**2. How do you apply changes correctly?**

Deduplicate to the latest change per key by log position, then MERGE, handling deletes.

**3. What happens if the connector is down for days?**

It resumes from its position if the source log still has it; otherwise take a new snapshot.

## Interview Answers in Depth

**Design CDC from dozens of production databases into the lakehouse.**

**Strong answer:** Debezium or a managed CDC service reading database logs with minimal source impact, incremental snapshots for initial loads, Kafka topics per table with a schema registry, bronze change tables, MERGE into silver by key and log sequence with delete handling, SCD2 where history is needed, schema change alerts, reconciliation with counts and checksums, and monitoring of replication slot and end-to-end lag.

**Follow-up: the source DBA worries about disk filling up.** Monitor slot lag with alerts, set limits on retained log size where supported, and have a runbook to drop and re-snapshot.

**How do you handle a column rename at the source?**

**Strong answer:** Detect it as a drop plus add, alert, coordinate a mapping in the transformation layer, and keep consumers stable via contracts.

**Why MERGE by sequence number instead of arrival order?**

**Strong answer:** Arrival order can differ after retries and parallelism; the log sequence is the truth.

**Trap:** using updated_at polling and missing deletes.

## Links

- CDC Pipelines
- Change Data Capture
