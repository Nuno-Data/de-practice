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

## Deep Dive

**Design a bucket like a table**

Name, owner, purpose, location, class, access, retention, lifecycle, versioning. Separate buckets by lifecycle and sensitivity rather than one giant bucket with folders, because location, retention locks and default settings apply to the bucket.

**Location types**

Region: lowest cost and best with compute in the same place. Dual-region: two chosen regions, for availability with nearby compute. Multi-region: for distribution. A Spark job in europe-west1 reading a US bucket pays and waits. The location cannot be changed for an existing bucket simply, though relocation features exist for certain cases.

**Classes by calculation**

Archive is cheap to keep and expensive to read, with a minimum of 365 days. 1 TB stored in an archive class and read every month costs more than Standard. The example makes the comparison with illustrative prices. Autoclass decides for you and has a management fee per object, which is bad with many tiny objects.

**Consistency and preconditions**

Strong consistency for reads after writes, lists and deletes. Every object has a generation. ifGenerationMatch=0 means create only if absent. Match the known generation for a safe update. Retry after a timeout is then safe: if the first attempt succeeded, the second gets 412 and you know. Without it, a retried write may overwrite somebody else's newer one.

**Folders**

Flat namespace by default: "folders" are prefixes and renaming is copying. Hierarchical namespace buckets offer real folders with atomic rename, useful for Hadoop-style jobs. They are chosen at creation.

**Upload patterns**

Resumable uploads for large files. Parallel composite uploads are quick, but composite objects have no MD5, only CRC32C, so verification tools must support that. Write to a temporary name then rename or, better, publish a manifest listing files. Readers use the manifest only, so partial sets are never seen.

**Protection**

Soft delete keeps deleted objects for a period. Versioning keeps overwritten ones. Retention policy with lock prevents deletion even by the owner, which cannot be undone. Object holds for legal cases. Lifecycle cleans. Understand the interplay: versioning without a rule for noncurrent objects grows forever, and soft delete on a bucket with temporary Spark files may double the bill. Disable it for temporary buckets.

**Access**

Uniform bucket-level access (IAM only, no object ACLs). Public access prevention enforced by organization policy. Signed URLs for a limited time. Managed folders give IAM by prefix. Requester pays for external consumers.

**Performance**

Request rates scale automatically but need gradual ramp: start around 1,000 writes per second and double every 20 minutes. Sequential names such as timestamps concentrate load when rates are very high, so add a hash prefix. For normal pipelines it is irrelevant.

**Events**

Notifications to Pub/Sub or Eventarc, at least once and possibly out of order. Load by object name plus generation, recorded, so a repeated event does nothing.

**FUSE is not a disk**

Cloud Storage FUSE presents a bucket as files. Good for reading models or large files. Random writes, locks and databases do not work as on disk.

**Archive or Standard?**

```python
def monthly(tb, store, retrieve, reads_per_month):
    return round(tb * 1000 * (store + retrieve * reads_per_month), 2)

for reads in (0, 1):
    print(reads, monthly(1, 0.020, 0.0, reads), monthly(1, 0.0012, 0.05, reads))
```

**Output:** 0 20.0 1.2, then 1 20.0 51.2. Illustrative prices: archive wins only if it is not read.

**A safe retry with a generation condition**

```python
obj = {"generation": 0, "data": None}

def write(data, if_generation):
    if obj["generation"] != if_generation:
        return 412
    obj.update(generation=obj["generation"] + 1, data=data)
    return 200

print(write("batch-7", 0), write("batch-7", 0), obj["data"])
```

**Output:** 200 412 batch-7. The second attempt learns that the first succeeded.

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

## Interview Answers in Depth

**How do you design storage for a raw zone in GCP?**

**Strong answer:** Bucket in the same region as processing, uniform access, no public access, encryption keys as required, retention and lifecycle, versioning or soft delete by recovery need, object names by source and date, manifest for completeness, notifications recorded by generation, and labels.

**Follow-up: how does a reader know a batch is complete?** Through the manifest, written last.

**The storage bill doubled though data did not. Why?**

**Strong answer:** Noncurrent versions, soft-deleted temporary files, unfinished uploads, early deletion and retrieval from cold classes, operations on small objects or cross-region reads. I use inventory and billing by SKU.

**Trap:** moving all to Archive.

**How do you avoid overwriting by two writers?**

**Strong answer:** Generation preconditions, or unique names with a manifest. On conflict re-read, merge or fail.

## Links

- Object Storage Basics
- File and Object Storage Ingestion
