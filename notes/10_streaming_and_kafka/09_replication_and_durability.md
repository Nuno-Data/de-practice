# Replication and Durability

## Summary

Kafka replicates each partition. Durability depends on **replication factor, in-sync replicas, producer acknowledgments and failure handling together**.

## Key Concepts

| Setting or term | Meaning |
|---|---|
| Replication factor | Copies of a partition |
| Leader | Handles writes |
| ISR | Replicas currently in sync |
| acks=all | Waits for the ISR |
| min.insync.replicas | Minimum ISR size for successful acks=all writes |
| Unclean election | May choose an out-of-sync leader |

- Replication is not a backup
- Place replicas across failure domains
- A replicated write can still be duplicated or deleted later

## Deep Dive

**What you can lose, step by step**

In the producer's memory: lost if it crashes. At the leader only: lost if that broker's disk fails. At the in-sync replicas: lost if all fail together. On disk in one region: lost with the region. Durability is a statement about which failures you survive, not yes or no.

**In-sync replicas**

A follower is in sync if it has kept up recently. The leader tracks this set. A record is committed when all in-sync replicas have it, and consumers see only committed records. If a follower falls behind, it leaves the set, so writes are not slowed by it, but the set is smaller and protection is lower.

**The three settings belong together**

Replication factor 3 makes copies. min.insync.replicas 2 refuses acks=all writes when fewer are in sync. acks=all makes the producer wait. Then one broker may fail and you still write safely. If two fail, writes stop rather than becoming unsafe. With minimum 3 and factor 3, the failure of one broker stops writes. With minimum 1, acks=all may mean a single copy.

| Factor | Minimum | Brokers that may fail for writes | Copies of acknowledged data at least |
|---|---|---|---|
| 3 | 1 | 2 | 1 |
| 3 | 2 | 1 | 2 |
| 3 | 3 | 0 | 3 |

This table is the center of many interview questions.

**Unclean election**

If all in-sync replicas are gone, should an out-of-sync one become leader? Yes means available and some acknowledged data lost. No means unavailable until one returns. For payments no, for metrics perhaps yes. It is CAP in one setting.

**Does Kafka write to disk at once?**

It normally relies on replication, and lets the operating system write later. A simultaneous power loss of all replicas could lose recent data. So place replicas in different racks or zones. Forcing a flush for each record is possible and expensive.

**Leader epochs**

When an old leader returns, it may hold records that were never committed. It compares epochs with the new leader and truncates. This keeps logs identical. Without it, replicas could disagree for ever.

**Rack awareness**

Tell brokers their zone so that replicas are spread. With 3 zones and factor 3, the loss of a zone leaves two copies. Traffic between zones is paid in clouds, so consider reading from the closest replica.

**Rebuilding**

A replaced broker with 4 TB must copy it from others. At 100 MB/s this takes 11 hours, during which protection is reduced and the network is busy. Limit the speed, plan disk sizes by recovery time, and consider tiered storage.

**Replication is not backup**

Deleting a topic, a wrong retention, a bad producer that writes garbage: all are replicated perfectly. Keep an archive in object storage, restrict deletion, and test rebuilding from it.

**Regions**

Cluster linking or mirror tools copy topics to another region asynchronously. Offsets may differ, so consumers need translation. Decide RPO and RTO, and practice switching, and returning, which is harder. Active-active needs prefixes to avoid loops and rules for conflicts.

**What to monitor**

Under-replicated and under-minimum partitions, offline partitions, ISR changes, unclean elections, disk and network, and request latency. Under-replicated for minutes during a restart is normal, for hours it is not.

**Which settings survive?**

```python
def can_write(factor, minimum, failed):
    return factor - failed >= minimum

print([[can_write(3, m, f) for f in (0, 1, 2)] for m in (1, 2, 3)])
```

**Output:** [[True, True, True], [True, True, False], [True, False, False]]

**Time to rebuild a broker**

```python
tb, mb_per_second = 4, 100
print(round(tb * 1e6 / mb_per_second / 3600, 1))
```

**Output:** 11.1 hours

## AWS and GCP

| Need | AWS MSK | GCP Managed Service for Apache Kafka |
|---|---|---|
| Availability | Multi-zone brokers | Managed multi-zone design |
| Disaster recovery | MSK Replicator or another tested design | Tested cross-cluster design |
| Monitoring | CloudWatch | Cloud Monitoring |

## Examples

**Python: decide whether a write is accepted**

```python
def accepted(isr, minimum, acks):
    if acks == "all":
        return isr >= minimum
    return isr >= 1

print(accepted(3, 2, "all"), accepted(1, 2, "all"), accepted(1, 2, "1"))
```

**Output:** True False True

**Python: how many in-sync replicas may disappear?**

```python
replication, minimum = 3, 2
print(replication - minimum)
```

**Output:** 1 while acks=all writes remain available, under suitable leadership conditions

**Python: identify risky partitions**

```python
partitions = [
    {"id": 0, "replicas": 3, "isr": 3, "minimum": 2},
    {"id": 1, "replicas": 3, "isr": 2, "minimum": 2},
    {"id": 2, "replicas": 3, "isr": 1, "minimum": 2},
]
print([p["id"] for p in partitions if p["isr"] < p["replicas"]])
print([p["id"] for p in partitions if p["isr"] < p["minimum"]])
```

**Output:** [1, 2] are under-replicated, and [2] cannot accept acks=all writes.

**Durable topic and producer settings**

```text
replication.factor=3
min.insync.replicas=2
unclean.leader.election.enable=false
acks=all
enable.idempotence=true
```

These settings belong in different places. Apply them through the topic, broker or producer as appropriate.

## Common Pitfalls

- Using replication factor 1 for important data
- Setting min.insync.replicas without acks=all
- Placing all copies in one zone
- Calling replication a backup

## Interview Questions

**1. What is ISR?**

The replicas currently considered in sync for a partition.

**2. Why combine acks=all and min.insync.replicas?**

To reject writes when too few in-sync copies exist.

**3. Is replication a backup?**

No. Errors and deletes may be copied.

## Interview Answers in Depth

**Explain acks, ISR and min.insync.replicas.**

**Strong answer:** The ISR is the set of replicas that keep up. acks=all waits for that set. min.insync.replicas defines how small it may be before writes are refused. With factor 3, minimum 2, acks all, I tolerate one broker loss and never acknowledge data with a single copy.

**Trap:** saying acks=all means all three replicas always.

**Can Kafka lose data?**

**Strong answer:** Yes: producer crash before sending, acks 0 or 1 with leader failure, unclean election, loss of all replicas, retention before consumption, or consumers committing before processing. I name the setting or design against each.

**How do you prepare for the loss of a region?**

**Strong answer:** Asynchronous replication to another region with a measured lag, an archive, infrastructure as code, offset translation or idempotent replay, and tested failover. I agree on how much loss is acceptable. Synchronous replication across distant regions costs latency on each write.

**Follow-up: and failback?** Copy back what was written in the second region, with one writer at a time, and reconcile.

## Links

- Replication
- Scalability and Reliability
