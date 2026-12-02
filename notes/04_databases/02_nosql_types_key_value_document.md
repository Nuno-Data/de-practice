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

## Links

- Choosing a Database
- Partitioning and Sharding
