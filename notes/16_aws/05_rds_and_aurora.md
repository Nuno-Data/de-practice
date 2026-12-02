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

## Links

- Replication
- Cloud SQL, AlloyDB and Spanner
