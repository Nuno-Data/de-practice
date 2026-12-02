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

## Links

- Replication
- Scalability and Reliability
