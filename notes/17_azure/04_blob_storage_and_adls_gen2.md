# Blob Storage and ADLS Gen2

## Summary

Azure Data Lake Storage Gen2 is **Blob Storage with a hierarchical namespace**: real directories, atomic directory rename and POSIX-style permissions.

## Key Concepts

| Item | Purpose |
|---|---|
| Storage account | Namespace, redundancy, network and security settings |
| Container | Top level, a file system in ADLS |
| Hierarchical namespace | Real directories, set for the account |
| RBAC data role | Access for a container or account |
| ACL | Access to one directory or file |
| SAS | Signed, time-limited URL |
| Lifecycle policy | Move or delete by age |

**Access tiers (minimum retention checked at Microsoft Learn)**

| Tier | Minimum | First byte |
|---|---|---|
| Hot | None | Milliseconds |
| Cool | 30 days | Milliseconds |
| Cold | 90 days | Milliseconds |
| Archive | 180 days | Hours |

**Redundancy**

- LRS: three copies in one datacenter. ZRS: three zones. GRS: LRS plus a second region. GZRS: ZRS plus a second region
- Use the abfss address with the dfs endpoint for analytics

## Deep Dive

**What the hierarchical namespace changes**

In flat Blob Storage a directory is only text in the name. Renaming a directory with 5,000 files means 5,000 copies and deletes, and readers may see half. With hierarchical namespace a directory is an object and rename is one atomic metadata operation. Spark commit protocols and Hive-style jobs benefit. Delta and Iceberg do not depend on directory rename for their commits, but still gain from ACLs and directory operations.

**Choosing redundancy**

LRS survives disk and rack. ZRS survives a zone. GRS copies to a second region asynchronously: typically within 15 minutes, with no guarantee unless you use geo priority options. After failover the latest data can be missing. For a lake that can be rebuilt from sources, ZRS is often enough. For data that cannot be rebuilt, add a second region and test failover.

**Redundancy is not backup**

A delete is replicated to all copies. Protect with soft delete for blobs and containers, versioning, point-in-time restore, immutability policies for legal hold, and delete locks for the account. Some of these features are limited or behave differently with hierarchical namespace: check before relying on one. In a lakehouse, table time travel covers only its retention, and a vacuum can remove it.

**Access: the order**

Azure checks RBAC first. If a data role allows, ACLs are not evaluated. If no role allows, ACLs are evaluated. So a broad Storage Blob Data Reader on the container makes fine ACLs useless. ACLs need execute on every parent directory, and the read or write on the last. Access ACL is for the item, default ACL is copied to new children only. Changing it does not update existing files, you must apply recursively. A path has a limited number of ACL entries (32 access entries), so use groups.

**Account keys and SAS**

An account key is full access with no identity in logs. Disable shared keys. A user delegation SAS is signed with Entra credentials, limited in time and permission, and can be revoked by revoking delegation keys. Account SAS signed with the key is hard to revoke: rotate the key. A SAS in a URL ends in logs and chat.

**Tiers and real cost**

Cold storage is cheap per GB and expensive per read, and minimum days are charged. Moving a million small files costs a million write operations at the new tier price. Small files may cost more to move than they save. Lifecycle by last access needs access tracking enabled. Archive needs hours to rehydrate, and analytics engines cannot read it directly.

**Performance**

Requests are partitioned by account, container and path. Very high request rates to one path prefix may be throttled with 503. Spread, use larger files of 128 MB to 1 GB, and retry with backoff. Account limits for ingress and requests apply, so huge platforms use more accounts. Premium block blob gives low latency for many small operations.

**Layout**

Separate accounts or containers by zone and sensitivity: raw, curated, sandbox. Account boundaries give separate keys, network rules, redundancy and limits. Container boundaries give separate RBAC. Directories give ACL.

**Events**

Event Grid sends BlobCreated. With ADLS, listen for FlushWithClose, because creation and completion are different calls. Otherwise you may process an unfinished file. Delivery is at least once and not ordered.

**RBAC allows, so the ACL is not asked**

