# The Small Files Problem and Compaction

## Summary

Too many small files create **metadata, listing, opening and scheduling overhead**. Compaction rewrites them into fewer useful files.

## Key Concepts

| Cause | Response |
|---|---|
| Frequent micro-batches | Larger batches or compaction |
| Too many partitions | Change layout |
| High write parallelism | Coordinate output files |
| Deletes and updates | Rewrite data and delete files |

- Compaction uses compute and temporarily adds storage
- Coordinate with concurrent writers
- Choose target size from engine and workload

## Deep Dive

**Why small files hurt four times**

Listing: each must be found. Planning: each has metadata and becomes part of a task. Opening: each costs a request with tens of milliseconds and a footer. Compression: short columns compress badly, and dictionaries are repeated. A 100 GB table as 800 files of 128 MB plans in moments. As a million files of 100 KB, planning alone may take minutes and exhaust the driver's memory.

**Calculate the cause**

A streaming job with a trigger of 1 minute, 20 partitions touched and 10 writing tasks creates up to 200 files per minute, 288,000 per day. If it receives 10 GB per day, each has 35 KB. Nothing is wrong with the code. The design creates it. Changing the trigger to 10 minutes and one writer per partition gives 2,880 files of 3.5 MB, still needing compaction, and 100 times better.

**Fix the writer first**

Longer trigger, fewer tasks, repartition by partition column, optimized writes that shuffle before writing, fewer partitions. Compaction afterwards repairs what cannot be avoided. Compacting continually against a bad writer pays twice.

**What compaction does**

Select small files, read, write fewer large ones, commit a new table version that replaces them. Old files remain for old snapshots and concurrent readers until cleanup. So storage first grows. Only after expiring snapshots and removing unreferenced files do you win space.

**Conflicts**

A compaction that rewrites files while a merge changes rows in them conflicts, and one must retry. Pure appends normally do not conflict with it. Compact closed partitions (yesterday) rather than the active hour, run in small groups with partial commits, and schedule away from heavy merges. Deletion vectors and row-level tracking reduce conflicts in newer versions.

**Target size**

128 MB to 1 GB. Larger files are good for scans and bad for updates, since copy-on-write rewrites the complete file. Delta tunes by table size. A table under heavy merge may prefer 64 to 128 MB. There is no single right size.

**Bin packing or sorting**

Bin packing only joins files and is cheap. Sorting or clustering also orders the rows, costs a shuffle, and improves skipping. Bin pack often, sort less often, when queries prove a benefit.

**Delete files too**

Merge-on-read tables collect delete files or vectors. A table with perfect data files but 5,000 delete files reads slowly. Watch delete ratio, and compact when deletes exceed perhaps 10 to 20 percent of a file's rows.

**Metadata is also small files**

Thousands of commits create thousands of log entries, manifests and snapshots. Delta writes checkpoints. Iceberg needs rewrite of manifests and expiry of snapshots. Symptom: planning slow though data files are few.

**Maintenance as a schedule**

Hourly or daily: bin pack recent partitions. Daily: expire snapshots by retention. Weekly: remove orphan files older than a safe age, rewrite manifests, sort where useful. Monthly: review sizes. Alert on files per partition and median size. Managed services can do it, and you still monitor.

**Orphans need care**

An orphan is a file no metadata references, from a failed job. A job running now also has files not yet referenced. Deleting those corrupts its commit. Therefore an age of at least several days, more than your longest job.

**Where the files come from**

```python
def per_day(trigger_min, partitions, tasks, gb):
    files = 1440 // trigger_min * partitions * tasks
    return files, round(gb * 1e6 / files, 1)

print(per_day(1, 20, 10, 10), per_day(10, 20, 1, 10))
```

**Output:** (288000, 34.7) (2880, 3472.2). Files per day and average KB.

**Compaction keeps old files until cleanup**

```python
import tempfile
from pathlib import Path
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    for i in range(5):
        write_deltalake(folder, pa.table({"id": [i]}), mode="append")
    DeltaTable(folder).optimize.compact()
    table = DeltaTable(folder)
    on_disk = len(list(Path(folder).glob("*.parquet")))
    print(len(table.file_uris()), on_disk, table.version())
```

**Output:** 1 6 5. One active file, six on disk, and compaction itself is version 5.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed Iceberg maintenance | S3 Tables, Glue optimizers | Features depend on table type and Lakehouse support |
| Custom compaction | EMR, Glue, Athena where supported | Managed Service for Apache Spark |
| Monitor | Table metadata, CloudWatch | Table metadata, Cloud Monitoring |

## Examples

**Python: compact Delta files**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    for number in range(5):
        write_deltalake(folder, pa.table({"id": [number]}), mode="append")
    table = DeltaTable(folder)
    before = len(table.file_uris())
    table.optimize.compact()
    table = DeltaTable(folder)
    print(before, len(table.file_uris()), table.to_pyarrow_table(engine="datafusion").num_rows)
```

**Output:** 5 1 5. The same rows use fewer active files.

**Python: combine Parquet files**

```python
import tempfile
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    source = root / "source"
    source.mkdir()
    for number in range(4):
        pq.write_table(pa.table({"id": [number]}), source / f"{number}.parquet")
    combined = ds.dataset(source, format="parquet").to_table()
    pq.write_table(combined, root / "compacted.parquet")
    print(len(list(source.iterdir())), pq.read_metadata(root / "compacted.parquet").num_rows)
```

**Output:** 4 4. Plain files also need safe publication.

**Python: estimate target files**

```python
import math

data_gb, target_mb = 20, 512
print(math.ceil(data_gb * 1024 / target_mb))
```

**Output:** 40

**SQL: find partitions to compact**

```sql
CREATE TABLE files AS SELECT * FROM (VALUES ('d1', 2), ('d1', 3), ('d1', 4), ('d2', 300)) AS t(day, size_mb);
SELECT day, COUNT(*) AS files, AVG(size_mb) AS average_mb FROM files GROUP BY day HAVING COUNT(*) >= 3 AND AVG(size_mb) < 64;
```

**Result:** d1 has 3 files averaging 3 MB.

## Common Pitfalls

- Compacting every file after every write
- Choosing one size for every workload
- Deleting old files still needed by readers or time travel
- Ignoring the write that keeps creating small files

## Interview Questions

**1. Why are small files expensive?**

They add metadata, open operations and tasks.

**2. Does compaction change data?**

It should preserve logical rows while changing physical files.

**3. When can old files be removed?**

After retention, readers and recovery needs allow it.

## Interview Answers in Depth

**What is the small files problem and how do you solve it?**

**Strong answer:** Many tiny files multiply requests, metadata, planning and compress badly. I measure files and median size per partition, fix the writer (trigger, tasks, partitions), compact closed partitions to a target size, expire old snapshots and monitor. Sorting is a separate decision.

**Follow-up: storage grew after compaction. Why?** Old files are kept for history until retention and cleanup.

**Trap:** only "run OPTIMIZE".

**Compaction fails with conflicts. Why?**

**Strong answer:** It rewrites files that merges or deletes also changed. I limit it to inactive partitions, use smaller groups, reschedule, retry with backoff, and check whether the format supports row-level conflict resolution.

**Is it safe to delete files that no snapshot references?**

**Strong answer:** Only after a safe age, with the table's own tool, because running jobs have unpublished files and old readers may need others. I run a dry run first.

## Links

- Partitioning, Repartition and Coalesce
- Storage Layout Optimization
