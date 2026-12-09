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

## Deep Dive

**What the theorem really says**

If messages between copies can be lost, then during such a partition an operation on replicated data cannot be both always answered and always consistent with the latest write. That is all. It says nothing about normal operation, about performance, or about a single machine. Its consistency means linearizability: after a write finishes, everyone sees it, as if there were only one copy. This is not the C of ACID.

**A story that makes it clear**

Two branches of a bank share your balance of 100 euros over a line. The line breaks. You ask for 80 in Porto while your partner asks for 80 in Lisbon. If both answer, the account may go to minus 60: available, not consistent. If one refuses, you are annoyed, but the balance is right: consistent, not available. The bank may also choose a third way: allow up to 50 without contact. Real systems often make such business compromises.

**Why CA is not a choice**

Networks fail. If your data has copies on several machines, you must decide what to do when they cannot communicate. A single machine has no partition between copies, but it also has no availability if it fails.

**PACELC: the part that matters every day**

If Partition then Availability or Consistency, Else Latency or Consistency. Partitions are rare. Latency is there for every request. Waiting for a copy in another continent takes perhaps 100 milliseconds because of the speed of light. Systems that answer locally are faster and can return old data. Most of your decisions are about the second half.

**Consistency models from strong to weak**

| Model | Guarantee |
|---|---|
| Linearizable | One copy, real-time order |
| Sequential | One order for all, not real time |
| Causal | Cause before effect |
| Read your writes | You see your own changes |
| Monotonic reads | You never go back |
| Eventual | Copies agree sometime |

Between strong and eventual lie the useful ones. Many products need only that users see their own changes and never see time go back.

**How session guarantees are built**

Send a user's reads to the leader for a few seconds after writing. Or keep the version of the last write in the session, and read from a copy that has reached it. Or pin the user to one replica for monotonic reads. These are cheap compared with strong consistency for everyone.

**Conflicts**

If two copies accept writes to the same item, someone must decide. Last write wins is simple and loses data, and depends on clocks. Version vectors detect that the writes were concurrent and let the application merge. CRDTs are data types whose merges always agree, such as counters and sets. Or avoid the conflict: one owner per key.

**Quorum arithmetic and its limits**

With N 3, W 2, R 2, reads and writes overlap. With W 1 and R 1 they may not, and you get speed with possibly old data. Overlap alone is not linearizability: concurrent operations, failed writes that reached one copy, and clock-based conflict resolution can still surprise you.

**Serializable and linearizable**

Serializable concerns transactions over many items: equivalent to some order. Linearizable concerns single items and real time. Strict serializability is both. Interviewers like this difference because few candidates know it.

**In data platforms**

Eventual consistency appears as an analytical copy that is minutes behind, a search index that lacks a new item, or a cache. It is fine if people know it. Show freshness. Do not join a live system with a delayed copy and expect totals to match. For money and inventory, make the decision in the authoritative system.

**How to answer design questions**

Do not say this system is AP. Choose per operation: adding to a cart should be available, paying must be consistent, the product description may be old. State what the user sees during a partition, and how the system heals afterwards.

**Which settings overlap?**

```python
def overlap(n, w, r):
    return r + w > n

print([(w, r, overlap(3, w, r)) for w, r in [(1, 1), (2, 2), (3, 1), (1, 2)]])
```

**Output:** [(1, 1, False), (2, 2, True), (3, 1, True), (1, 2, False)]

**Last write wins loses an item, a merge does not**

```python
porto = {"items": {"book", "pen"}, "time": 10}
lisbon = {"items": {"book", "lamp"}, "time": 11}
print(sorted(max(porto, lisbon, key=lambda c: c["time"])["items"]))
print(sorted(porto["items"] | lisbon["items"]))
```

**Output:** ['book', 'lamp'], then ['book', 'lamp', 'pen']. A union cannot represent removals, so a real cart needs more.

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

## Interview Answers in Depth

**Explain CAP without saying pick two of three.**

**Strong answer:** When copies cannot communicate, each operation either waits or fails to stay consistent, or answers with data that may be old or conflict. Partitions cannot be chosen away. In normal operation the trade is latency against consistency, which PACELC states. I decide per operation according to business harm.

**Trap:** mixing it with ACID consistency.

**A user updates a profile and sees the old one. What is wrong?**

**Strong answer:** Probably a read from a delayed replica or cache. I provide read-your-writes: read from the leader for a short time, route by version, or update the cache on write. I measure replication lag. I do not send all reads to the leader unless the load permits.

**Is eventual consistency acceptable?**

**Strong answer:** Yes, if the business accepts a bounded delay, conflicts have a rule, and users know the freshness. It is not acceptable for unique allocation, limits or money unless compensation is possible. I ask how long eventually can be, and measure it.

**Follow-up: how do you test it?** Inject delays and partitions, check invariants and convergence.

## Links

- Distributed Systems Basics
- Replication
