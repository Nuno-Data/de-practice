# Bigtable and Firestore

## Summary

Bigtable serves high-volume data by **row key**. Firestore serves application documents. Both require access-pattern design.

## Key Concepts

| Feature | Bigtable | Firestore |
|---|---|---|
| Model | Wide column | Document |
| Main lookup | Row key or key range | Document path and indexed query |
| Strong fit | Time series and high throughput | Application data |
| Design risk | Hot row ranges | Hot documents and unsuitable queries |

- Bigtable rows are ordered by key
- Firestore indexes and transactions affect cost and behavior

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Wide column | Keyspaces, DynamoDB designs | Bigtable |
| Document | DocumentDB, DynamoDB | Firestore |

## Examples

**Python: design a Bigtable-style time key**

```python
def row_key(device, timestamp):
    return f"{device}#{9_999_999_999 - timestamp:010d}"

keys = sorted([row_key("d1", 100), row_key("d1", 200), row_key("d2", 150)])
print(keys[0] == row_key("d1", 200))
```

**Output:** True. The newest event for d1 sorts first.

**Python: prefix scan**

```python
rows = {"d1#001": 20, "d1#002": 21, "d2#001": 30}
print([value for key, value in sorted(rows.items()) if key.startswith("d1#")])
```

**Output:** [20, 21]

**Python: document update with a version (simulation)**

```python
document = {"stock": 10, "version": 1}

def update(expected, stock):
    if document["version"] != expected:
        return False
    document.update(stock=stock, version=expected + 1)
    return True

print(update(1, 9), update(1, 8), document)
```

**Output:** True False {'stock': 9, 'version': 2}

**Firestore client**

```text
from google.cloud import firestore

database = firestore.Client()
database.collection("orders").document("10").set({"status": "paid"}, merge=True)
```

## Common Pitfalls

- Starting Bigtable keys with a simple current timestamp
- Designing Firestore as relational tables
- Adding queries without checking indexes

## Interview Questions

**1. Bigtable or Firestore?**

Bigtable suits large key-based throughput. Firestore suits application documents and supported queries.

**2. What makes a good Bigtable key?**

It supports reads and distributes writes.

**3. What is a hot document?**

One receiving too much concurrent work.

## Links

- NoSQL Types: Key-Value, Document, Column-Family, Graph
- Partitioning and Sharding
