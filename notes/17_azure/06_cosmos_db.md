# Cosmos DB

## Summary

Azure Cosmos DB is a distributed NoSQL database. **The partition key, request units and consistency level** decide cost, scale and correctness.

## Key Concepts

| Item | Meaning |
|---|---|
| Request unit (RU) | Unit of CPU, memory and I/O. A 1 KB point read costs about 1 |
| Logical partition | All items with one key value, up to 20 GB |
| Physical partition | Up to 10,000 RU/s |
| Point read | By id and partition key, cheapest |
| Change feed | Ordered changes per partition key |
| Analytical replication | Mirroring to Fabric OneLake |
| Vector search | Similarity search on stored embeddings |

**Consistency, strongest first**

- Strong, Bounded staleness, Session (default), Consistent prefix, Eventual
- APIs: NoSQL, MongoDB, Cassandra, Gremlin, Table
- Limits here were checked at Microsoft Learn. An item can be up to 2 MB

## Deep Dive

**The mental model**

You buy request units per second. They are divided evenly over physical partitions. Each holds up to 10,000 RU/s and about 50 GB. Items are placed by the hash of the partition key. So the total capacity is only usable if the load is spread. Nearly every Cosmos DB problem is a partition key problem.

**Choosing the key**

Three tests. Many distinct values. Load evenly spread at each moment, not only in total. Present in most queries. Date fails the second test: all writes today go to one value. Customer is good for shops until one customer is 40 percent of the load. Then a synthetic key (customer plus bucket) or hierarchical keys (tenant, user, session). One logical partition holds at most 20 GB. The key cannot be changed in place: you copy to a new container, so test the choice with real data.

**Cost of operations**

A point read of 1 KB costs about 1 RU. A write costs about 5 to 10, depending on size and indexed paths. A query with partition key reads one partition. A cross-partition query asks all and costs at least a few units for each, so it gets more expensive as the container grows. Read the request charge header in development and put it in the test results. That habit shows experience.

**Indexing policy**

By default all properties are indexed: easy queries and expensive writes. Exclude paths that are never filtered, add composite indexes for filter plus order. Changing the policy rebuilds in the background using available units.

**Throughput modes**

Manual: fixed. Autoscale: between 10 percent and the maximum, billed by highest use in each hour at a higher price per unit. Serverless: pay per request, for small or irregular use. Autoscale helps spiky load. It does not help a hot partition, because the limit is per partition.

**Consistency in plain words**

Strong: always the latest, with write latency to regions. Bounded staleness: late by at most K versions or T time. Session: you see your own writes. Consistent prefix: no changes out of order. Eventual: anything, cheapest. Strong and bounded reads cost about double the RU, as they read from two replicas. Most applications are right with session. The session token must travel with the user if requests go to different servers.

**Multi-region writes**

Low latency everywhere, but conflicts. Last writer wins by timestamp, or a custom merge procedure. For counters and balances do not use last writer wins. Choose a single write region or store events.

**Change feed**

Ordered within a partition key value, at least once, processed with leases so several workers share. Latest version mode gives inserts and updates without deletes: use a soft delete flag and TTL. All versions and deletes mode needs continuous backup and has limited retention. Uses: search index, cache, lake ingestion, materialized view by another key.

**Analytics**

Do not scan production. Mirror to Fabric OneLake, or use change feed to Delta. Azure Synapse Link was the older way, so check what is recommended for new work.

**429 errors**

Status 429 is throttling, with a wait time. SDK retries by itself. A few are normal and mean you use what you bought. Many, with low average use, mean a hot partition. Look at normalized RU consumption by partition.

**Average use hides a hot partition**

```python
partitions, limit = 5, 10_000
load = [2000, 1500, 14000, 1800, 1700]
print(round(sum(load) / (partitions * limit) * 100), [round(x / limit * 100) for x in load])
```

**Output:** 42 [20, 15, 140, 18, 17]. The average is 42 percent, but one partition is over its limit.

**Synthetic key with buckets**

```python
from collections import Counter
import zlib

def key(customer, order, buckets=8):
    return f"{customer}-{zlib.crc32(str(order).encode()) % buckets}"

counts = Counter(key("big", o) for o in range(8000))
print(len(counts), max(counts.values()) < 1300)
```

**Output:** 8 True. Reading all orders of the customer now needs eight queries.

## AWS and GCP

| Need | Azure | AWS | GCP |
|---|---|---|---|
| Document and key-value | Cosmos DB | DynamoDB | Firestore |
| Change stream | Change feed | DynamoDB Streams | Firestore triggers |
| No-ETL analytics | Fabric mirroring | Zero-ETL to Redshift | BigQuery federation or export |

## Examples

**Python: how even is a partition key**

```python
from collections import Counter

orders = [{"status": "open" if i % 10 == 0 else "done", "customer": i % 200} for i in range(2000)]
for key in ("status", "customer"):
    counts = Counter(o[key] for o in orders)
    print(key, len(counts), round(max(counts.values()) / len(orders) * 100, 1))
```

**Output:** status 2 90.0, customer 200 0.5. The second number is the percent in the largest partition.

**Python: request units**

```python
reads_per_second, writes_per_second = 500, 100
read_ru, write_ru = 1, 6
print(reads_per_second * read_ru + writes_per_second * write_ru)
```

**Output:** 1100 RU/s, with illustrative costs per 1 KB item

**Python: hot partition**

```python
provisioned, partitions = 30000, 3
per_partition = provisioned / partitions
demand_on_one = 16000
print(per_partition, demand_on_one > per_partition)
```

**Output:** 10000.0 True. One partition is throttled while the container still has free units.

**Python SDK: point read and query**

```text
item = container.read_item(item="order-55", partition_key="customer-7")
rows = container.query_items(
    query="SELECT c.id, c.total FROM c WHERE c.customerId = @c",
    parameters=[{"name": "@c", "value": "customer-7"}],
    partition_key="customer-7",
)
```

## Common Pitfalls

- A partition key with few values
- Queries without the partition key
- Indexing every property of large documents
- Ignoring status 429

## Interview Questions

**1. How do you choose the partition key?**

Many values, even load and storage, present in most queries and writes.

**2. What is a request unit?**

A price in one number for a database operation, depending on size, indexing, query and consistency.

**3. Session consistency?**

A client reads its own writes within a session, at lower cost than strong.

## Interview Answers in Depth

**Cosmos DB returns 429 at 40 percent total use. What do you do?**

**Strong answer:** Check normalized consumption by physical partition. One is probably at 100 percent. Find the key value, then change the key to a synthetic or hierarchical one, cache, or reshape the query. More RU helps only briefly, as it is divided over all partitions.

**Trap:** only raising throughput.

**Design the key for orders.**

**Strong answer:** I list access patterns: get order, orders by customer. Customer ID as key, order ID as id, point read with both. If some customers are huge, hierarchical key. Orders by date for reports go to analytics through mirroring or the change feed.

**Which consistency level?**

**Strong answer:** Session by default, as users see their own writes. Strong for few critical reads in one write region, with higher latency and cost. Eventual for counters and feeds.

**Follow-up: what does session need?** The session token, kept for the user between requests.

## Links

- NoSQL Types: Key-Value, Document, Column-Family, Graph
- DynamoDB
