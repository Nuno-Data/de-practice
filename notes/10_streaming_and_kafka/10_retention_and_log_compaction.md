# Retention and Log Compaction

## Summary

Retention removes old log segments by time or size. **Compaction** keeps at least the latest retained value for each key, along with eligible newer records.

## Key Concepts

| Policy | Use |
|---|---|
| delete | Keep a time or size window |
| compact | Rebuild latest state by key |
| compact,delete | Combine both behaviors |
| Tombstone | Null value marking key deletion |
| Tiered storage | Keep older segments outside local disks where supported |

- Compaction is asynchronous, so duplicates can remain
- Records remain in offset order within the retained log
- Retention must cover recovery and replay needs

## AWS and GCP

| Service | Retention to review |
|---|---|
| AWS MSK | Topic policies and supported tiered storage |
| AWS Kinesis | Stream retention |
| GCP Managed Service for Apache Kafka | Topic policies and service limits |
| GCP Pub/Sub | Message retention and seek features |

## Examples

**Python: simplified compaction**

```python
log = [(0, "A", 10), (1, "B", 20), (2, "A", 30), (3, "B", None)]
latest = {}
for offset, key, value in log:
    latest[key] = (offset, value)
print(sorted((offset, key, value) for key, (offset, value) in latest.items()))
```

**Output:** [(2, 'A', 30), (3, 'B', None)]. The tombstone remains temporarily.

**Python: rebuild live state**

```python
state = {}
for key, value in [("A", 10), ("B", 20), ("A", 30), ("B", None)]:
    if value is None:
        state.pop(key, None)
    else:
        state[key] = value
print(state)
```

**Output:** {'A': 30}

**Python: estimate stored data**

```python
mb_per_second, days, replicas = 2, 7, 3
terabytes = mb_per_second * 86_400 * days * replicas / 1_000_000
print(round(terabytes, 2))
```

**Output:** 3.63 TB before compression and overhead

**Python: check replay coverage**

```python
retention_hours, outage_hours, replay_hours = 72, 24, 12
print(retention_hours > outage_hours + replay_hours)
```

**Output:** True with the example assumptions. Include a safety margin.

**Topic settings**

```text
kafka-configs.sh --bootstrap-server broker:9092 --alter --entity-type topics --entity-name orders --add-config retention.ms=604800000
kafka-configs.sh --bootstrap-server broker:9092 --alter --entity-type topics --entity-name customer-state --add-config cleanup.policy=compact
```

## Common Pitfalls

- Assuming compaction removes every duplicate immediately
- Removing tombstones before consumers see them
- Setting retention shorter than recovery time
- Using Kafka as the only long-term archive without a plan

## Interview Questions

**1. Retention or compaction?**

Retention removes old segments. Compaction keeps latest values by key.

**2. What is a tombstone?**

A record with a null value that marks deletion in a compacted topic.

**3. How long should data be retained?**

Long enough for recovery, replay, audit and business needs at an accepted cost.

## Links

- Retention and Deletion
- CDC Pipelines