```python
def can_read(role_allows, acl_allows):
    return True if role_allows else acl_allows

print(can_read(True, False), can_read(False, True), can_read(False, False))
```

**Output:** True True False. The first case surprises teams that rely on ACLs.

**Is it worth moving small files**

```python
files, kb, months = 1_000_000, 50, 6
gb = files * kb / 1024 / 1024
saved = gb * (0.018 - 0.010) * months
move = files / 10_000 * 0.10
print(round(gb, 1), round(saved, 2), round(move, 2))
```

**Output:** 47.7 2.29 10.0 with invented prices: moving costs more than it saves. Compact first.

## AWS and GCP

| Need | Azure | AWS | GCP |
|---|---|---|---|
| Object storage | Blob Storage | S3 | Cloud Storage |
| Real directories | ADLS Gen2 | S3 directory buckets (limited use) | Hierarchical namespace buckets |
| Temporary URL | SAS | Presigned URL | Signed URL |

## Examples

**Python: tier by last access**

```python
def tier(days):
    return "archive" if days >= 180 else "cold" if days >= 90 else "cool" if days >= 30 else "hot"

print([tier(d) for d in (3, 45, 100, 400)])
```

**Output:** ['hot', 'cool', 'cold', 'archive']

**Python: early deletion days**

```python
minimum = {"cool": 30, "cold": 90, "archive": 180}
print(minimum["cold"] - 25)
```

**Output:** 65 days are still charged

**Python: rename cost in two namespaces (simulation)**

```python
files = 5000
flat_operations = files * 2
hierarchical_operations = 1
print(flat_operations, hierarchical_operations)
```

**Output:** 10000 1. A flat store copies and deletes every object.

**Python: ACL needs execute on parents**

```python
acl = {"/": "--x", "/raw": "--x", "/raw/orders": "r-x"}

def can_list(path):
    parents = ["/"] + ["/" + "/".join(path.strip("/").split("/")[:i]) for i in range(1, path.count("/"))]
    return all("x" in acl.get(p, "") for p in parents) and "r" in acl.get(path, "")

print(can_list("/raw/orders"), can_list("/raw"))
```

**Output:** True False

**Python SDK: upload with Entra ID**

```text
from azure.identity import DefaultAzureCredential
from azure.storage.filedatalake import DataLakeServiceClient

service = DataLakeServiceClient("https://stlakedev.dfs.core.windows.net", DefaultAzureCredential())
file = service.get_file_system_client("raw").get_file_client("orders/2026/12/01/orders.parquet")
with open("orders.parquet", "rb") as data:
    file.upload_data(data, overwrite=True)
```

## Common Pitfalls

- Using account keys in jobs
- Creating the account without hierarchical namespace for a lake
- Default ACLs expected to change existing files
- Archiving data that a job reads monthly

## Interview Questions

**1. Blob Storage or ADLS Gen2?**

ADLS Gen2 is Blob Storage with hierarchical namespace, better for analytics because of directories, rename and ACLs.

**2. RBAC or ACL?**

RBAC for broad container access by group. ACL for finer directories. An allowing RBAC role is enough, the ACL is then not checked.

**3. LRS, ZRS or GRS?**

By the failure you must survive: disk or rack, zone, region.

## Interview Answers in Depth

**How do you secure a data lake in Azure?**

**Strong answer:** Separate accounts by zone and environment, Entra ID only, shared keys disabled, RBAC by group at container and ACL where needed, private endpoints for blob and dfs, encryption with customer keys if required, soft delete and versioning where supported, logs sent to Log Analytics.

**Follow-up: user in a group still sees all directories. Why?** A container role allows, so ACLs are never evaluated.

**Is GRS a backup?**

**Strong answer:** No. It copies deletes and corruption. Backup needs versions, retention or separate copies, and a tested restore.

**Trap:** saying three copies mean no backup is needed.

**Why did an event-driven pipeline read an incomplete file?**

**Strong answer:** It reacted to create and not to flush with close, or the writer does not publish atomically. I filter the event, or write to a temporary path and rename.

## Links

- Object Storage Basics
- S3
