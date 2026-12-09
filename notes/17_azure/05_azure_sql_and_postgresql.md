# Azure SQL and PostgreSQL

## Summary

Azure offers managed **SQL Server engines (Azure SQL Database, Managed Instance) and managed PostgreSQL (Flexible Server)**. For data engineers they are mainly sources, small serving databases and metadata stores.

## Key Concepts

| Service | Best fit |
|---|---|
| Azure SQL Database | New applications, one database, serverless or Hyperscale |
| SQL Managed Instance | Migration of SQL Server with instance features |
| SQL Server on VM | Full control of system and version |
| PostgreSQL Flexible Server | Managed PostgreSQL |
| PostgreSQL elastic clusters | Distributed PostgreSQL based on Citus |

- Azure Cosmos DB for PostgreSQL retires on 31 March 2029. Elastic clusters are the stated replacement
- Tiers: General Purpose, Business Critical, Hyperscale
- Failover groups give a stable name across regions
- Change tracking says which rows changed. CDC also keeps the values

## Deep Dive

**The family in one picture**

Azure SQL Database is one database with the engine always current. Managed Instance is nearly a whole SQL Server with Agent, cross-database queries, linked servers. A VM is your own server. The more control you need, the more operation you own. For PostgreSQL the choice is Flexible Server, and elastic clusters for sharding by Citus. Single Server is retired, and Azure Cosmos DB for PostgreSQL retires in March 2029. Naming an old service as a new choice is a visible mistake.

**How Hyperscale differs**

General Purpose: compute with remote storage. Failover attaches storage to a new node, with a longer pause. Business Critical: local SSD with several replicas in an availability group, low latency, a readable replica included. Hyperscale: compute separated from page servers and a log service, storage grows very large, backups are snapshots, named replicas scale reads. Data engineers like it because a restore of terabytes takes minutes and a named replica isolates extracts.

**Serverless**

Scales vCores between limits and pauses after idle time. First connection after a pause fails or waits about a minute, so clients need retry. A monitoring query every five minutes keeps it awake and it then costs more than provisioned. Check what connects before choosing it.

**Extracting without harm**

A big SELECT on the primary reads pages, fills the buffer pool and holds locks or a long version chain. Azure SQL uses read committed snapshot by default, so readers do not block writers, but a long snapshot keeps row versions. Use a replica, partition the read by key range, limit parallel connections, and run at quiet hours.

**Watermark, change tracking, CDC**

Watermark on updated_at misses deletes, and misses rows whose transaction committed late with an older time. Use rowversion with MIN_ACTIVE_ROWVERSION as safe upper limit, or overlap and deduplicate. Change tracking: key, operation, version, and cheap. You join back to get current values, so intermediate states are lost. CDC: reads the log, stores each change with before and after values. More load and retention to manage. For history tables use CDC or temporal tables.

**The handoff from snapshot to changes**

Store the current version first. Load the full table. Then read changes since the stored version. Changes made during the load are applied again, which is harmless if the MERGE is idempotent. Doing it in the other order loses rows. Before each run compare the stored version with CHANGE_TRACKING_MIN_VALID_VERSION. If older, reload.

**PostgreSQL**

Logical replication and slots feed Debezium. A slot with a stopped consumer keeps WAL until the disk is full. Alert on slot lag. Use PgBouncer (built into Flexible Server) for many connections. Extensions must be allowed in the server parameters. Vacuum must keep up with updates.

**Availability and recovery**

Automatic backups with point-in-time restore of 1 to 35 days, always to a new database. Long-term retention for years. Failover groups replicate asynchronously to another region with a listener name that stays the same. Zone redundancy handles datacenter failure. State RPO and RTO for each.

**Security**

Entra-only authentication, private endpoint, TDE by default, row-level security, dynamic masking (a display feature and not a security wall), Always Encrypted for client-side protection, auditing.

**Snapshot and then changes, in the correct order**

```sql
CREATE TABLE source (id INTEGER, total INTEGER, version INTEGER);
INSERT INTO source VALUES (1, 10, 1), (2, 20, 2);
CREATE TABLE state AS SELECT MAX(version) AS v FROM source;
CREATE TABLE target AS SELECT id, total FROM source;
UPDATE source SET total = 25, version = 3 WHERE id = 2;
INSERT INTO source VALUES (3, 30, 4);
MERGE INTO target USING (SELECT * FROM source WHERE version > (SELECT v FROM state)) AS c ON target.id = c.id WHEN MATCHED THEN UPDATE SET total = c.total WHEN NOT MATCHED THEN INSERT (id, total) VALUES (c.id, c.total);
SELECT * FROM target ORDER BY id;
```

