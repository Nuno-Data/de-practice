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

## Deep Dive

**The schema always exists, the question is where**

Structured data has its schema in the storage system, checked on write. Semi-structured data carries names within each record, and the schema is applied on read. Unstructured data has no field structure that a query can use, so structure must be extracted. No data is without structure: a photo has width, pixels and a subject. It is just not accessible to SQL.

**Schema on write and schema on read**

Schema on write rejects bad data at the door. Errors appear early, at the producer's moment. Changes require coordination. Schema on read accepts anything. Errors appear later, in someone's query, perhaps months later. It is not freedom from schema. It moves the work from one writer to every reader. A lake full of files that each reader interprets differently is the result of forgetting this.

**JSON: the same value in many forms**

One field can be a number, a text, null, missing or an object, depending on the producer's version. Missing and null can mean different things: not sent and deliberately empty. Arrays create several rows when expanded, so totals at the parent level multiply. Number precision depends on the reader. Dates are text. Each of these has caused real incidents.

**How engines store semi-structured data**

Types such as VARIANT, SUPER, JSON or JSONB keep the flexible form with better performance than text. Some engines detect frequent paths and store them as hidden columns, so reading them is nearly as fast as a normal column. If the type of a path changes between records, that advantage can be lost. A practical rule: keep the original document, and promote to typed columns the fields that are filtered, joined, aggregated or contractually important.

**Flatten with a plan**

Decide the grain first. An order with three items and two payments, flattened with both arrays, gives six rows. Summing the item price then counts each item twice. Create one table for items and one for payments, each with the order key. This is the single most common error with JSON, and a favorite interview exercise.

**Schema drift**

Producers add, rename, remove and retype fields. Adding is usually safe. Renaming looks like one field that disappears and a new one that appears, so your column silently becomes null. Monitor the set of fields, the types and the null rate by field. A null rate that jumps from 1 percent to 100 percent is a renamed field.

**Unstructured data needs a catalog**

A folder with a million images is useless without metadata: identity, source, time, owner, type, size, checksum, permissions, and processing status. Keep the binary in object storage and the metadata in a table, connected by a stable identifier. Files and rows can become inconsistent, so check both directions: rows without a file and files without a row.

**Extraction is a probabilistic transformation**

Text recognition, transcription and language models produce output with errors and confidence. Store the model and version, the parameters, the confidence, the time and the link to the original. When the model changes, you must know which rows came from which version. Measure quality with a sample that humans label. Never overwrite the original.

**Embeddings are derived data**

A vector represents meaning as numbers so similar items are near. It belongs to one model: vectors from different models cannot be compared. If you change the model, you rebuild all vectors. If the source text is deleted, its vector must be deleted too, and permissions of the source must be applied when searching.

**A comparison to remember**

| Property | Structured | Semi-structured | Unstructured |
|---|---|---|---|
| Schema checked | On write | On read | After extraction |
| Query | SQL directly | SQL with paths | Search, models |
| Change | Coordinated | Easy, risky | Free |
| Example | Orders table | Events | Contracts, images |

Most companies need all three in one question, such as which customers with a late order complained by phone.

**The multiplication trap**

```sql
CREATE TABLE o AS SELECT 1 AS id, [10, 20, 30] AS items, ['card', 'voucher'] AS payments;
SELECT COUNT(*) AS bad_rows, SUM(item) AS bad_total
FROM (SELECT id, unnest(items) AS item, payments FROM o) CROSS JOIN unnest(payments) AS p(pay);
```

**Result:** 6 rows and a total of 120. The true total is 60.

**Detect a renamed field by its null rate**

```python
import json

lines = ['{"id": 1, "city": "Porto"}', '{"id": 2, "town": "Faro"}', '{"id": 3, "town": "Lisbon"}']
rows = [json.loads(line) for line in lines]
fields = sorted({k for r in rows for k in r})
print({f: round(sum(f not in r for r in rows) / len(rows), 2) for f in fields})
```

**Output:** {'city': 0.67, 'id': 0.0, 'town': 0.33}. The city field is disappearing while town appears.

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

## Interview Answers in Depth

**How would you model nested JSON events for analytics?**

**Strong answer:** I keep the raw document with load metadata, define the grain of each output, promote important fields to typed columns, and create child tables for arrays with the parent key and position. I monitor unknown fields, types and null rates, and I make parsing errors visible in a reject table.

**Follow-up: why not only a JSON column?** Every query repeats parsing and interpretation, types are unclear, and performance and governance are weaker.

**Trap:** expanding two arrays in one query and summing.

**Schema on read or schema on write?**

**Strong answer:** I use both. Raw zones accept what arrives, so nothing is lost. Trusted layers enforce types, keys and rules. The boundary between them is explicit and monitored.

**How do you manage millions of PDF documents for search?**

**Strong answer:** Originals in object storage, metadata and permissions in tables, an idempotent extraction pipeline keyed by checksum and extractor version, quality sampling, and an index for text or vectors with the same access rules. I plan for reprocessing when the extractor changes, and for deletion across all derivatives.

## Links

- Schema Evolution
- Object Storage Basics
- NoSQL Types: Key-Value, Document, Column-Family, Graph
