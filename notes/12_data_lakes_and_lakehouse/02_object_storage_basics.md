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

## Links

- File and Object Storage Ingestion
- Encryption and Key Management