**Result:** (1, 10), (2, 25), (3, 30)

**Is the stored version still valid**

```python
stored, minimum_valid = 400, 650
print("full reload" if stored < minimum_valid else "incremental")
```

**Output:** full reload. The pipeline was stopped longer than the retention.

## AWS and GCP

| Need | Azure | AWS | GCP |
|---|---|---|---|
| Managed SQL Server | Azure SQL | RDS for SQL Server | Cloud SQL for SQL Server |
| Managed PostgreSQL | Flexible Server | RDS, Aurora PostgreSQL | Cloud SQL, AlloyDB |
| Distributed | Elastic clusters, Hyperscale (storage) | Aurora DSQL | Spanner |

## Examples

**SQL: incremental extract with a safe high watermark**

```sql
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 100), (2, 105), (3, 111), (4, 118)) AS t(id, version);
SELECT id FROM orders WHERE version > 100 AND version <= 111 ORDER BY id;
```

**Result:** 2 and 3. Row 4 waits for the next run, because the upper limit was fixed first.

**SQL: apply change rows**

```sql
CREATE TABLE target (id INTEGER, total INTEGER);
INSERT INTO target VALUES (1, 10), (2, 20);
CREATE TABLE changes AS SELECT * FROM (VALUES (1, 15, 'U'), (2, NULL, 'D'), (3, 30, 'I')) AS t(id, total, op);
MERGE INTO target USING changes ON target.id = changes.id WHEN MATCHED AND op = 'D' THEN DELETE WHEN MATCHED THEN UPDATE SET total = changes.total WHEN NOT MATCHED AND op <> 'D' THEN INSERT (id, total) VALUES (changes.id, changes.total);
SELECT * FROM target ORDER BY id;
```

**Result:** (1, 15) and (3, 30)

**Python: serverless or provisioned**

```python
hours_active = 4
serverless = hours_active * 4 * 0.5
provisioned = 24 * 4 * 0.25
print(serverless, provisioned)
```

**Output:** 8.0 24.0 per day with invented prices per vCore hour

**T-SQL: change tracking query**

```text
DECLARE @to bigint = CHANGE_TRACKING_CURRENT_VERSION();
SELECT ct.order_id, ct.SYS_CHANGE_OPERATION, o.total
FROM CHANGETABLE(CHANGES dbo.orders, @from) AS ct
LEFT JOIN dbo.orders AS o ON o.order_id = ct.order_id
WHERE ct.SYS_CHANGE_VERSION <= @to;
```

## Common Pitfalls

- Running extracts on the primary at peak time
- Serverless with a job that never lets it pause
- Change tracking retention shorter than a pipeline outage
- Using SQL logins where Entra ID works

## Interview Questions

**1. SQL Database or Managed Instance?**

SQL Database for new single databases. Managed Instance when instance features such as SQL Agent or cross-database queries are needed.

**2. Change tracking or CDC?**

Change tracking gives keys of changed rows, cheap. CDC keeps each change with values, heavier.

**3. How do you load from it without harm?**

Read replica or read scale-out, incremental by version, few connections, off peak.

## Interview Answers in Depth

**Load 50 tables from Azure SQL to the lake each hour. How?**

**Strong answer:** Change tracking or CDC on changing tables, full load for small ones. Initial version, snapshot, then changes from a replica where the feature allows. A control table with versions updated after successful MERGE. Check minimum valid version, count reconciliation, private endpoint and managed identity.

**Follow-up: why not updated_at?** Deletes and late commits are missed.

**Change tracking or CDC?**

**Strong answer:** Change tracking for the current state with little load. CDC when each change and previous values are needed.

**Serverless costs more than expected. Why?**

**Strong answer:** Something keeps it awake: monitoring, connection pools, a frequent job. I look at sessions and pause history, then change the job or use provisioned.

**Trap:** assuming serverless is always cheaper.

## Links

- Change Data Capture
- RDS and Aurora
