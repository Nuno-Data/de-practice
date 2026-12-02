# Offsets and Rebalancing

## Summary

An offset identifies a position in a partition. A **commit** records progress, while a **rebalance** changes which consumers own partitions.

## Key Concepts

| Term | Meaning |
|---|---|
| Record offset | Position of a record |
| Committed offset | Next position to read after recovery |
| Log end offset | Next offset to be written |
| Rebalance | Change assignments |
| Static membership | Stable consumer identity |

- Offsets are ordered within one partition only
- Commit only the end of a continuous processed range
- Handle partition loss, not only normal revocation
- Newer Kafka versions support broker-coordinated consumer rebalancing, depending on client settings

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Kafka progress | MSK consumer groups | Managed Kafka consumer groups |
| Native progress | Kinesis checkpoints | Pub/Sub acknowledgments |
| Visibility | CloudWatch and Kafka tools | Cloud Monitoring and Kafka tools |

## Examples

**Python: find the safe commit**

```python
committed, completed = 10, {10, 11, 13}
while committed in completed:
    committed += 1
print(committed)
```

**Output:** 12. Offset 13 is complete, but 12 is still missing.

**Python: calculate lag**

```python
end = {0: 120, 1: 90}
committed = {0: 110, 1: 90}
lag = {partition: end[partition] - committed[partition] for partition in end}
print(lag, sum(lag.values()))
```

**Output:** {0: 10, 1: 0} 10

**Python: compare eager and minimal movement**

```python
before = {"c1": {0, 1}, "c2": {2, 3}}
after = {"c1": {0, 1}, "c2": {2}, "c3": {3}}
moved = {p for old, parts in before.items() for p in parts if p not in after.get(old, set())}
print(sorted(moved))
```

**Output:** [3]

**SQL: store offsets with output**

```sql
CREATE TABLE output_rows (id INTEGER PRIMARY KEY, total REAL);
CREATE TABLE consumer_offsets (topic TEXT, partition_id INTEGER, next_offset INTEGER, PRIMARY KEY (topic, partition_id));
BEGIN;
INSERT INTO output_rows VALUES (10, 50) ON CONFLICT DO NOTHING;
INSERT INTO consumer_offsets VALUES ('orders', 0, 11)
ON CONFLICT (topic, partition_id) DO UPDATE SET next_offset = excluded.next_offset
WHERE excluded.next_offset > consumer_offsets.next_offset;
COMMIT;
SELECT next_offset FROM consumer_offsets;
```

**Result:** 11. Also prevent an older owner from writing after reassignment.

**Inspect and reset**

```text
kafka-consumer-groups.sh --bootstrap-server broker:9092 --describe --group orders-loader
kafka-consumer-groups.sh --bootstrap-server broker:9092 --group orders-loader --topic orders --reset-offsets --to-earliest --dry-run
```

Keep the dry run until the effect, group state and reprocessing plan are approved.

## Common Pitfalls

- Committing the highest completed offset while earlier work is unfinished
- Assuming one global topic offset
- Processing too long and losing assignment
- Resetting production offsets without an idempotent plan

## Interview Questions

**1. Does a committed offset mean last or next?**

In Kafka it represents the next record to read.

**2. What causes a rebalance?**

Membership, subscription or relevant partition changes.

**3. How do you reduce disruption?**

Use suitable assignment protocols, stable membership and timely processing.

## Links

- Delivery Semantics
- Operations, Monitoring and Consumer Lag
