# Object Storage Basics

## Summary

Object storage keeps data as **objects identified by keys**. It is durable and scalable, but it does not behave exactly like a local folder.

## Key Concepts

| Term | Meaning |
|---|---|
| Bucket | Object container |
| Key | Object name |
| Prefix | Beginning of a key |
| Version | Stored object revision |
| ETag | Object validator, not always a content hash |
| Storage class | Cost and access choice |
| Lifecycle rule | Moves or deletes data |

- A prefix can look like a folder
- Renaming usually means copy and delete unless the service offers another feature
- Use preconditions to avoid overwriting concurrent changes

## Deep Dive

**An object is not a file**

An object is a key, bytes and metadata, written as a whole. You cannot change 10 bytes in the middle: you write a new object. There are no real directories. The key raw/orders/2026/x.parquet is one string. A folder view is a listing by prefix and delimiter. From this follow slow "renames" and the need for table formats.

**Rename is the classic trap**

Old Hadoop jobs wrote to a temporary folder and renamed it at the end, because rename in HDFS is atomic and instant. In a flat object store a rename of 1,000 files is 1,000 copies plus 1,000 deletes, not atomic, and a reader in the middle sees half. Special committers and table formats solve it. Some newer bucket types, such as hierarchical namespaces in Cloud Storage and Azure Data Lake, do have real directory renames.

**Consistency today**

S3 has had strong read-after-write consistency, including listing, since December 2020. Cloud Storage has it too. Many old articles still describe eventual consistency, and an interviewer may test whether you are current. What you still do not have is a transaction over several objects.

**Conditional writes**

Write only if the object does not exist, or only if its version is the one I read. S3 supports such conditions (If-None-Match and If-Match) since 2024, Cloud Storage has generation preconditions. This allows two writers to race safely: one succeeds, the other receives an error and retries. Table formats use exactly this, or a catalog, to publish a commit.

**Performance model**

Every request has a latency of tens of milliseconds, while throughput in parallel is very large. So: many medium reads in parallel, not many tiny reads. 1 GB as 100,000 objects of 10 KB at 30 ms each with 50 parallel requests takes 60 seconds only in waiting. As 8 objects of 128 MB it takes a few seconds. S3 supports about 3,500 writes and 5,500 reads per second per prefix and scales by splitting prefixes, so random prefixes are rarely needed now, though a sudden peak may be throttled.

**Multipart and range reads**

Large uploads are divided into parts that can be retried. Abandoned parts are invisible and charged, so add a lifecycle rule to abort them after days. Range reads fetch only some bytes: a Parquet reader reads the footer first, then the needed column chunks. That is how column pruning works over a network.

**Durability and availability**

Eleven nines of durability means that the service is designed almost never to lose an object. It does not protect from you: a wrong delete, a bad job, a stolen key. Protection is versioning, retention lock, replication into another account, and restricted deletion. Availability is a different, lower number.

**Classes and their small print**

Cold classes have a retrieval charge, a minimum duration (30, 90, 180 days are common), sometimes a minimum size of 128 KB, and sometimes hours to restore. Moving a million objects of 5 KB to a cold class can cost more than it saves because of per-object transitions and minimum size. Compact first, then archive.

**Requests are money**

Listing and reading have prices per thousand. A job that lists 3 million objects every 5 minutes pays more for listing than storage. Table metadata that names the files removes listing. That is another benefit of formats which few candidates mention.

**Security baseline**

Block public access, separate buckets by environment and sensitivity, roles and not keys, encryption with managed keys, access logs, private network endpoints, no listing of everything, and short-lived signed URLs for external sharing. A signed URL is a bearer secret until it expires.

**Why tiny objects are slow**

```python
def wait_seconds(objects, latency_ms, parallel):
    return objects * latency_ms / 1000 / parallel

print(wait_seconds(100_000, 30, 50), wait_seconds(8, 30, 50))
```

**Output:** 60.0 0.0048

**Create only if absent**

```python
store = {}

def put_if_absent(key, value):
    if key in store:
        return False
    store[key] = value
    return True

print(put_if_absent("log/0007.json", "writer A"), put_if_absent("log/0007.json", "writer B"), store["log/0007.json"])
```

**Output:** True False writer A. The loser must read the new state and retry.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Storage | S3 | Cloud Storage |
| Access | IAM, bucket policies | IAM and bucket controls |
| Events | S3 notifications, EventBridge | Pub/Sub notifications, Eventarc |
| Encryption keys | KMS | Cloud KMS |

## Examples

**Python: keys and prefixes**

```python
keys = ["raw/orders/2026-01-01.json", "raw/orders/2026-01-02.json", "raw/customers/data.json"]
print([key for key in keys if key.startswith("raw/orders/")])
```

**Output:** two order keys

**Python: protect an overwrite with a version**

```python
objects = {"current.json": ("v1", "old")}

def put(key, value, expected):
    version = objects[key][0]
    if version != expected:
        return "precondition failed"
    objects[key] = ("v2", value)
    return "written"

print(put("current.json", "new", "v1"), put("current.json", "stale", "v1"))
```

**Output:** written precondition failed

**Python: verify content**

```python
import hashlib

sent = b"order data"
expected = hashlib.sha256(sent).hexdigest()
received = b"order data"
print(hashlib.sha256(received).hexdigest() == expected)
```

**Output:** True

**Python: lifecycle decision**

```python
def action(age, legal_hold):
    if legal_hold:
        return "keep"
    return "delete" if age > 365 else "archive" if age > 90 else "standard"

print(action(30, False), action(120, False), action(500, False), action(500, True))
```

**Output:** standard archive delete keep

**Cloud clients (need credentials)**

```text
import boto3
from google.cloud import storage

boto3.client("s3").put_object(Bucket="my-bucket", Key="raw/data.json", Body=b"{}")
storage.Client().bucket("my-bucket").blob("raw/data.json").upload_from_string("{}", if_generation_match=0)
```

## Common Pitfalls

- Making a bucket public
- Treating prefixes as real folders
- Assuming every ETag is a checksum
- Deleting current data without checking versions and holds

## Interview Questions

**1. Object or file storage?**

Object storage uses keys and APIs. File storage provides file-system behavior.

**2. How do you prevent conflicting overwrites?**

Use versions or conditional writes.

**3. How do you control storage cost?**

Use lifecycle rules, suitable classes, compaction and deletion policies.

## Interview Answers in Depth

**How is object storage different from a file system?**

**Strong answer:** Flat keys, whole-object writes, no in-place update, no general atomic rename, HTTP requests with higher latency and huge parallel throughput. It is now strongly consistent per object in the main clouds, without multi-object transactions. Table formats add that.

**Trap:** saying S3 is eventually consistent.

**Reading a table from S3 is slow. What do you check?**

**Strong answer:** Number and size of objects, listing time, column and partition pruning, parallelism, throttling errors, network region and endpoint, and compression codec. Usually too many small objects.

**Follow-up: and the bill?** Requests, retrieval from cold classes, transfer between regions, old versions and unfinished uploads.

**How do you protect a lake from accidental deletion?**

**Strong answer:** Versioning with expiry of old versions, least privilege for delete, retention lock for critical raw data, replication to a separate account, alerts on mass deletion, and a tested restore.

## Links

- File and Object Storage Ingestion
- Encryption and Key Management
