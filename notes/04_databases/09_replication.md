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

## Deep Dive

**Three reasons, three designs**

Survive failure, serve more reads, or be near users. A copy for failure should be up to date and ready. A copy for reports may be delayed. A copy near users needs low latency. One replica often cannot do all: a report that saturates the standby makes failover dangerous.

**Leader and followers**

All writes go to the leader, whose log is sent to followers and applied in the same order. It is simple, and conflicts cannot happen. Its limits are the write capacity of one machine, and the failover moment.

**Synchronous and asynchronous**

Synchronous: commit waits until a follower has the log. No acknowledged data is lost if the leader dies, but each commit takes a network trip, and if the only synchronous follower stops, writes stop. Asynchronous: fast, and the last moments may be lost. Semi-synchronous designs wait for one of several. Ask two numbers: how much data may be lost, called RPO, and how long may it be down, called RTO.

**Lag, and what it breaks**

Followers apply later. Reasons: heavy writes, a slow follower, a long query that conflicts, network, or single-threaded replay. Effects: users do not see their change, a report misses the last hour, a job reads an order before its customer exists. Measure lag in time and bytes. Design reads by tolerance: which may be old?

**Failover is the hard part**

Someone must decide that the leader is dead. If it was only slow, two leaders may accept writes: split brain. Protection needs a majority to elect, and fencing: the old leader must be prevented from writing, for example through a term number that storage checks. After failover, clients must reconnect, sequences and caches must be right, and the old leader must be rebuilt or rewound because it may hold writes that nobody else has.

**Practice it**

A failover that was never tested will fail. Measure the real time: detection, decision, promotion, DNS and connection renewal, cache warm-up. Promotion may take 20 seconds while applications hold dead connections for 15 minutes.

**Physical and logical replication**

| Property | Physical | Logical |
|---|---|---|
| Unit | Pages or log bytes | Row changes |
| Scope | Whole server | Chosen tables |
| Version | Same major version | May differ |
| Use | Standby, read replica | CDC, migration, sharing |

Logical replication is the basis for change data capture and for upgrades with little downtime. It usually does not copy schema changes or sequences, so plan those.

**Multi-leader and leaderless**

Multi-leader accepts writes in several places. It works during a partition, and then conflicts must be resolved. Leaderless systems write to several copies and read from several, with quorums, read repair and anti-entropy. Both move complexity into the application: you must know what a conflict means for your data.

**A replica is not a backup**

A wrong DELETE reaches all copies within a second. Backups with point-in-time recovery, kept separately, with restricted deletion, and restored regularly, are another thing. A delayed replica can help for a short time. Untested backups are hopes.

**Replicas for extraction**

Reading from a replica protects the source, but long queries may be cancelled by replay or delay it, and the data has lag. An extraction watermark must consider the replica's position: if you read until now on a replica that is ten minutes behind, you may skip ten minutes of rows for ever. Use the last replayed position as upper bound.

**Replication slots and disk**

In PostgreSQL a logical slot keeps the log until the consumer confirms. If the consumer stops for a weekend, the log fills the disk of the production database, and the source goes down because of your pipeline. Monitor the retained size, limit it, and alert. That is the classic CDC incident.

**The skipped rows**

```python
def extract(rows, low, high):
    return [r for r in rows if low < r <= high]

source = list(range(1, 61))
replica = [r for r in source if r <= 50]
wrong = extract(replica, 0, 60) + extract(source, 60, 120)
right = extract(replica, 0, 50) + extract(source, 50, 120)
print(len(wrong), len(right))
```

**Output:** 50 60. With the clock as upper bound the last 10 rows are never read.

**How much disk will the slot need?**

```python
mb_per_second, hours = 20, 60
print(mb_per_second * 3600 * hours / 1e6)
```

**Output:** 4.32 TB of log after a weekend of 60 hours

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

## Interview Answers in Depth

**Synchronous or asynchronous replication?**

**Strong answer:** It follows from how much loss is acceptable. Synchronous to at least one nearby copy for zero loss of acknowledged commits, accepting latency and an availability dependency. Asynchronous for distance and read scaling, accepting loss at failover. A common design is synchronous across zones and asynchronous across regions.

**What is split brain, and how is it prevented?**

**Strong answer:** Two nodes act as leader and accept conflicting writes. Majority election, leases with care for clocks, fencing tokens and isolation of the old leader prevent it. An even split of two nodes cannot decide safely, so there is a third vote.

**Trap:** relying only on a heartbeat timeout.

**Your reports read from a replica and numbers are missing. Why?**

**Strong answer:** Replication lag, cancelled queries, or an extraction window that uses the clock instead of the replica's position. I check lag at run time, use the replayed position as upper bound, add an overlap with idempotent merge, and publish freshness.

**Follow-up: and the source's disk is full?** I check replication slots or log retention held by a stopped consumer.

## Links

- CAP Theorem and Consistency Models
- Change Data Capture
