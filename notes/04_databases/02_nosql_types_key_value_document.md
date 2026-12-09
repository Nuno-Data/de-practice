# NoSQL Types: Key-Value, Document, Column-Family, Graph

## Summary

NoSQL databases use models other than the traditional relational table. Choose them for a **known access pattern**, not simply because data is large.

## Key Concepts

| Type | Model | Good for | Examples |
|---|---|---|---|
| Key-value | Key to value | Sessions, lookups | Redis, DynamoDB |
| Document | JSON-like document | Flexible entities | MongoDB, Firestore |
| Column-family | Rows grouped by partition and column family | High-volume known queries | Cassandra, Bigtable |
| Graph | Nodes and relationships | Connected data | Neo4j, Neptune |

- Some products support several models
- Flexible schema still needs validation and versioning
- Data is often duplicated to serve each access pattern

## Deep Dive

**Not against SQL, but against one shape for everything**

NoSQL systems appeared when companies needed more writes, more availability or more flexible data than one relational server could give at that time. They gained that by giving something up: joins, transactions across records, constraints or flexible queries. The useful question is always what was given up, and whether you need it.

**Model the query, not the entity**

In a relational design you model the facts and ask any question later. In most NoSQL databases you list the questions first, and store the data in the form in which it will be read. A new question may need a new copy of the data. That is cheap for an application with ten stable access patterns, and painful for analysts who ask something new each day.

**Key-value**

One key, one value, constant-time access. Excellent for sessions, caches, counters, feature lookup. The database does not know what is inside the value. The whole design is the key. A key such as user:42:cart gives grouping, and a time to live removes old data. Weakness: you cannot ask for all users in Porto unless you built that index yourself.

**Document**

A document keeps things together that are read together, such as an order with its items. One read gets all. Embed when the child belongs to the parent and has a limit. Reference when it is shared or unlimited. A blog post with embedded comments is good until a post gets 500,000 comments and reaches the document size limit. Flexible schema means that the schema lives in your code, and old documents keep their old form until you migrate them.

**Wide-column**

Cassandra, HBase and Bigtable divide data by a partition key and sort rows within it. Writes are extremely fast, as they go to a log and a memory table. You can read one partition, or a range within it, quickly. A query without the partition key must ask all nodes. A time series fits well: partition by device and day, sort by time. If you partition by day alone, all today's writes go to one node. If you partition by device alone, a partition grows without limit.

**Graph**

Nodes and edges, with fast traversal. Questions such as friends of friends, fraud rings, shortest paths and dependencies are natural. In SQL each step is another join, and the work grows with each. Use a graph database when relationships of variable depth are the question itself. For two fixed steps, SQL is fine.

**The comparison**

| Type | Excellent at | Weak at |
|---|---|---|
| Key-value | Lookup by key, low latency | Any other search |
| Document | Whole objects, changing form | Joins, cross-document rules |
| Wide-column | Huge writes, range in partition | Ad hoc questions |
| Graph | Variable-depth relationships | Bulk aggregation |
| Search | Text relevance, filters | Being the source of truth |
| Time series | Append, downsample, expire | Updates |
| Vector | Similar meaning | Exact answers |

Many systems belong to more than one category, and relational databases now offer JSON, vectors and text search.

**Hot keys**

All traffic for one key goes to one partition. A celebrity, a default value or the current date creates it. Adding machines does not help. Solutions: add a suffix to spread writes and combine on reading, cache, or redesign the key. Being able to see a hot key in a proposed design is a strong interview signal.

**Consistency settings**

Several systems let you choose per operation: read from one replica quickly, or from a majority safely. Know the default of the system you use, because it may return old data after a successful write.

**Denormalized copies can disagree**

If a customer's name is stored in 5,000 orders, a change must reach them all, or you decide that orders keep the name at the time. Both are valid, but it must be a decision. Use events or streams to update copies, and reconcile.

**NoSQL as a source for analytics**

Export by stream, not by scanning the live database. Expect missing fields, changing types, nested arrays and deletes. Keep the raw document, then create typed tables.

**A hot key, measured**

