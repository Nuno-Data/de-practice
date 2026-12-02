# Replication

## Summary

Replication keeps copies of data on several nodes. It can improve **availability, read capacity and disaster recovery**, but copies may lag or conflict.

## Key Concepts

| Design | Writes | Trade-off |
|---|---|---|
| Single leader | One leader | Simple, but failover is needed |
| Multi-leader | Several leaders | Local writes, possible conflicts |
| Leaderless | Several replicas | Flexible quorums, more reconciliation |

- **Synchronous:** wait for required replicas, usually adding latency
- **Asynchronous:** acknowledge before all replicas apply, with possible data loss on failover
- **Physical replication** copies storage changes, while **logical replication** copies row-level changes
- **RPO** is acceptable data loss, and **RTO** is acceptable recovery time

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| High availability | RDS Multi-AZ, Aurora replicas | Cloud SQL high availability, AlloyDB |
| Read replicas | RDS and Aurora replicas | Cloud SQL replicas, AlloyDB read pools |
| Multi-region database | Aurora Global Database, DynamoDB global tables | Spanner multi-region, Bigtable replication |
| Object replication | S3 replication | Dual-region, multi-region and Storage Transfer Service |

## Examples

**Python: choose a sufficiently fresh replica**

```python
replicas = [{"name": "r1", "lag": 12}, {"name": "r2", "lag": 1}]
max_lag = 5
choices = [r["name"] for r in replicas if r["lag"] <= max_lag]
print(choices[0] if choices else "primary")
```

**Output:** r2

**Python: apply replicated events once and in order**

```python
events = [(1, "Porto"), (2, "Lisbon"), (2, "Lisbon"), (3, "Faro")]
state, last_version = None, 0
for version, value in events:
    if version <= last_version:
        continue
    if version != last_version + 1:
        raise RuntimeError("missing event")
    state, last_version = value, version
print(state, last_version)
```

**Output:** Faro 3

**PostgreSQL: check replica replay delay**

```text
SELECT NOW() - pg_last_xact_replay_timestamp() AS replay_delay;
```

This value can also grow when the primary is idle, so check log positions too.

**PostgreSQL: logical replication**

```text
CREATE PUBLICATION orders_pub FOR TABLE orders;
```

Create the subscription on the target, and keep credentials in an approved secret store.

## Common Pitfalls

- Treating replication as a backup
- Reading a user's new write from a stale replica
- Testing normal replication but not failover
- Allowing two leaders to accept conflicting writes

## Interview Questions

**1. Is a replica a backup?**

No. Deletes and corruption can be replicated too.

**2. Synchronous or asynchronous?**

Synchronous can reduce data loss but adds latency or availability dependencies.

**3. What are RPO and RTO?**

The acceptable data loss and recovery time.

## Links

- CAP Theorem and Consistency Models
- Change Data Capture
