# Open Table Formats Overview

## Summary

Open table formats add **metadata, snapshots and transactional changes** to data files. Delta Lake, Iceberg and Hudi share goals but use different designs and support.

## Key Concepts

| Feature | Delta Lake | Iceberg | Hudi |
|---|---|---|---|
| Metadata | Transaction log | Metadata and manifests | Timeline and metadata |
| Snapshot history | Yes | Yes | Yes |
| Row changes | Yes | Yes | Yes |
| Schema evolution | Yes | Yes | Yes |
| Distinct focus | Delta ecosystem | Multi-engine tables | Upserts and incremental processing |

- The catalog, table format and query engine are separate choices
- Check reader and writer feature compatibility
- Use one committed writer path for each table unless concurrency is supported

## Deep Dive

**One idea, three designs**

A table is not a folder. It is a list of files, chosen by metadata, at one moment. Changing the table means publishing a new list atomically. Everything follows: transactions (switch of list), time travel (older list), schema evolution (schema in metadata), skipping (statistics in the list), and deletes (new list without or with delete marks).

**Delta design**

A numbered sequence of JSON commits with actions: add file, remove file, metadata, protocol. The state is a replay of actions, shortened by Parquet checkpoints. A commit wins by creating the next number, which requires put-if-absent. Simple to understand, and you can read the log by eye.

**Iceberg design**

A tree: the catalog points to a metadata file, which lists snapshots, each with a manifest list, pointing to manifests, pointing to data files with column statistics. A commit writes new tree parts and swaps the catalog's pointer. Planning can skip whole manifests, so it works for very large tables without listing.

**Hudi design**

A timeline of actions, record keys and indexes that map a key to a file group. Built for frequent upserts and incremental reading, with table services for compaction and clustering included. Strong when the workload is key-based change.

**Comparison by question, not by feature**

Which engines must write? Iceberg has the broadest vendor support, Delta is strongest in Databricks and Spark, Hudi is strongest in upsert-heavy Spark and Flink. Which catalog will be the authority? Which features does each engine support in the version you run? A matrix of format by engine by read, write, merge, delete and version is worth more than opinions.

**Copy on write and merge on read**

Copy on write: changing 1 row rewrites the complete file, reading is simple. Merge on read: write a small delete or change file, reading must combine. A million-row file of 256 MB with 10 changed rows: copy on write writes 256 MB, about 25 MB per row, merge on read writes kilobytes. So choose by the ratio of reads and writes and compact regularly. All three formats now offer both in some form.

**Transactions have a scope**

Generally one table per commit. Publishing fact and dimension together needs a catalog with multi-table commits, branches, or a convention such as a view switch or batch status table. Interviewers ask this, because many believe ACID means everything.

**Interoperability**

Delta UniForm can expose Iceberg metadata for Delta data. Apache XTable converts metadata between formats. The data is Parquet in all. Differences remain in deletes, types and features, so treat it as reading compatibility unless it was tested.

**Versions matter**

A table has a protocol or format version. Upgrading may exclude older readers permanently. Iceberg v2 brought row-level deletes, v3 brings deletion vectors, variant type and row lineage. Before enabling a feature, list every reader.

**Never bypass**

Deleting a Parquet file manually, writing one into the folder, or copying the folder while writers work, breaks the contract. Use the format's operations. A correct copy is a clone or a copy of a fixed snapshot.

**Table as a list of files**

```python
log = [{"add": ["a", "b"]}, {"add": ["c"], "remove": ["a"]}, {"add": ["d"], "remove": ["b", "c"]}]

def files_at(version):
    live = set()
    for commit in log[:version + 1]:
        live -= set(commit.get("remove", []))
        live |= set(commit.get("add", []))
    return sorted(live)

print([files_at(v) for v in range(3)])
```

**Output:** [['a', 'b'], ['b', 'c'], ['d']]

**Write amplification**

```python
file_mb, changed_rows, change_kb_per_row = 256, 10, 1
copy_on_write = file_mb * 1024
merge_on_read = changed_rows * change_kb_per_row
print(copy_on_write, merge_on_read, copy_on_write / changed_rows / 1024)
```

**Output:** 262144 10 25.6. KB written by each method, and MB per changed row for copy on write.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Iceberg | S3 Tables, Glue, Athena, EMR | Lakehouse, BigQuery, Spark |
| Delta | EMR, Glue and compatible engines | Spark and supported BigQuery access |
| Hudi | EMR and Glue | Spark in a compatible environment |

## Examples

**Python: a tiny table log**

```python
commits = [{"add": ["a.parquet"]}, {"add": ["b.parquet"]}, {"add": ["c.parquet"], "remove": ["a.parquet"]}]

def files(version):
    active = set()
    for commit in commits[:version + 1]:
        active |= set(commit.get("add", []))
        active -= set(commit.get("remove", []))
    return sorted(active)

print(files(0), files(2))
```

**Output:** ['a.parquet'] ['b.parquet', 'c.parquet']

**Python: a Delta table is data plus a log**

```python
import tempfile
import pyarrow as pa
from deltalake import write_deltalake
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    root = Path(folder)
    print(len(list(root.glob("*.parquet"))), [path.name for path in (root / "_delta_log").glob("*.json")])
```

**Output:** 1 data file and 00000000000000000000.json

**Python: an Iceberg table points to snapshots**

```python
import tempfile
import pyarrow as pa
from pathlib import Path
from pyiceberg.catalog.sql import SqlCatalog

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    root = Path(folder)
    catalog = SqlCatalog("lab", uri="sqlite:///" + (root / "catalog.db").as_posix(), warehouse="file://" + root.as_posix())
    catalog.create_namespace("demo")
    data = pa.table({"id": [1, 2]})
    table = catalog.create_table("demo.orders", schema=data.schema)
    table.append(data)
    table.append(data)
    print(len(table.metadata.snapshots), table.scan().to_arrow().num_rows)
```

**Output:** 2 4

## Common Pitfalls

- Comparing formats without checking engine support
- Mixing writers with incompatible features
- Editing table files directly
- Assuming a data format is also a catalog

## Interview Questions

**1. Parquet or Iceberg?**

Parquet stores data files. Iceberg manages a table over files.

**2. Delta, Iceberg or Hudi?**

Test engine support, writes, interoperability, maintenance and team fit.

**3. Why does metadata matter?**

It defines schema, active files, history and table changes.

## Interview Answers in Depth

**Why do we need table formats if we have Parquet?**

**Strong answer:** Parquet describes one file. A table needs a set of files changed atomically, with schema, history, row changes, concurrent writers and statistics for skipping. Formats provide this through metadata on ordinary object storage.

**Trap:** comparing Parquet with Delta as alternatives. Delta uses Parquet.

**Delta, Iceberg or Hudi?**

**Strong answer:** I decide by engines, catalog, write pattern and team. Mostly Databricks: Delta. Several engines and vendors: Iceberg. Heavy keyed upserts with Spark or Flink: consider Hudi. I verify features per engine version and test the hardest operation, usually concurrent merge.

**Follow-up: can we change later?** Yes, with metadata conversion or a rewrite, but it is a migration, so I keep business logic independent of it.

**Copy on write or merge on read?**

**Strong answer:** Copy on write for read-heavy and rare changes. Merge on read for frequent small changes with regular compaction. I measure write amplification and read time.

## Links

- File Formats: CSV, JSON, Avro, Parquet, ORC
- Catalogs and Metastores
