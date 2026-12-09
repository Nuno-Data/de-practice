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

## Deep Dive

**Files are messages without a protocol**

A file tells you nothing about whether it is complete, whether you have seen it, whether it replaces another one, or what its columns mean. You must add those guarantees through conventions and checks. Teams that skip this rely on luck and on file names.

**Arriving is not the same as complete**

On a file server, a large file appears in the listing while it is still being written. Good conventions are writing with a temporary name and renaming, sending a marker or manifest afterwards, or using an upload that becomes visible only when finished. Object storage helps, because an object normally becomes visible when the upload completes. But a set of ten objects can still be incomplete.

**Identity: name, version or content?**

If identity is the name, a corrected file with the same name is ignored. If it is the modification time, a copy looks new. A checksum of content recognizes the same data under another name, but a legitimate second delivery of identical content, such as two empty days, looks like a duplicate. A practical identity is path plus object version or checksum, plus the business period the file claims to cover.

**A ledger makes it reliable**

Keep a table of files seen, with version, size, checksum, time, status, rows and error. The ledger answers: what has not been processed, what failed and what was replaced. Mark a file as done in the same transaction as its data, or after it. With a ledger, reprocessing a file is an update of its status rather than an improvisation.

**Corrections and replacement**

When a partner resends January, do the rows replace or add? Ask, and design for replacement: store the file's period and version with each row, delete the rows of the earlier version and insert the new ones in one transaction. Without a file reference on rows, removing a bad file later is nearly impossible.

**Events and listings**

Object events start processing quickly. They can be duplicated, delayed or lost, and their order is not guaranteed. A periodic listing that compares storage with the ledger finds what events missed. Listing millions of objects is slow and can be costly, so use date prefixes or inventories.

**Parsing CSV is harder than it looks**

Encoding, byte order marks, separators, decimal commas, quotes inside fields, line breaks inside quoted fields, and headers that change. Splitting on commas by hand will fail. Read identifiers as text. Declare encoding and types. Check the number of columns on every row. A shifted column can pass type checks and destroy meaning, so also validate ranges and allowed values.

**Security**

Files from outside are untrusted. Limit size and compression ratio to avoid archive bombs. Never use a name inside an archive as a path without checking it. Do not deserialize formats that can execute code, such as pickle. Beware of formulas when people will open the file in a spreadsheet. Scan and isolate before processing.

**Organizing storage**

A clear layout is landing, processed, quarantine and archive, with source and date in the path. Moving objects is copy and delete, so leave raw files in place when possible and track status in the ledger. Apply lifecycle rules, and make sure that retention covers the longest possible reprocessing.

**Many small files**

A partner that sends one file per transaction gives you a million files a day. Opening each costs more than reading it. Collect them in batches, combine them into larger files in the next layer, and ask whether they can deliver differently.

**Replace a corrected file**

```sql
CREATE TABLE rows_by_file (file_name VARCHAR, version INTEGER, id INTEGER, total INTEGER);
INSERT INTO rows_by_file VALUES ('jan.csv', 1, 1, 50), ('jan.csv', 1, 2, 99), ('feb.csv', 1, 3, 10);
BEGIN;
DELETE FROM rows_by_file WHERE file_name = 'jan.csv' AND version < 2;
INSERT INTO rows_by_file VALUES ('jan.csv', 2, 1, 50), ('jan.csv', 2, 2, 20);
COMMIT;
SELECT COUNT(*) AS row_count, SUM(total) AS total FROM rows_by_file;
```

**Result:** 3 rows and 80. January was replaced as a unit and February was untouched.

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

## Interview Answers in Depth

**How do you make sure each file is processed exactly once?**

**Strong answer:** I aim for an effect of exactly once. I keep a ledger keyed by path and version or checksum, process into staging, and commit the data and the ledger status together. If I crash before the commit, the file is processed again without harm. Events trigger work, and a scheduled listing finds missed files. I define how corrected files replace earlier ones.

**Trap:** deleting or moving files as the only record of progress.

**A CSV loads without errors but totals are wrong. What might have happened?**

**Strong answer:** Shifted columns because of separators or quotes, a decimal comma, truncated file, wrong encoding, duplicate delivery, a changed column order, or rows rejected silently. I compare row and control totals with the sender, check the column count per row, and sample suspicious records.

**A partner sends personal data by SFTP. What do you consider?**

**Strong answer:** Key-based access and network limits, encryption in transit and at rest, least privilege, verified integrity, isolation of untrusted files, minimal retention, masked downstream access, audit logs, and an agreed process for corrections and deletions.

## Links

- Working with Files: CSV, JSON, Parquet
- Object Storage Basics
