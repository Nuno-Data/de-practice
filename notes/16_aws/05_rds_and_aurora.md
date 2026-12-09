# RDS and Aurora

## Summary

RDS manages several relational engines. Aurora is an AWS relational family compatible with **MySQL or PostgreSQL**. Match availability, scale and operations to the workload.

## Key Concepts

| Feature | Purpose |
|---|---|
| Multi-AZ | Higher availability |
| Read replica | Scale reads, possibly with lag |
| RDS Proxy | Manage application connections |
| Snapshot | Point-in-time copy for recovery |
| Aurora replica | Reader and possible failover target |

- Read replicas are not automatically backups
- Aurora DSQL is a separate distributed SQL option

## Deep Dive

**Three words that people mix**

Multi-AZ: standby for availability, synchronous. Read replica: copy for reading, asynchronous. Backup: past state for recovery. Each solves one problem. DROP TABLE goes to the standby and replicas in an instant. Only point-in-time restore helps, and it creates a new instance, so endpoints change and time is needed. A clear table of failure and remedy makes an excellent answer.

**Failover in reality**

RDS Multi-AZ with one standby: about 60 to 120 seconds, through DNS change. Multi-AZ cluster with two readable standbys: faster. Aurora: often below 30 seconds to a replica. Applications with cached DNS or pools holding dead connections stay broken longer. RDS Proxy keeps connections and shortens it. Test it under load.

**Aurora storage**

Six copies in three zones, a quorum of four for write and three for read. The database sends log records only, the storage applies them. Replicas share the storage, so they lag milliseconds and no data is copied for adding one. Cloning is instant. It explains why Aurora fails over quickly.

**Serverless**

Aurora Serverless v2 scales capacity units in steps, some versions down to zero. Good for variable load. Constant heavy load may be cheaper provisioned. I/O-Optimized pricing is better when I/O is a large part, about above a quarter of the cost.

**Extraction for analytics**

Options: snapshot export to S3 as Parquet (no load on the instance), read replica query, DMS or Debezium from the log, zero-ETL integration to Redshift. Log-based methods for PostgreSQL use replication slots, so an abandoned consumer fills the disk and stops the database. Monitor OldestReplicationSlotLag and FreeStorageSpace.

**DMS honestly**

Good for migration and simple CDC. Watch: large objects, table reload after errors, DDL, transformation limits, validation enabled, instance size. After a full load secondary indexes should be added. Compare counts and checksums.

**Connections**

max_connections depends on memory. Lambda with 1,000 concurrent executions opens 1,000 connections. Proxy or fewer. Pinning (session state) removes the multiplexing benefit of the proxy.

**Performance Insights**

Load by wait event and SQL. Above the number of vCPUs, sessions wait. Wait type tells what: CPU, IO, locks. Look at the first three SQL statements.

**Parameters worth knowing**

Backups retention up to 35 days, deletion protection, maintenance window, autovacuum, log_min_duration_statement, SSL required.

**Costs**

Instance, storage, I/O, backups beyond free allowance, cross-AZ, replicas, old engine versions with extended support fees. Stopped instances start again after seven days. A nice surprise question.

**Match failure and remedy**

```python
remedy = {"zone lost": "Multi-AZ failover", "dropped table": "point-in-time restore", "slow reports": "read replica or warehouse", "region lost": "cross-region replica or backup copy"}
print(remedy["dropped table"], "|", remedy["zone lost"])
```

**Output:** point-in-time restore | Multi-AZ failover

**Average sessions against vCPUs**

```python
samples = [3, 5, 12, 14, 13, 4]
vcpu = 8
over = [s for s in samples if s > vcpu]
print(round(sum(samples) / len(samples), 1), len(over), max(samples) - vcpu)
```

**Output:** 8.5 3 6. At the peak six sessions wait, although the average looks almost fine.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed relational | RDS | Cloud SQL |
| PostgreSQL performance | Aurora PostgreSQL | AlloyDB |
| Distributed SQL | Aurora DSQL | Spanner |

## Examples

**SQL: protected inventory update**

```sql
CREATE TABLE inventory (id INTEGER, stock INTEGER CHECK (stock >= 0));
INSERT INTO inventory VALUES (1, 5);
UPDATE inventory SET stock = stock - 2 WHERE id = 1 AND stock >= 2;
SELECT stock FROM inventory;
```

**Result:** 3

**Python: route around stale replicas**

```python
replicas = {"r1": 12, "r2": 2}
fresh = [name for name, lag in replicas.items() if lag <= 5]
print(fresh[0] if fresh else "primary")
```

**Output:** r2

**Python: calculate recovery exposure**

```python
backup_interval, log_delay = 24 * 60, 5
print(backup_interval, min(backup_interval, log_delay))
```

**Output:** 1440 minutes without suitable log recovery, compared with 5 in this example

**PostgreSQL: inspect activity**

```text
SELECT pid, state, wait_event_type, query
FROM pg_stat_activity
WHERE state <> 'idle';
```

## Common Pitfalls

- Reading a new write from a stale replica
- Opening too many Lambda connections
- Never testing restore and failover

## Interview Questions

**1. Multi-AZ or read replica?**

Multi-AZ primarily improves availability. Read replicas mainly scale reads.

**2. When use RDS Proxy?**

When connection management for many clients is valuable.

**3. Aurora or Aurora DSQL?**

Aurora manages compatible relational clusters. Aurora DSQL is a distributed SQL service with different behavior.

## Interview Answers in Depth

**RDS or Aurora?**

**Strong answer:** RDS for standard engines, small to medium, features and price. Aurora for faster failover, many readers, storage growth and cloning. I test cost including I/O and check engine feature compatibility.

**Trap:** "Aurora is five times faster" without a measurement.

**How do you move RDS data to the lake without affecting production?**

**Strong answer:** Snapshot export for full loads, log-based CDC for changes with an initial snapshot, validation and slot monitoring. No heavy queries on the primary.

**Follow-up: replica lag is 20 minutes?** Reports state their data time, or I find the cause such as long transactions or undersized replica.

**Someone deleted rows at 10:05. What do you do?**

**Strong answer:** Restore to 10:04 in a new instance, extract the missing rows, check changes after, insert in a transaction, and record. I measure the duration against the recovery objective.

## Links

- Replication
- Cloud SQL, AlloyDB and Spanner
