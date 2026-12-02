# File and Object Storage Ingestion

## Summary

Files may arrive late, twice, incomplete or with the wrong schema. Track **file identity and processing state**, and publish only complete data.

## Key Concepts

| Check | Example |
|---|---|
| Identity | Path, version, size and checksum |
| Completeness | Manifest or final rename |
| Schema | Expected columns and types |
| Duplicate | Ledger of processed versions |
| Lifecycle | Landing, quarantine and archive |

- Object stores use keys rather than normal folder operations
- Event notifications can be duplicated, so consumers must be idempotent
- Do not assume events arrive in order

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Object storage | S3 | Cloud Storage |
| Notifications | S3 Event Notifications, EventBridge | Pub/Sub notifications, Eventarc |
| Queue | SQS | Pub/Sub, Cloud Tasks |
| Catalog | Glue Data Catalog | Lakehouse runtime catalog, Knowledge Catalog |

## Examples

**Python: detect changed content**

```python
import hashlib, tempfile
from pathlib import Path

def checksum(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "orders.csv"
    path.write_text("id,total\n1,20\n", encoding="utf-8")
    first = checksum(path)
    path.write_text("id,total\n1,30\n", encoding="utf-8")
    print(first != checksum(path))
```

**Output:** True

**SQL: process each file version once**

```sql
CREATE TABLE file_ledger (path TEXT, version TEXT, status TEXT, PRIMARY KEY (path, version));
INSERT INTO file_ledger VALUES ('orders.csv', 'v1', 'done') ON CONFLICT DO NOTHING;
INSERT INTO file_ledger VALUES ('orders.csv', 'v1', 'done') ON CONFLICT DO NOTHING;
INSERT INTO file_ledger VALUES ('orders.csv', 'v2', 'done') ON CONFLICT DO NOTHING;
SELECT COUNT(*) FROM file_ledger;
```

**Result:** 2. Commit data and ledger state together.

**Python: validate a header and quarantine**

```python
import csv, io

expected = ["id", "total"]
files = {"good.csv": "id,total\n1,20\n", "bad.csv": "id,amount\n2,30\n"}
result = {"load": [], "quarantine": []}
for name, text in files.items():
    header = next(csv.reader(io.StringIO(text)))
    result["load" if header == expected else "quarantine"].append(name)
print(result)
```

**Output:** {'load': ['good.csv'], 'quarantine': ['bad.csv']}

**Python: wait for every expected file**

```python
manifest = {"files": ["part-1.csv", "part-2.csv"]}
arrived = {"part-1.csv"}
missing = sorted(set(manifest["files"]) - arrived)
print(missing, not missing)
```

**Output:** ['part-2.csv'] False

**BigQuery: load only new object paths**

```text
LOAD DATA INTO staging.orders
FROM FILES (format = 'CSV', skip_leading_rows = 1, uris = ['gs://my-bucket/orders/run_id=r1/*.csv']);
```

## Common Pitfalls

- Using only a filename to detect duplicates
- Loading a file while it is still being written
- Assuming one event means one file
- Silently skipping bad files

## Interview Questions

**1. How do you avoid loading a file twice?**

Track an immutable version or checksum and make the load idempotent.

**2. How do you know a file set is complete?**

Use a manifest, agreed completion marker or atomic publication.

**3. What do you do with a bad file?**

Quarantine it with context, alert the owner and allow safe replay.

## Links

- Working with Files: CSV, JSON, Parquet
- Object Storage Basics
