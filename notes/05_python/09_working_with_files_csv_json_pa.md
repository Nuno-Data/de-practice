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

## Deep Dive

**A file is bytes plus a hundred assumptions**

Encoding, line endings, separators, quoting, number and date formats, time zones, null representation, header, compression, sort order and completeness. A producer makes these choices, often without knowing it. A reader must state them. Most file bugs are two sides with different silent assumptions.

**Encoding**

Text is bytes interpreted by an encoding. UTF-8 is the sensible default. On Windows, older Python versions used a local encoding unless told otherwise, so always pass encoding explicitly. A byte order mark makes the first column name start with an invisible character, so that row["id"] fails although it looks right: read with utf-8-sig. Replacing undecodable characters destroys data silently. Fail, or quarantine.

**CSV: use a parser and distrust it**

Quoted fields may contain separators and line breaks, so counting lines is not counting rows. Open with newline="" for the csv module. Declare types, especially for identifiers. Check that each row has the expected number of fields. Know the null convention: an empty field, NULL, NA or \N. The string NA is also the country code of Namibia, and some readers convert it to missing by default, a famous real bug.

**JSON**

One large array must be parsed completely, unless you use a streaming parser. JSON Lines can be read line by line and split. JSON has no date or decimal type, and numbers may lose precision above 2 to the 53 in tools that use floating point. Duplicate keys are usually accepted, and the last one wins. NaN is not valid JSON, although Python writes it by default.

**Parquet: know the structure**

Row groups hold column chunks with statistics and compression. Reading two columns of one hundred touches only those. Reading with a filter can skip row groups. Choose a row group size large enough to compress and small enough to skip, often around 100 MB or one million rows. Sorting before writing improves both compression and skipping. Parquet files are immutable: to change a row, you write a new file. And its schema belongs to each file, so a folder may contain inconsistent ones.

**Writing safely**

If your process stops halfway through a file, readers may take it as complete. Write to a temporary name in the same directory, flush, and replace. os.replace is atomic on the same file system. For object storage, uploads normally appear when complete, but a set of files needs a manifest or a table format. Verify by reading back the row count.

**Streaming and memory**

Read in chunks, transform and write in chunks. Beware of operations that need everything: sorting, global deduplication, joins. Use DuckDB or Polars in streaming mode for these, since they can use disk. A rule of thumb for pandas is that a CSV needs several times its size in memory.

**Compression**

Gzip is universal and slow to write, and a gzip file cannot be split for parallel reading. Snappy and LZ4 are fast. Zstandard offers a strong balance. Inside Parquet, compression applies per column page, so the file remains splittable. Do not compress already compressed data.

**Paths and security**

Use pathlib. Never build a path from an untrusted name without checking that the resolved result stays in the allowed folder. Archives can contain names such as ../../etc/passwd and can expand to enormous sizes. Never unpickle untrusted data: it can execute code. Limit sizes.

**Reproducible output**

Sort rows, fix column order and formats, and avoid embedding the current time. Then two runs produce identical files, and a checksum can prove that nothing changed. This makes tests and incident analysis much easier.

**The Namibia bug**

```python
import io
import pandas as pd

text = "country,total\nNA,5\nPT,7\n"
print(pd.read_csv(io.StringIO(text))["country"].isna().sum())
print(pd.read_csv(io.StringIO(text), keep_default_na=False)["country"].tolist())
print("\ufeffid".encode("utf-8").decode("utf-8-sig"))
```

**Output:** 1 missing value, then ['NA', 'PT'], then id without the invisible mark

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

## Interview Answers in Depth

**CSV or Parquet for a data lake?**

**Strong answer:** Parquet for analytics: typed, compressed, columnar, with statistics for skipping. CSV for exchange with people or simple tools. I keep the original CSV in the raw zone if that is what arrived, and convert it with an explicit schema.

**Follow-up: what about frequent small appends?** Parquet files are immutable, so I batch, or use Avro or a log, and compact later.

**How do you read a 50 GB CSV on a laptop?**

**Strong answer:** Not entirely into memory. I use DuckDB or Polars lazily, select columns, filter early, and write Parquet. With pure Python, I stream with the csv module and bounded state. I declare types and check a sample first.

**How do you make sure consumers never see a half-written file?**

**Strong answer:** Temporary name plus atomic replace on a file system. For many files, a manifest written last, or a transactional table format. Consumers read only what the manifest or table lists.

**Trap:** relying on file size not changing for a few seconds.

## Links

- File Formats: CSV, JSON, Avro, Parquet, ORC
- File and Object Storage Ingestion
