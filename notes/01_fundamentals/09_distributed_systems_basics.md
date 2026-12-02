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

## Links

- CAP Theorem and Consistency Models
- Partitioning and Sharding
- Shuffles and Data Skew
