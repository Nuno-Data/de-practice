# Distributed Systems Basics

## Summary

A distributed system uses **several networked machines** to act as one system. It can add scale and resilience, but networks are unreliable and machines can fail independently.

## Key Concepts

- **Partitioning:** split data or work across machines
- **Replication:** keep copies on several machines
- **Consensus:** get nodes to agree despite failures
- **Fault tolerance:** continue or recover when something fails
- **Horizontal scaling:** add machines
- **Vertical scaling:** make one machine larger
- **Shuffle:** move data between machines, often at high cost
- **Skew:** some partitions receive much more work than others

**CAP theorem:** during a network partition, a replicated system cannot guarantee both linearizable consistency and availability for every request.

| Delivery | Meaning | Risk |
|---|---|---|
| At most once | No redelivery | Data loss |
| At least once | Retry until acknowledged | Duplicates |
| Exactly once | One effect within a defined boundary | Added complexity |

## Deep Dive

**Why distribute at all**

Three reasons: the data or load is larger than one machine, the service must survive a machine failure, or users are far apart. Each solves a problem and creates others: communication, partial failure and disagreement. If none of the three applies, one machine is faster, cheaper and simpler. Good engineers distribute reluctantly.

**Partial failure is the essence**

On one computer, a program works or crashes. In a distributed system, part fails while the rest continues, and you cannot always tell. A request without an answer has four explanations: it never arrived, it is still being processed, it was completed but the answer was lost, or the server crashed halfway. From outside, they look the same. This is why timeouts, retries and idempotency appear in every design.

**Timeouts are guesses**

Too short, and you declare healthy machines dead and create duplicates. Too long, and you wait while users suffer. Use measured latency percentiles, and combine with backoff, jitter and limits on retries. If each of three layers retries three times, one user request can become 27 calls to the bottom service, just when it is overloaded.

**Partitioning**

Splitting data lets many machines work. By range keeps neighbors together and supports scans, but new data may all go to the last range. By hash spreads evenly, but scans by range touch all partitions. A skewed key, such as one huge customer, overloads one machine, and adding machines does not help. Changing the number of partitions moves data. Consistent hashing reduces how much.

**Replication**

Copies protect against loss and serve reads. Synchronous replication waits for copies: safer and slower. Asynchronous is fast, and recent writes can be lost when the leader fails. Readers of a delayed replica may not see what they just wrote. That causes the familiar bug in which a user saves a form, and the next page shows the old value.

**Quorums**

With N copies, if a write waits for W and a read asks R, and R + W is greater than N, each read overlaps at least one copy with the latest acknowledged write. With N 3, W 2, R 2, one machine can fail. This does not solve everything: concurrent writes and failures still need versions and rules.

**CAP, stated properly**

When the network divides, a system must choose for each operation: refuse to answer, keeping consistency, or answer with possibly old data, keeping availability. Without a division it can provide both, and then the trade is between latency and consistency, which PACELC adds. You do not choose two of three on a menu, because you cannot choose that networks never fail.

**Consistency levels, from a user's view**

| Level | What the user sees |
|---|---|
| Strong | The latest write, always |
| Read your writes | Your own changes at least |
| Monotonic | Never goes back in time |
| Causal | Effects never before causes |
| Eventual | Agreement some time after writes stop |

Ask which one the business needs. A bank balance and a like counter deserve different answers.

**Consensus**

Raft and Paxos let machines agree on an order of decisions although some fail. A majority must be available, so 3 nodes tolerate 1 failure and 5 tolerate 2. Four tolerate only 1, which is why odd numbers are used. Consensus is expensive, so systems use it for metadata and leadership, not for every data byte.

**Time is not reliable**

Clocks differ between machines. Ordering events by their timestamps can be wrong. Last write wins with clocks can discard the newer value. Use versions, sequence numbers from one authority, or logical clocks when order matters.

**Distributed computation**

Moving computation to data reduces transfer. Work that needs no exchange, such as filtering, scales almost linearly. Work that needs it, such as joins and groupings, requires a shuffle, which is the dominant cost in engines like Spark. The slowest task decides the total time, so skew matters more than averages.

**Availability multiplies**

If a request needs five services in sequence, each 99.9 percent available and independent, the total is about 99.5 percent, or 44 hours of failure per year rather than 9. Adding dependencies lowers availability. Redundant copies raise it, only if they do not fail together.

**Availability and quorum**

```python
chain = 0.999 ** 5
print(round(chain, 4), round((1 - chain) * 8760), round((1 - 0.999) * 8760))

def tolerates(nodes):
    return (nodes - 1) // 2

print([tolerates(n) for n in (3, 4, 5)])
```

