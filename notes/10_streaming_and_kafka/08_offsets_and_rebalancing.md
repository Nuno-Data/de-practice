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

## Deep Dive

**The bookmark**

An offset is a number in one partition, and a commit is a bookmark for a group. The bookmark says where to continue, not what was done. All questions about loss and repetition come from the distance between the two.

**Positions with similar names**

| Name | Meaning |
|---|---|
| Log start | Oldest retained record |
| Committed | Where the group would restart |
| Position | Next record this consumer will read |
| High watermark | Up to which consumers may read |
| Last stable offset | Limit for read_committed |
| Log end | Next to be written |

Lag is usually log end minus committed. With transactions, read_committed consumers are limited by the last stable offset, so an open transaction looks like lag.

**Gaps are normal**

Offsets in a partition increase, but not always by one: compaction, transaction markers and aborted records leave gaps. A program that checks offset equals previous plus one to detect loss is wrong.

**Why rebalances happen**

A member joins, leaves, or is considered dead. Subscriptions or the number of partitions change. Each deployment of 10 instances one by one may cause 20 rebalances.

**Eager and cooperative**

Eager: everyone gives up everything, then partitions are distributed again. Everything stops. Cooperative: only partitions that move are taken away. The newer protocol lets the broker coordinate assignment incrementally, with less stopping. Know whether your client uses it, and that changing strategy needs a rolling procedure.

**Static membership**

With a fixed group.instance.id, an instance that restarts within the session timeout receives its partitions back without a rebalance. Very useful for stateful applications on Kubernetes. The price is that a truly dead instance is noticed later.

**Revoked and lost**

Revoked: you still own the partition for a moment, so finish and commit. Lost: somebody else may already own it, so do not commit or write. Treating lost as revoked lets a zombie write. With external state use a fencing number: each new owner has a higher generation, and the store rejects lower ones.

**State must move too**

In Kafka Streams or your own cache, moving a partition means restoring its state, which can take minutes or hours. Standby replicas keep a copy ready. This is why rebalances in stateful applications are feared.

**Resetting offsets**

To replay, stop the group, reset to a time, offset or beginning, with a dry run first, and start. Before doing it ask: are the writes idempotent? Will emails be sent again? Is the data still retained? Can the target take the load? Often it is safer to use a new group with a new output and switch afterwards.

**Reset by time**

Time lookup uses the record timestamp. If producers set event time in odd order, a reset to 10:00 can include or miss records. Go further back and rely on idempotency.

**Offset retention**

Positions of inactive groups expire after some days. A consumer that reads once per month loses its bookmark. Store positions yourself, or run it more often.

**External offset storage**

Storing offsets with results, in one database transaction, gives an exactly-once effect. Disable automatic commits, and on assignment seek to the stored positions. Monitoring tools that read Kafka's commits then show nothing, so publish lag yourself.

**Fencing an old owner**

```python
class Store:
    def __init__(self):
        self.generation, self.rows = 0, []
    def write(self, generation, row):
        if generation < self.generation:
            return "fenced"
        self.generation = generation
        self.rows.append(row)
        return "ok"

store = Store()
print(store.write(1, "a"), store.write(2, "b"), store.write(1, "c"), store.rows)
```

**Output:** ok ok fenced ['a', 'b']

**How much moves?**

```python
def moved(old, new):
    return sum(old[p] != new[p] for p in old)

old = {p: p % 3 for p in range(12)}
round_robin = {p: p % 4 for p in range(12)}
sticky = {p: (3 if p in (0, 1, 2) else old[p]) for p in range(12)}
print(moved(old, round_robin), moved(old, sticky))
```

**Output:** 9 3. Both give three partitions to each of four members, but the sticky assignment moves only what is necessary.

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

## Interview Answers in Depth

**What is a rebalance, and how do you reduce its effect?**

**Strong answer:** The redistribution of partitions in a group when members or topics change. I use cooperative or broker-coordinated assignment, static membership, proper shutdown, suitable timeouts, standby state and gradual deployments. I commit on revocation and do not write after loss.

**You deployed a bug that processed two hours wrongly. How do you replay?**

**Strong answer:** I fix the code, check retention, and identify the start by time with a margin. I prefer a new group writing to a separate table, compare and switch. If I reset the existing group, I stop it, do a dry run, and make sure that writes are idempotent and external effects are disabled.

**Trap:** resetting to earliest in production without thinking about side effects.

**Consumer lag is 0 but users miss data. How is that possible?**

**Strong answer:** Offsets were committed before processing, records were filtered or sent to a dead letter, the reset rule skipped data, the producer lost them, or the wrong topic is read. I reconcile counts by key and time from source to sink.

## Links

- Delivery Semantics
- Operations, Monitoring and Consumer Lag
