# Cloud Storage

## Summary

Cloud Storage holds objects in buckets. Design **location, access, retention, storage class and safe writes** together.

## Key Concepts

| Feature | Purpose |
|---|---|
| Uniform bucket-level access | Consistent IAM access |
| Object versioning | Keep noncurrent versions |
| Soft delete | Recover deleted data for a period |
| Lifecycle | Change class or delete |
| Generation precondition | Prevent conflicting writes |
| Autoclass | Adjust eligible storage class |

**Storage classes**

| Class | Minimum duration |
|---|---|
| Standard | None |
| Nearline | 30 days |
| Coldline | 90 days |
| Archive | 365 days |

- Soft delete was documented with a 7-day default retention
- Early deletion and retrieval can add cost

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Object storage | S3 | Cloud Storage |
| Lifecycle | S3 Lifecycle | Object Lifecycle Management |
| Safe overwrite | S3 conditional writes | Generation preconditions |

## Examples

**Python: generation precondition (simulation)**

```python
objects = {"report.json": {"generation": 5, "value": "old"}}

def write(name, value, expected):
    current = objects.get(name, {"generation": 0})
    if current["generation"] != expected:
        return 412
    objects[name] = {"generation": expected + 1, "value": value}
    return 200

print(write("report.json", "new", 5), write("report.json", "stale", 5))
```

**Output:** 200 412

**Python: early-deletion check**

```python
minimum = {"STANDARD": 0, "NEARLINE": 30, "COLDLINE": 90, "ARCHIVE": 365}
print(max(0, minimum["COLDLINE"] - 60))
```

**Output:** 30 remaining minimum days

**Python: lifecycle policy as data**

```python
policy = {"rule": [{"action": {"type": "SetStorageClass", "storageClass": "NEARLINE"}, "condition": {"age": 30}}]}
print(policy["rule"][0]["condition"]["age"])
```

**Output:** 30

**Python client: create only if absent**

```text
from google.cloud import storage

blob = storage.Client().bucket("my-bucket").blob("raw/orders/run-1.json")
blob.upload_from_string("{}", if_generation_match=0)
```

## Common Pitfalls

- Making a data bucket public
- Moving hot data to a cold class
- Overwriting without a precondition

## Interview Questions

**1. What is a generation?**

A version identifier for an object.

**2. How do you prevent two writers colliding?**

Use generation preconditions.

**3. How do you choose a class?**

Consider access, retrieval, duration and location.

## Links

- Object Storage Basics
- File and Object Storage Ingestion
