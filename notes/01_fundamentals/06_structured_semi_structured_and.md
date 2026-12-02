# Structured, Semi-Structured and Unstructured Data

## Summary

Data differs in how strongly its structure is defined. **Structured** data follows a fixed schema, **semi-structured** data carries flexible structure, and **unstructured** data has no predefined record model.

## Key Concepts

| Type | Structure | Examples | Common storage |
|---|---|---|---|
| Structured | Defined fields and types | Orders, accounts | Relational database, warehouse |
| Semi-structured | Tags, keys or nesting | JSON, XML, logs | Object storage, document database |
| Unstructured | No predefined record model | Images, audio, free text | Object storage |

- **Schema-on-write:** validate structure before storing
- **Schema-on-read:** apply structure when querying
- Unstructured files often have structured metadata, such as size and creation time
- A file format alone does not guarantee well-structured data

## AWS and GCP

| Data | AWS | GCP |
|---|---|---|
| Structured | RDS, Aurora, Redshift | Cloud SQL, AlloyDB, BigQuery |
| Semi-structured | DynamoDB, DocumentDB, Redshift SUPER | Firestore, BigQuery JSON and nested fields |
| Unstructured | S3 | Cloud Storage |
| Extract meaning | Textract, Transcribe, Rekognition | Document AI, Speech-to-Text, Vision AI |

## Examples

**A semi-structured order:**

```text
{"order_id": 1042, "customer": {"id": 7}, "items": [{"sku": "A1", "qty": 2}]}
```

**Turning it into tables:**

- **orders:** order_id, customer_id
- **order_items:** order_id, sku, qty

**Unstructured example:** keep a call recording in object storage, then store its transcript, language and duration as searchable data.

**Python: flatten nested JSON**

```python
import json

text = '{"order_id": 1042, "customer": {"id": 7}, "items": [{"sku": "A1", "qty": 2}, {"sku": "B2", "qty": 1}]}'
order = json.loads(text)
rows = [
    (order["order_id"], order["customer"]["id"], item["sku"], item["qty"])
    for item in order["items"]
]
print(rows)
```

**Output:** [(1042, 7, 'A1', 2), (1042, 7, 'B2', 1)]

**SQL: query JSON (SQLite syntax)**

```sql
CREATE TABLE raw_json (body TEXT);
INSERT INTO raw_json VALUES
    ('{"order_id":1042,"items":[{"sku":"A1","qty":2},{"sku":"B2","qty":1}]}');

SELECT
    json_extract(r.body, '$.order_id') AS order_id,
    json_extract(i.value, '$.sku') AS sku,
    json_extract(i.value, '$.qty') AS qty
FROM raw_json AS r, json_each(r.body, '$.items') AS i
ORDER BY sku;
```

**Result:** one row for A1 and one for B2. JSON functions differ between databases.

**Python: extract structure from free text**

```python
import re

note = "Customer reports order #1042 arrived late on 2026-01-05."
print(re.search(r"#(\d+)", note).group(1))
print(re.search(r"\d{4}-\d{2}-\d{2}", note).group())
```

**Output:** 1042, then 2026-01-05

## Common Pitfalls

- Calling JSON unstructured
- Flattening arrays without noticing duplicated parent rows
- Accepting schema changes silently
- Storing files without useful metadata
- Forgetting that free text and images may contain personal data

## Interview Questions

**1. Is JSON structured or unstructured?**

It is usually semi-structured because it has keys and nesting without requiring a fixed schema.

**2. What is schema-on-read?**

Applying structure when data is queried rather than when it is stored.

**3. How would you store unstructured data?**

Usually as files in object storage, with metadata in a searchable catalog or table.

**4. What can go wrong when flattening nested data?**

Rows can multiply, and totals at the parent level can be counted more than once.

## Links

- Schema Evolution
- Object Storage Basics
- NoSQL Types: Key-Value, Document, Column-Family, Graph