```python
from collections import Counter
from zlib import crc32

def spread(keys, nodes=4):
    c = Counter(crc32(k.encode()) % nodes for k in keys)
    return round(max(c.values()) / (len(keys) / nodes), 1)

by_day = ["2026-01-01"] * 8000
by_device = [f"dev{i % 500}#2026-01-01" for i in range(8000)]
print(spread(by_day), spread(by_device) < 1.3)
```

**Output:** 4.0 True. With the date as key, one of four nodes receives four times the average, that is everything.

## AWS and GCP

| Type | AWS | GCP |
|---|---|---|
| Key-value | DynamoDB, ElastiCache, MemoryDB | Bigtable, Memorystore |
| Document | DocumentDB, DynamoDB | Firestore |
| Column-family | Keyspaces | Bigtable |
| Graph | Neptune | Spanner Graph |

## Examples

**Document**

```text
{"_id": 10, "customer": {"id": 7, "name": "Ana"}, "items": [{"sku": "A1", "qty": 2}]}
```

**Python: key-value lookup by a composite key**

```python
items = {
    ("CUSTOMER#7", "ORDER#2026-01-01#10"): {"total": 50},
    ("CUSTOMER#7", "ORDER#2026-02-01#11"): {"total": 30},
    ("CUSTOMER#8", "ORDER#2026-01-03#12"): {"total": 20},
}
result = [v for (pk, sk), v in items.items()
          if pk == "CUSTOMER#7" and sk.startswith("ORDER#2026-01")]
print(result)
```

**Output:** [{'total': 50}]. A real database uses its key structure rather than scanning a dictionary.

**Python: find connections in a graph**

```python
graph = {"Ana": ["Rui"], "Rui": ["Eva"], "Eva": []}
queue, seen = ["Ana"], {"Ana"}
while queue:
    person = queue.pop(0)
    for friend in graph[person]:
        if friend not in seen:
            seen.add(friend)
            queue.append(friend)
print(sorted(seen - {"Ana"}))
```

**Output:** ['Eva', 'Rui']

**Cassandra: model for one query (CQL)**

```text
CREATE TABLE orders_by_customer (
    customer_id int,
    ordered_at timestamp,
    order_id int,
    total decimal,
    PRIMARY KEY ((customer_id), ordered_at, order_id)
) WITH CLUSTERING ORDER BY (ordered_at DESC, order_id ASC);
```

**Neo4j: friends of friends (Cypher)**

```text
MATCH (p:Person {name: 'Ana'})-[:FRIEND]->()-[:FRIEND]->(other)
RETURN DISTINCT other.name;
```

## Common Pitfalls

- Choosing NoSQL without listing queries
- Creating a hot partition key
- Letting documents grow without a limit
- Assuming every NoSQL database is eventually consistent

## Interview Questions

**1. When would you choose a document database?**

When related data is read together and its shape varies.

**2. How do you design a wide-column table?**

Start from each query, then choose partition and sort keys.

**3. Does NoSQL mean no transactions?**

No. Support and scope vary by product.

## Interview Answers in Depth

**When would you choose NoSQL?**

**Strong answer:** When access patterns are known and simple, and the need for latency, write rate, flexible documents or global availability goes beyond what a relational database gives comfortably. I check transactions, secondary queries, consistency and operations. Without such a need, I begin with a relational database.

**Trap:** because NoSQL scales and SQL does not.

**Design a key for sensor data: 100,000 devices, one reading per second.**

**Strong answer:** Reads are usually one device over a time range, so partition by device and day, and sort by time descending. At one reading per second, a partition has 86,400 rows per day, which is bounded. Writes spread over devices. For questions across all devices I stream to an analytical store. I set a time to live for raw data and keep aggregates.

**Follow-up: what if one device sends 1,000 times more?** Add an hour or bucket to its partition key.

**Embed or reference in a document database?**

**Strong answer:** Embed if data is read together, belongs to the parent, is limited in size and changes with it. Reference if it is shared, large, unlimited or updated independently. I check the document size limit and update patterns.

## Links

- Choosing a Database
- Partitioning and Sharding
