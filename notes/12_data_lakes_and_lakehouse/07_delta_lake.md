# Delta Lake

## Summary

Delta Lake adds an **ordered transaction log** over data files. It supports commits, schema checks, row changes and earlier table versions.

## Key Concepts

| Feature | Purpose |
|---|---|
| _delta_log | Records commits |
| Checkpoint | Speeds log reading |
| Schema enforcement | Rejects incompatible writes |
| MERGE | Updates and inserts by key |
| OPTIMIZE | Improves file layout |
| VACUUM | Removes eligible old files |

- Table features can require compatible readers and writers
- Vacuum can remove files needed for older versions

## Deep Dive

**Open the log**

In _delta_log are files 00000000000000000000.json and so on. Each line is an action: commitInfo, protocol, metaData, add with path, size, partition values and statistics, and remove. The reader loads the latest checkpoint and later JSON files, and gets the active files. If you can describe that from memory you answer most Delta questions.

**What a commit does**

Write data files first, invisible. Then try to create the next log number. If another writer took it, read its commit, check whether it conflicts with what you read, and if not, try the next number. This is optimistic concurrency. Two appends do not conflict. Two merges that touch the same files do.

**Checkpoints**

By default after a number of commits, traditionally 10, the state is written as Parquet so readers need not replay thousands of JSON files. Log entries are kept for 30 days by default. Data files removed by commits are kept until VACUUM, 7 days by default.

**Time travel needs both**

To read version 5 you need the log up to 5 and its data files. VACUUM with 7 days removes files, so version 5 can appear in history and fail to read. History is therefore not a promise of readability. VACUUM with zero retention can break running readers. The safety check exists for this. Do not turn it off casually.

**Statistics and skipping**

Min, max, null count for the first 32 columns by default. Columns after that, or long strings, do not help skipping. Put filter columns early or configure the statistics columns. This is a detail which solves real cases.

**MERGE in detail**

Step one finds files with matching rows (join of source and target). Step two rewrites those files. If matches are spread over all files, everything is rewritten. Improve by adding a partition or cluster predicate in the ON condition, reducing the source, clustering on the key, and enabling deletion vectors. Multiple source rows matching one target row raise an error: deduplicate first.

**Deletion vectors**

Instead of rewriting a file to delete one row, Delta stores a small bitmap of deleted positions. Writes become fast, reads apply the bitmap, later compaction cleans. For privacy deletion the data is still physically there until the files are rewritten (REORG purge) and vacuumed. Excellent interview detail.

**Schema rules**

Enforcement rejects unknown columns and bad types. Evolution with merge schema adds columns. Renaming or dropping without rewriting needs column mapping, which raises the protocol. Type widening is limited. Constraints (NOT NULL, CHECK) are enforced on write, unlike primary keys.

**Change data feed**

When enabled, Delta records row changes with insert, update preimage, postimage and delete. Downstream reads changes between versions. It is not available for versions before you enabled it. Alternative: append-only tables can be streamed directly.

**OPTIMIZE, Z-order, liquid clustering**

OPTIMIZE packs files. ZORDER also arranges them by columns. Liquid clustering replaces partitions and Z-order for new tables: keys can change, and clustering is incremental. Managed Databricks tables can choose with predictive optimization. Outside Databricks check what your version supports.

**Generated columns and partitions**

A generated column such as order_date from ordered_at lets Delta derive partition filters from timestamp filters, similar to hidden partitioning, when the expression is supported.

**Read the log yourself**

```python
import json, tempfile
from pathlib import Path
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1, 2]}))
    DeltaTable(folder).delete("id = 1")
    for file in sorted(Path(folder, "_delta_log").glob("*.json")):
        actions = [next(iter(json.loads(line))) for line in file.read_text().splitlines()]
        print(file.stem[-2:], actions.count("add"), actions.count("remove"))
```

**Output:** 00 1 0, then 01 1 1. The delete removed one file and added its rewritten version.

