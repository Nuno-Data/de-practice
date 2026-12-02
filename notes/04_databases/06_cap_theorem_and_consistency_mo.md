# CAP Theorem and Consistency Models

## Summary

CAP says that during a **network partition**, a replicated system cannot guarantee both linearizable consistency and availability for every request. Without a partition, systems still trade latency and consistency.

## Key Concepts

| Model | Guarantee |
|---|---|
| Linearizable | Operations appear in one real-time order |
| Sequential | One order that respects each client's order |
| Causal | Related operations appear in order |
| Read-your-writes | A client sees its own completed writes |
| Eventual | Replicas converge if updates stop |

- **PACELC:** during a partition, trade availability and consistency. Else, trade latency and consistency
- With N replicas, R reads and W writes, **R + W > N** gives overlapping quorums under suitable assumptions
- Quorum overlap alone does not guarantee linearizability

## AWS and GCP

| Service | Consistency to know |
|---|---|
| AWS DynamoDB | Eventually or strongly consistent reads, depending on operation and table setup |
| AWS S3 | Strong read-after-write consistency |
| GCP Spanner | External consistency with its default serializable isolation |
| GCP Cloud Storage | Strong consistency for object operations |
| GCP Bigtable | Depends on replication and routing |

## Examples

**Python: check quorum overlap**

```python
def overlaps(n, r, w):
    return r + w > n

print(overlaps(3, 2, 2), overlaps(3, 1, 1))
```

**Output:** True False

**Python: stale replica read**

```python
primary = {"city": "Lisbon", "version": 2}
replica = {"city": "Porto", "version": 1}
required_version = 2
source = replica if replica["version"] >= required_version else primary
print(source["city"])
```

**Output:** Lisbon. The client avoids a replica older than its own write.

**Python: last write wins can lose intent**

```python
updates = [(100, {"cart": ["book"]}), (101, {"cart": ["pen"]})]
print(max(updates, key=lambda update: update[0])[1])
```

**Output:** {'cart': ['pen']}. The book is lost, so a merge rule may be better.

**Python: merge grow-only counters**

```python
replica_a = {"a": 3, "b": 1}
replica_b = {"a": 2, "b": 4}
merged = {node: max(replica_a[node], replica_b[node]) for node in replica_a}
print(sum(merged.values()))
```

**Output:** 7

## Common Pitfalls

- Describing CAP as "pick any two" at all times
- Confusing CAP and ACID consistency
- Assuming eventual means a known number of seconds
- Labeling an entire configurable database CP or AP

## Interview Questions

**1. What does CAP really say?**

During a partition, choose whether affected operations remain available or linearizable.

**2. What is eventual consistency?**

Replicas converge if updates stop, but reads may be stale before that.

**3. What does PACELC add?**

The latency and consistency trade-off when no partition exists.

## Links

- Distributed Systems Basics
- Replication
