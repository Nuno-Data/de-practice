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

## Deep Dive

**Start with questions, not with entities**

List access patterns with frequency and size: get order, orders of a customer newest first, open orders per warehouse. Keys are designed to answer them each with one query. If patterns are unknown or analytical, DynamoDB is the wrong choice. Saying this in the beginning is the answer interviewers want.

**Partitions by number**

A partition gives up to 3,000 read units and 1,000 write units per second, and about 10 GB. Adaptive capacity moves capacity to hot partitions and may split, but a single key cannot exceed those limits. So a "status" key with two values fails. A counter key for a viral product needs sharding: product#0 to product#9, read ten and add.

**Units**

Write: 1 KB per unit. Read: 4 KB per unit strongly consistent, 8 KB eventually consistent. Transactions cost double. A 20 KB item costs 20 write units. An item of 3 KB read eventually consistent costs 0.5. Filter expressions are applied after reading: you pay for what was read and not for what was returned. That trap is asked often.

**Single table design**

Different entities in one table with generic keys PK, SK: CUSTOMER#7 with PROFILE and ORDER#2026-01-10#55. One query returns the customer and last orders. Powerful, difficult to understand and to analyze. Use where joined access matters, separate tables otherwise. Balanced answers win.

**Indexes**

GSI: other key, eventually consistent, own capacity, copies projected attributes. A throttled GSI throttles writes on the base table. LSI: same partition key, other sort key, only at creation, 10 GB limit per key value. Sparse GSI: only items with the attribute, for example open orders. Elegant.

**Concurrency**

Conditional writes and version attribute. Transactions up to 100 items. Idempotent client token. Global tables replicate to regions, last writer wins by default, with a strongly consistent option in some configurations.

**On demand or provisioned**

On demand for unknown and spiky load. Provisioned with auto scaling for steady load, cheaper when use is good. Auto scaling reacts in minutes, so a sudden peak is throttled.

**Streams and analytics**

Streams keep 24 hours, ordered per item, for CDC by Lambda or Kinesis. Export to S3 (full or incremental) uses point-in-time recovery data without using read capacity. Zero-ETL to Redshift or others. Never scan a production table for reports: a scan of 500 GB costs about 65 million eventually consistent read units.

**TTL**

Deletes typically within a few days after expiry, so filter on read as well. The deletion appears in streams, which allows archiving.

**Backup**

Point-in-time recovery up to 35 days, restores into a new table.

**Cost of a scan**

```python
gb = 500
units = gb * 1024 * 1024 / 8
print(round(units / 1e6, 1), "million eventually consistent read units")
```

**Output:** 65.5 million eventually consistent read units, counting 500 GiB

**Filter is applied after reading**

```python
items = [{"status": "open" if i % 50 == 0 else "done", "kb": 2} for i in range(1000)]
read_units = sum(i["kb"] for i in items) / 8
returned = sum(1 for i in items if i["status"] == "open")
sparse_units = returned * 2 / 8
print(read_units, returned, sparse_units)
```

**Output:** 250.0 20 5.0. Reading all to return 20 items costs 250 units, and a sparse index about 5 in this simplified model.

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

## Interview Answers in Depth

**How do you design a DynamoDB table?**

**Strong answer:** Access patterns with rates, partition key with high and even use, sort key for ranges and order, item size, GSIs (sparse where useful), capacity mode, concurrency conditions, TTL, streams and backup. I calculate units and test a hot key.

**Follow-up: a new access pattern appears?** Add a GSI and backfill attributes, or export and serve elsewhere.

**Requests are throttled though capacity is available. Why?**

**Strong answer:** Hot partition key, GSI without enough capacity, sudden peak, large items, or table limits. Contributor Insights shows keys. I shard the key, cache, or distribute writes.

**Trap:** only raising total capacity.

**How do you analyze DynamoDB data?**

**Strong answer:** Export or stream to S3 or Redshift and query there. A scan costs capacity and affects users.

## Links

- NoSQL Types: Key-Value, Document, Column-Family, Graph
- Bigtable and Firestore
