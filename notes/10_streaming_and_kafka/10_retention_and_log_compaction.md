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

## Deep Dive

**How long is the past available?**

Retention answers two needs. Consumers must be able to survive an outage, and you may want to replay. If retention is 24 hours and an incident begins on Friday evening, Monday morning is too late. Seven days is a sensible default, and the right number is the longest credible outage plus time to fix and to catch up.

**Catching up needs retention too**

If you are down for two days and can read at twice the speed of arrival, you need two further days to recover. During this time the oldest data continues to expire. So the needed retention is larger than the outage.

**How deletion really works**

Data is in segments. Only closed segments are deleted, and as a whole, when their newest record is older than the limit. So records live somewhat longer than configured: the limit plus the segment time. For a quiet topic with a segment of 7 days, data of a 1-day retention can stay over a week. This matters for privacy duties. Size limits apply per partition, not per topic.

**Compaction: keep the latest per key**

A compacted topic keeps at least the last value of every key. It becomes a table in log form: a new consumer can read it from the beginning and know the current state without a database. It is used for reference data, state stores, CDC and Kafka's own offsets.

**What compaction does not promise**

It runs in the background, so several values per key can be present. The active segment is not compacted. It does not give the latest value by query: you must read all. Records without a key are not allowed. Consumers still need to apply in order and overwrite.

**Tombstones**

A null value says that the key is deleted. It is kept for some time so that consumers can see it, then removed. A consumer that was offline longer than this time never sees the deletion and keeps the key for ever. So delete retention must be longer than the longest absence, or consumers rebuild from zero.

**Compaction lag and dirty ratio**

Compaction starts when enough of the log is dirty, or after a maximum lag. For privacy deletion, set a maximum time. Monitor the cleaner: a failed cleaner thread lets topics grow silently.

**delete, compact or both**

Facts such as clicks: delete. State such as customer profiles: compact. State which is valid only for a time: both. Compacting a fact topic by order ID destroys history that someone may need.

**Privacy**

Retention limits the life of personal data. For a right to erasure in long-lived topics, use a tombstone in a compacted topic, or encrypt each person's data with their own key and delete the key, called crypto-shredding. Remember copies: sinks, archives, dead letters, mirrors.

**Tiered storage**

Old segments in object storage make months of retention affordable. Reading them is slower and may be charged. It is not a lakehouse: for analytics, write tables.

**Infinite retention as an archive?**

Kafka can be the system of record, and event sourcing does that. You need schema compatibility for all the past, replay time planning and governance. Most teams are better with a limited log and an archive in open table files.

**Cost**

1,000 events per second of 1 KB for 7 days with 3 copies are 1.8 TB. For 90 days 23 TB. Compression often reduces by 3 to 5 times.

**How much retention do we need?**

```python
def needed_hours(outage, fix, speedup):
    backlog = outage + fix
    return round(backlog + backlog / (speedup - 1), 1)

print(needed_hours(48, 4, 2), needed_hours(48, 4, 5))
```

**Output:** 104.0 65.0. A conservative estimate: outage, repair and catching up at 2 or 5 times the arrival speed.

**A consumer that missed the tombstone**

```python
def rebuild(log, state=None):
    state = dict(state or {})
    for key, value in log:
        if value is None:
            state.pop(key, None)
        else:
            state[key] = value
    return state

before = rebuild([("a", 1), ("b", 2)])
compacted = [("b", 2), ("c", 3)]
print(rebuild(compacted, before), rebuild(compacted))
```

**Output:** {'a': 1, 'b': 2, 'c': 3} {'b': 2, 'c': 3}. The tombstone for a was already removed, so the old state keeps it.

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

## Interview Answers in Depth

**Retention or compaction: when do you use each?**

**Strong answer:** Retention by time or size for event history. Compaction to keep the current state by key, for tables, reference data and changelogs. Both together for state with limited life. I define tombstones and how long consumers may be absent.

**Does compaction guarantee one record per key?**

**Strong answer:** No. It guarantees that at least the latest is kept. It is asynchronous and excludes the active segment, so consumers must handle several.

**Trap:** using a compacted topic as if it were a unique-key table.

**How do you delete one person's data from Kafka?**

**Strong answer:** Short retention for raw events, tombstones with a bounded compaction lag for keyed state, crypto-shredding where events must be kept, and deletion in all downstream copies. I document the maximum time until data is gone.

**Follow-up: why can it take longer than the retention?** Deletion works by closed segments.

## Links

- Retention and Deletion
- CDC Pipelines
