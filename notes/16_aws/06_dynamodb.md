# DynamoDB

## Summary

DynamoDB is a managed NoSQL database. Start with **access patterns**, then design partition and sort keys, indexes and item sizes.

## Key Concepts

| Feature | Purpose |
|---|---|
| Partition key | Distribute and locate data |
| Sort key | Order items within a partition key |
| GSI | Alternative access pattern |
| Conditional write | Protect concurrent changes |
| Stream | Item changes |
| TTL | Expire eligible items |

- TTL deletion is not immediate
- Queries use keys. Scans read broadly

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Serverless key-value | DynamoDB | Firestore or Bigtable by access need |
| Item changes | DynamoDB Streams | Firestore triggers, Bigtable change streams |

## Examples

**Python: query a key range**

```python
items = [
    {"pk": "CUSTOMER#7", "sk": "ORDER#2026-01-01", "total": 50},
    {"pk": "CUSTOMER#7", "sk": "PROFILE", "name": "Ana"},
    {"pk": "CUSTOMER#8", "sk": "ORDER#2026-01-02", "total": 20},
]
print([item["total"] for item in items if item["pk"] == "CUSTOMER#7" and item["sk"].startswith("ORDER#")])
```

**Output:** [50]. A real query uses keys instead of scanning this list.

**Python: conditional write (simulation)**

```python
item = {"stock": 10, "version": 1}

def update(expected, stock):
    if item["version"] != expected:
        return False
    item.update(stock=stock, version=expected + 1)
    return True

print(update(1, 9), update(1, 8), item)
```

**Output:** True False {'stock': 9, 'version': 2}

**Python: detect a hot key**

```python
from collections import Counter

requests = ["A"] * 80 + ["B"] * 10 + ["C"] * 10
key, count = Counter(requests).most_common(1)[0]
print(key, count / len(requests))
```

**Output:** A 0.8

**boto3: conditional update**

```text
import boto3

table = boto3.resource("dynamodb").Table("inventory")
table.update_item(
    Key={"pk": "PRODUCT#1"},
    UpdateExpression="SET stock = stock - :amount",
    ConditionExpression="stock >= :amount",
    ExpressionAttributeValues={":amount": 2},
)
```

## Common Pitfalls

- Designing entities before queries
- Using a hot partition key
- Scanning for normal application reads

## Interview Questions

**1. Query or scan?**

Query uses a key condition. Scan reads items broadly.

**2. What is a GSI?**

A global secondary index with another key pattern.

**3. How do you prevent lost updates?**

Use condition expressions, versions or transactions.

## Links

- NoSQL Types: Key-Value, Document, Column-Family, Graph
- Bigtable and Firestore
