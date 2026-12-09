# Apache Hudi

## Summary

Apache Hudi manages lake tables with record keys, a timeline and incremental processing. It is designed for **upserts, deletes and change-oriented pipelines**.

## Key Concepts

| Feature | Purpose |
|---|---|
| Record key | Identifies a row |
| Ordering field | Chooses a newer version |
| Timeline | Records table actions |
| Copy on Write | Rewrites data files |
| Merge on Read | Combines base and change files |
| Compaction | Turns changes into efficient base files |
| Clustering | Improves file organization |

- Copy on Write often favors reads
- Merge on Read often favors frequent writes
- Available features depend on the Hudi and engine versions

## Deep Dive

**The problem it was built for**

Uber needed to apply database changes to large tables in HDFS within minutes. Rewriting partitions every few minutes was impossible. Hudi's answer: know which file contains each key, change only that group, and let downstream read only changes. Understanding that origin explains every feature.

**Vocabulary that people find difficult**

A partition contains file groups. A file group contains file slices, one per compaction time. A slice is a base Parquet file plus log files. A record key belongs to one file group and stays there. The timeline lists actions such as commit, deltacommit, clean, compaction, clustering, rollback with their states requested, inflight and completed.

**Index: the heart**

To upsert, Hudi must find the file group of a key. Bloom index: check filters in files, good when keys relate to time. Simple index: join with keys in files. Bucket index: hash decides, no lookup, number of buckets chosen early. Record-level index in the metadata table: direct mapping, good for random updates in huge tables. Global indexes ensure uniqueness over all partitions and cost more. If you are asked about Hudi performance, talk about the index.

**Partition changes**

With a non-global index, a customer who moves from partition PT to ES exists twice, since keys are unique only within a partition. Global index, or a partition column that never changes, solves it. A classic practical error.

**Copy on write and merge on read tables**

Copy on write: each update writes a new version of the base file. Merge on read: updates go to log files and readers choose. Snapshot query merges base and logs (fresh). Read-optimized query reads only base (fast, older). Be able to say which is stale and by how much: up to the last compaction.

**Ordering field**

When two records with one key meet, the ordering field decides, for example the source sequence. Without a good one, a late old event can overwrite the new. Deletes are records too and need the same ordering.

**Compaction and services**

Inline compaction is simple and delays writing. Asynchronous keeps ingestion quick and needs another process. Cleaning removes old slices, clustering reorganizes, archiving shortens the timeline. Each has retention settings that limit incremental reads: if cleaning keeps 10 commits and your consumer sleeps through 20, it must do a full read.

**Incremental queries**

Read records changed since instant X. A downstream aggregate updates only affected groups. It gives the last state of changed records unless CDC mode is used, so a key that changed 3 times may appear once. Deletes need care.

**Concurrency**

A single writer with table services is simple. Several writers need a lock provider or the newer non-blocking concurrency in Hudi 1.x for supported cases. Two writers without this corrupt semantics.

**Operations**

Upsert: index lookup. Insert: no update, small-file handling. Bulk insert: fast first load without index lookup, sorts. Using upsert for the initial 10 TB load is slow, so use bulk insert then switch. Good detail.

**When not**

Append-only events, few updates, many engines, or a team without Spark or Flink knowledge: choose a simpler format. Hudi gives much and asks for configuration.

**Non-global keys create two rows**

```python
table = {}
for country, key, city, seq in [("PT", 1, "Porto", 1), ("ES", 1, "Madrid", 2)]:
    table[(country, key)] = (city, seq)
global_table = {}
for country, key, city, seq in [("PT", 1, "Porto", 1), ("ES", 1, "Madrid", 2)]:
    if seq > global_table.get(key, (None, 0))[1]:
        global_table[key] = (city, seq)
print(len(table), len(global_table), global_table[1][0])
```

**Output:** 2 1 Madrid

**Snapshot and read-optimized**

```python
base = {1: 10, 2: 20}
log = [(2, 25), (3, 30), (1, None)]

def snapshot(base, log):
    result = dict(base)
    for key, value in log:
        if value is None:
            result.pop(key, None)
        else:
            result[key] = value
    return result

print(snapshot(base, log), base)
```

**Output:** {2: 25, 3: 30} {1: 10, 2: 20}. The read-optimized view stays old until compaction.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Processing | EMR, Glue | Managed Service for Apache Spark with compatible dependencies |
| Storage | S3 | Cloud Storage |
| Catalog | Glue Data Catalog | Hive-compatible or supported catalog |

## Examples

**Python: upsert by record key and ordering (simulation)**

```python
target = {1: {"id": 1, "city": "Porto", "version": 1}}
changes = [{"id": 1, "city": "Lisbon", "version": 2}, {"id": 1, "city": "Old", "version": 1}, {"id": 2, "city": "Faro", "version": 1}]
for row in changes:
    old = target.get(row["id"])
    if old is None or row["version"] >= old["version"]:
        target[row["id"]] = row
print([(row["id"], row["city"]) for row in target.values()])
```

**Output:** [(1, 'Lisbon'), (2, 'Faro')]

**Python: Copy on Write versus Merge on Read (simulation)**

```python
base, changes = {1: "Porto", 2: "Faro"}, {2: "Braga"}
copy_on_write = {**base, **changes}
merge_on_read = {"base": base, "log": changes}
snapshot = {**merge_on_read["base"], **merge_on_read["log"]}
print(copy_on_write == snapshot, len(merge_on_read["log"]))
```

**Output:** True 1

**Python: incremental read by commit (simulation)**

```python
timeline = [(10, {"id": 1}), (20, {"id": 2}), (30, {"id": 3})]
print([row["id"] for commit, row in timeline if commit > 10])
```

**Output:** [2, 3]

**Spark: write a Hudi table**

```text
options = {
    "hoodie.table.name": "orders",
    "hoodie.datasource.write.recordkey.field": "id",
    "hoodie.datasource.write.precombine.field": "updated_at",
    "hoodie.datasource.write.operation": "upsert",
}
orders.write.format("hudi").options(**options).mode("append").save("s3://my-bucket/orders")
```

Configuration names vary between versions. Check the version you use.

## Common Pitfalls

- Choosing an unstable record key
- Using the wrong ordering field
- Delaying required compaction
- Assuming every query type reads unmerged changes

## Interview Questions

**1. Copy on Write or Merge on Read?**

Copy on Write rewrites files for simpler reads. Merge on Read records changes for later merging.

**2. What is a record key?**

The identifier used to match rows.

**3. When would you consider Hudi?**

For frequent keyed changes and incremental table processing.

## Interview Answers in Depth

**When would you choose Hudi?**

**Strong answer:** Frequent keyed upserts and deletes from CDC at large scale, near-real-time tables, incremental consumers, and a team using Spark or Flink. I would check index type, engine support and maintenance before choosing it above Iceberg or Delta, which now also handle row changes.

**Copy on write or merge on read in Hudi?**

**Strong answer:** Copy on write for read-heavy with moderate updates. Merge on read for frequent updates with a compaction plan. I state which query type each consumer uses and its staleness.

**Trap:** users on the read-optimized view who believe it is current.

**Duplicates appear in a Hudi table. Why?**

**Strong answer:** Non-global index and a changed partition value, a wrong record key, inserts instead of upserts, or several writers without concurrency control. I check the metadata columns for commit and file, fix the configuration and rewrite affected keys.

**Follow-up: an old value overwrote a new one.** The ordering field is missing or not monotonic.

## Links

- CDC Pipelines
- MERGE and Upserts
