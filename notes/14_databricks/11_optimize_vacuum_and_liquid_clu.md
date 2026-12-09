# OPTIMIZE, VACUUM and Liquid Clustering

## Summary

OPTIMIZE improves table files, VACUUM removes eligible old files, and liquid clustering organizes data by selected keys. Balance **query benefit, maintenance and history**.

## Key Concepts

| Feature | Purpose |
|---|---|
| OPTIMIZE | Compact or cluster files |
| VACUUM | Remove files past retention |
| Liquid clustering | Flexible data organization |
| Predictive optimization | Managed maintenance where enabled |
| Statistics | Help skipping and planning |

- Do not shorten vacuum retention without assessing readers and recovery
- Clustering keys should match common access patterns

## Deep Dive

**Three different jobs**

OPTIMIZE: better files for reading. VACUUM: delete files no longer needed. ANALYZE: statistics for planning. They have different costs and risks. Reading is faster after the first, storage is smaller after the second, plans better after the third. Mixing them is a common confusion.

**OPTIMIZE details**

Packs small files up to about a target size (1 GB at most by default for the command, with automatic tuning by table size). It is idempotent: running again without new data does nothing. It commits a new version, so time travel continues and old files remain. Run it on recent partitions with WHERE, if partitioned.

**Z-order**

Arranges data by several columns within the optimized files. Each run can rewrite much. It is not incremental in the same sense as clustering: new data is unordered until the next run. Two or three columns at most, since effect is divided.

**Liquid clustering**

CLUSTER BY (a, b) on the table. Data written is grouped, OPTIMIZE clusters only what needs it. Keys can change by ALTER TABLE, and old data stays until it is rewritten (OPTIMIZE FULL). No partition folders, so no explosion of partitions and no skewed folders. Up to four keys. CLUSTER BY AUTO lets the platform choose from query history on managed tables. It cannot be combined with partitioning or Z-order on one table. For new tables it is the recommended default, and partitions remain for very large tables with strict lifecycle by date.

**Choosing keys**

Columns most used in filters and joins, with high number of values. If two columns are correlated (order_date and order_month), choose one. Look at query history instead of opinions.

**VACUUM details**

Removes files that are not referenced and older than the retention, 7 days by default. It lists the directory, which is slow for millions of files. VACUUM LITE uses the log rather than listing. DRY RUN shows what would go. It does not remove rows from current files, and log files are cleaned differently.

**Consequences of a short retention**

Time travel ends, clones and long readers fail, streaming consumers that are behind fail, change feed files disappear. Set the retention to the maximum of recovery time, longest job and slowest consumer. For a table with 30 percent rewritten per day, 30 days retention stores 9 times the table. So decide with numbers.

**Predictive optimization**

For managed tables the platform runs OPTIMIZE, VACUUM and ANALYZE when it judges them useful, billed as serverless. Compare against your own schedule, and do not run both. Verify in system tables what it did and what it cost.

**Privacy deletion completely**

DELETE marks rows (deletion vectors). REORG TABLE ... APPLY (PURGE) rewrites files. VACUUM after the retention deletes old ones. Also the change feed, clones, shared copies, bronze, checkpoints and backups. Give the date when all are gone.

**Symptoms and diagnosis**

Many files small: writer. Files good, pruning bad: clustering. Planning slow: too many versions or files. Storage large: retention. Merge slow: key not clustered or files too large.

**Retention as a decision**

```python
def choose_retention(recovery_days, longest_job_h, slowest_consumer_h, table_tb, rewritten):
    days = max(recovery_days, longest_job_h / 24, slowest_consumer_h / 24)
    return days, round(table_tb * rewritten * days, 1)

print(choose_retention(7, 30, 72, 2, 0.3), choose_retention(30, 30, 72, 2, 0.3))
```

**Output:** (7, 4.2) (30, 18.0). Days and extra TB for a 2 TB table.

**Sorting by one column helps that column only**

```python
import random

random.seed(1)
rows = [(random.randrange(100), random.randrange(100)) for _ in range(10_000)]

def files_read(files, col, value):
    return sum(min(r[col] for r in f) <= value <= max(r[col] for r in f) for f in files)

by_a = sorted(rows)
sorted_files = [by_a[i:i + 500] for i in range(0, len(by_a), 500)]
groups = {}
for a, b in rows:
    groups.setdefault((a // 25, b // 20), []).append((a, b))
clustered = list(groups.values())
print(len(sorted_files), [files_read(sorted_files, c, 42) for c in (0, 1)])
print(len(clustered), [files_read(clustered, c, 42) for c in (0, 1)])
```

**Output:** 20 [1, 20], then 20 [5, 4]. A full sort is perfect for the first column and useless for the second. Grouping by both, similar to the idea of clustering, skips most files for either.

## AWS and GCP

| Maintenance | AWS alternative | GCP alternative |
|---|---|---|
| Iceberg tables | S3 Tables, Glue optimizers | Lakehouse or Spark maintenance by table type |
| Warehouse tables | Redshift automatic maintenance | BigQuery managed storage and clustering |

## Examples

**Python: compact a real Delta table**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    for number in range(6):
        write_deltalake(folder, pa.table({"id": [number]}), mode="append")
    table = DeltaTable(folder)
    before = len(table.file_uris())
    table.optimize.compact()
    print(before, len(DeltaTable(folder).file_uris()), DeltaTable(folder).to_pyarrow_table(engine="datafusion").num_rows)
```

**Output:** 6 1 6

**Python: preview vacuum**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    write_deltalake(folder, pa.table({"id": [2]}), mode="overwrite")
    print(len(DeltaTable(folder).vacuum(dry_run=True)))
```

**Output:** 0 because the old file is within the default retention

**Python: clustering and file skipping**

```python
files = [(1, 100), (101, 200), (201, 300), (301, 400)]
print(sum(high >= 150 and low <= 180 for low, high in files), len(files))
```

**Output:** 1 4

**Databricks SQL**

```text
ALTER TABLE main.sales.orders CLUSTER BY (order_date, customer_id);
OPTIMIZE main.sales.orders;
VACUUM main.sales.orders DRY RUN;
```

## Common Pitfalls

- Vacuuming files still needed
- Optimizing after every small write
- Choosing many unused clustering keys

## Interview Questions

**1. OPTIMIZE or VACUUM?**

OPTIMIZE rewrites useful files. VACUUM removes old eligible files.

**2. What is liquid clustering?**

Flexible organization of table data by clustering keys.

**3. Why preview vacuum?**

To assess what may be removed.

## Interview Answers in Depth

**Explain OPTIMIZE, Z-order and liquid clustering.**

**Strong answer:** OPTIMIZE packs small files. Z-order also arranges rows by several columns during OPTIMIZE. Liquid clustering makes that arrangement a table property, incremental and changeable, and replaces partitions for most new tables. I choose keys from query history and measure files pruned.

**Follow-up: when still partition?** Very large tables with strict date lifecycle or partition-level operations.

**Is it safe to run VACUUM with zero hours?**

**Strong answer:** No. Active readers, writers, time travel and streams may need these files. It requires disabling a safety check. Only in an isolated case with no activity and a backup.

**Trap:** using it to solve storage cost.

**How do you prove that clustering helped?**

**Strong answer:** Same queries, cache excluded, files pruned and read, time and cost before and after, minus maintenance cost.

## Links

- The Small Files Problem and Compaction
- Retention and Deletion