**Output:** 0.995 44 9, then [1, 1, 2]

**Retries multiply load**

```python
print(3 ** 3)
```

**Output:** 27 calls when three layers each make up to three attempts

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Distributed processing | EMR, Glue | Managed Service for Apache Spark, Dataflow |
| Distributed SQL | Aurora DSQL | Spanner |
| Partitioned key-value data | DynamoDB | Bigtable |
| Queues and events | SQS, SNS, Kinesis | Pub/Sub, Cloud Tasks |
| Containers | EKS, ECS | GKE, Cloud Run |

## Examples

**Counting words across a cluster:**

1. Split the text into partitions
1. Count words on each worker
1. Shuffle matching words to the same worker
1. Add the partial counts
1. Retry a failed task without restarting everything

**Idempotent write:** use order_id as a unique key so that a retry does not create a second order.

**Python: partition, count and combine**

```python
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

partitions = [["spark", "sql"], ["sql", "kafka"], ["sql"]]
with ThreadPoolExecutor() as pool:
    partial_counts = list(pool.map(Counter, partitions))
print(sum(partial_counts, Counter())["sql"])
```

**Output:** 3. The threads only imitate separate workers.

**Python: stable partitioning by key**

```python
import zlib

def partition_for(key, partitions):
    return zlib.crc32(key.encode()) % partitions

assert partition_for("customer-7", 4) == partition_for("customer-7", 4)
print(0 <= partition_for("customer-7", 4) < 4)
```

**Output:** True

**Python: retry with exponential backoff and jitter**

```python
import random, time

def retry(operation, attempts=4, base=0.01):
    for attempt in range(attempts):
        try:
            return operation()
        except TimeoutError:
            if attempt == attempts - 1:
                raise
            time.sleep(random.uniform(0, base * 2 ** attempt))

calls = 0
def unstable():
    global calls
    calls += 1
    if calls < 3:
        raise TimeoutError
    return "ok"

print(retry(unstable), calls)
```

**Output:** ok 3

**SQL: an idempotent insert (SQLite and PostgreSQL)**

```sql
CREATE TABLE payments (payment_id TEXT PRIMARY KEY, amount NUMERIC);
INSERT INTO payments VALUES ('p1', 25) ON CONFLICT (payment_id) DO NOTHING;
INSERT INTO payments VALUES ('p1', 25) ON CONFLICT (payment_id) DO NOTHING;
SELECT COUNT(*) FROM payments;
```

**Result:** 1

## Common Pitfalls

- Assuming the network always works
- Treating a timeout as proof that an operation failed
- Retrying without idempotency or backoff
- Choosing a partition key that creates hot spots
- Adding a cluster when one machine is enough

## Interview Questions

**1. Why use a distributed system?**

To handle more data or traffic, or to remain available after failures.

**2. What is idempotency?**

Repeating an operation has the same final effect as performing it once.

**3. Explain CAP in practical terms.**

When nodes cannot communicate, choose whether to reject some requests or risk inconsistent responses.

**4. Why are shuffles expensive?**

They use network, disk, memory and serialization, and can expose skew.

## Interview Answers in Depth

**Explain the CAP theorem with an example.**

**Strong answer:** During a network partition a replicated system must either refuse some requests to stay consistent or answer with possibly stale data to stay available. For a payment limit I would refuse. For a product catalog I would serve slightly old data. Without partitions, the practical trade is latency against consistency.

**Trap:** pick two of three, or calling a single-node database CA and stopping.

**How do you make a retry safe?**

**Strong answer:** The operation must be idempotent: the same key produces the same effect once. I use an idempotency key, upsert or conditional write, store the result, limit retries with backoff and jitter, and retry at one layer. If the outcome is unknown, I check the state before repeating.

**One node is much slower than the others in a job. Why?**

**Strong answer:** Skewed data, a hot key, bad hardware, noisy neighbors, memory pressure or more remote reading. I compare input per task. If the data is skewed, I change the key, salt it, pre-aggregate or handle the hot key separately. If not, I look at the machine and consider speculative execution, only when tasks are safe to run twice.

**Would you use a cluster for 200 GB?**

**Strong answer:** Not automatically. One large machine with a columnar engine may be faster and cheaper. I consider growth, concurrency, time limits, availability and the team's platform, and test on real queries.

## Links

- CAP Theorem and Consistency Models
- Partitioning and Sharding
- Shuffles and Data Skew
