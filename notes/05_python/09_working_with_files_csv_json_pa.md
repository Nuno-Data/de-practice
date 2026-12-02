# Working with Files: CSV, JSON, Parquet

## Summary

File pipelines should control **encoding, schema, memory and partial writes**. Keep raw files unchanged where possible and publish outputs atomically.

## Key Concepts

| Format | Python tool | Good for |
|---|---|---|
| CSV | csv, pandas | Simple exchange |
| JSON and JSON Lines | json | Nested records |
| Parquet | PyArrow, pandas, Polars | Analytics |
| Compressed text | gzip | Smaller transfer |

- Use pathlib for paths
- Stream large files
- Write to a temporary file, then replace

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Object storage | S3 | Cloud Storage |
| Python client | boto3 | google-cloud-storage |
| File events | S3 events, EventBridge | Cloud Storage notifications, Eventarc |

## Examples

**Write and read CSV**

```python
import csv, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "orders.csv"
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["id", "city"])
        writer.writeheader()
        writer.writerow({"id": "001", "city": "Porto"})
    with path.open(newline="", encoding="utf-8") as file:
        print(next(csv.DictReader(file)))
```

**Output:** {'id': '001', 'city': 'Porto'}

**Stream compressed JSON Lines**

```python
import gzip, json, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "events.jsonl.gz"
    with gzip.open(path, "wt", encoding="utf-8") as file:
        for number in range(3):
            file.write(json.dumps({"id": number}) + "\n")
    with gzip.open(path, "rt", encoding="utf-8") as file:
        print(sum(json.loads(line)["id"] for line in file))
```

**Output:** 3

**Replace a file atomically**

```python
import os, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    target = Path(folder) / "result.txt"
    temporary = target.with_suffix(".tmp")
    temporary.write_text("complete", encoding="utf-8")
    os.replace(temporary, target)
    print(target.read_text(encoding="utf-8"))
```

**Output:** complete. Keep both paths on the same file system.

**Write Parquet with an explicit schema**

```python
import pyarrow as pa
import pyarrow.parquet as pq
import tempfile
from pathlib import Path

schema = pa.schema([("id", pa.string()), ("total", pa.float64())])
table = pa.Table.from_pylist([{"id": "001", "total": 20.0}], schema=schema)
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "orders.parquet"
    pq.write_table(table, path, compression="zstd")
    print(pq.read_table(path, columns=["id"]).to_pylist())
```

**Output:** [{'id': '001'}]

**Check file integrity**

```python
import hashlib, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "data.bin"
    path.write_bytes(b"abc")
    with path.open("rb") as file:
        print(hashlib.file_digest(file, "sha256").hexdigest()[:8])
```

**Output:** ba7816bf

**Upload and read cloud files (needs credentials)**

```text
import boto3
from google.cloud import storage

boto3.client("s3").upload_file("orders.parquet", "my-bucket", "orders/orders.parquet")
storage.Client().bucket("my-bucket").blob("orders/orders.parquet").upload_from_filename("orders.parquet")
```

## Common Pitfalls

- Loading huge files into memory
- Guessing identifier types
- Overwriting output before the new file is complete
- Building paths from untrusted names

## Interview Questions

**1. How do you process a huge file?**

Stream it in rows or batches, or use a parallel engine with a suitable format.

**2. Why write atomically?**

Readers see the old or complete new file, not a partial result.

**3. JSON or JSON Lines?**

JSON Lines is easier to stream because each line is a record.

## Links

- File Formats: CSV, JSON, Avro, Parquet, ORC
- File and Object Storage Ingestion