**Duplicate source keys make MERGE fail**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1], "city": ["Porto"]}))
    source = pa.table({"id": [1, 1], "city": ["Faro", "Braga"]})
    try:
        DeltaTable(folder).merge(source, "t.id = s.id", source_alias="s", target_alias="t").when_matched_update_all().execute()
        print("merged", DeltaTable(folder).to_pyarrow_table(engine="datafusion").num_rows)
    except Exception as e:
        print("error")
```

**Output:** error

## AWS and GCP

| Use | AWS | GCP |
|---|---|---|
| Spark | EMR, Glue | Managed Service for Apache Spark |
| Python | S3-compatible delta-rs setup | Cloud Storage-compatible delta-rs setup |
| Managed Databricks | Databricks on AWS | Databricks on GCP |

## Examples

**Python: append and read a version**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    write_deltalake(folder, pa.table({"id": [2]}), mode="append")
    current, old = DeltaTable(folder), DeltaTable(folder, version=0)
    print(current.version(), current.to_pyarrow_table(engine="datafusion").num_rows, old.to_pyarrow_table(engine="datafusion").num_rows)
```

**Output:** 1 2 1

**Python: merge changes**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1, 2], "city": ["Porto", "Faro"]}))
    changes = pa.table({"id": [2, 3], "city": ["Braga", "Lisbon"]})
    table = DeltaTable(folder)
    (
        table.merge(changes, predicate="t.id = s.id", source_alias="s", target_alias="t")
        .when_matched_update_all()
        .when_not_matched_insert_all()
        .execute()
    )
    rows = DeltaTable(folder).to_pyarrow_table(engine="datafusion").to_pylist()
    print(sorted((row["id"], row["city"]) for row in rows))
```

**Output:** [(1, 'Porto'), (2, 'Braga'), (3, 'Lisbon')]

**Python: reject a wrong schema**

```python
import tempfile
import pyarrow as pa
from deltalake import write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    try:
        write_deltalake(folder, pa.table({"other": ["x"]}), mode="append")
    except Exception:
        print("rejected")
```

**Output:** rejected

**Python: add a nullable column deliberately**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    write_deltalake(folder, pa.table({"id": [2], "city": ["Porto"]}), mode="append", schema_mode="merge")
    rows = DeltaTable(folder).to_pyarrow_table(engine="datafusion").to_pylist()
    print(sorted((row["id"], row["city"]) for row in rows))
```

**Output:** [(1, None), (2, 'Porto')]

**Spark SQL**

```text
MERGE INTO lake.orders AS t
USING changes AS s
ON t.id = s.id
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

SELECT * FROM lake.orders VERSION AS OF 3;
```

## Common Pitfalls

- Running vacuum without considering history and readers
- Merging duplicate source keys
- Allowing automatic schema changes everywhere
- Editing Parquet or log files directly

## Interview Questions

**1. What is the Delta log?**

The ordered record of table changes and active files.

**2. What does schema enforcement do?**

It rejects writes that do not match allowed table rules.

**3. What can vacuum break?**

Access to older versions or readers that still need removed files.

## Interview Answers in Depth

**How does Delta Lake provide ACID on object storage?**

**Strong answer:** Data files are immutable and invisible until a numbered log entry names them. Creating the next entry is atomic, so readers see the old or new list. Concurrent writers use optimistic concurrency with conflict checks. Durability comes from the store. The scope is one table.

**Follow-up: what if two writers append?** Both succeed, one after re-checking with the next number.

**A MERGE takes two hours. What do you do?**

**Strong answer:** Metrics: files scanned, files rewritten, rows changed. I deduplicate and shrink the source, add a predicate that limits target files, cluster on the key, enable deletion vectors, check skew and file sizes. If most files change daily, replacing partitions may be better.

**Explain VACUUM and its danger.**

**Strong answer:** It removes unreferenced files older than the retention. It ends time travel for those versions and can break long readers or jobs if too short. I keep retention above the longest query and recovery need.

**Trap:** using VACUUM as the first step for a privacy deletion, without purging deletion vectors.

## Links

- Delta Lake on Databricks
- MERGE and Upserts
