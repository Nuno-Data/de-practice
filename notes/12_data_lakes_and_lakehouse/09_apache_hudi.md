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

## Links

- CDC Pipelines
- MERGE and Upserts
