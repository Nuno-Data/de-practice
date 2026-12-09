# Storage Layout Optimization

## Summary

How data is laid out decides how much must be read. Use **columnar formats** (Parquet, ORC, table formats on top), **partition** on a low-cardinality column that queries filter on, **cluster or sort** within partitions, keep files around **128 MB to 1 GB**, and **compact** small files regularly.

## Key Concepts

| Technique | What it does | Good for |
|---|---|---|
| Columnar format | Reads only needed columns, compresses well | Analytics |
| Partitioning | One folder or segment per value, whole partitions skipped | Date filters, low-cardinality columns |
| Clustering or sorting | Similar values stored together, min and max per file or block | High-cardinality filters |
| Z-order and liquid clustering | Multi-column clustering | Filters on several columns |
| Compaction | Merges small files into large ones | Streaming and frequent small writes |
| Compression codec | Snappy for speed, Zstd for size | Trade CPU for storage and I/O |
| Statistics | Min and max, row counts per file | Data skipping |

**Choosing a partition column**

- Filtered in most queries, usually a date
- Low cardinality: each partition should hold at least about 1 GB in total
- Never a high-cardinality key such as user_id

**Small files**

- Thousands of tiny files mean slow listing, many tasks and poor compression
- Fix by writing fewer, larger files and by scheduled compaction

## Deep Dive

**Layout decides the minimum work**

No query optimizer can skip data that the layout does not let it skip. Columnar formats let the engine read only the needed columns; partitioning lets it skip whole folders; sorting and clustering create tight min and max ranges per file or row group so it can skip blocks; file sizes decide how many tasks and requests are needed. Choosing a layout is therefore designing for the most common queries.

**Columnar formats in practice**

Parquet stores data in row groups, each with column chunks, pages, and statistics (min, max, null count). Dictionary and run-length encoding compress repeated values very well, which is why sorting by a low-cardinality column can shrink files a lot. Table formats such as Iceberg and Delta add a metadata layer with file-level statistics, so the engine can skip files without opening them.

**Partitioning trade-offs**

Partition on what almost every query filters on, usually event date. Too many partitions create small files and slow planning; too few give no pruning. A common target is partitions of at least around 1 GB, and files of 128 MB to 1 GB inside them. Iceberg's hidden partitioning stores transforms such as days(ts) or bucket(16, id), so users filter on the real column and the table can change its partition scheme later without rewriting queries.

**Clustering and sorting**

For high-cardinality filter columns such as customer_id or tenant, sort or cluster within partitions. Z-ordering and Hilbert curves interleave several columns so filters on any of them skip data, at the cost of weaker skipping on each. Delta liquid clustering, BigQuery clustering and Snowflake automatic clustering maintain this for you, which costs compute in the background.

**Small files and compaction**

Streaming jobs and frequent micro-batches write many small files. Each file means listing calls, open requests, task overhead and per-file metadata. Schedule compaction (OPTIMIZE in Delta, rewrite_data_files in Iceberg), use optimized writes, and set a target file size. Also expire old snapshots and remove orphan files, or storage grows silently.

**Compression codecs**

Snappy is fast to compress and decompress; Zstd gives noticeably smaller files at a moderate CPU cost and is a common default now. Gzip files of CSV or JSON are not splittable, so one large gzip file becomes one task: one more reason to convert raw files to Parquet early.

**Hot and cold data**

Recent data is queried often, old data rarely. Keep recent partitions in a fast, well-clustered layout and move older data to cheaper storage classes, with lifecycle rules. Deleting data you are not allowed or not required to keep is the best optimization of all.

**Sorting improves compression**

```sql
CREATE TABLE logs AS SELECT i AS id, ['GET', 'POST', 'PUT', 'DELETE'][1 + CAST(hash(i) % 4 AS INTEGER)] AS method, CAST(hash(i * 3) % 500 AS INTEGER) AS status FROM range(500000) t(i);
COPY (SELECT method, status FROM logs) TO 'unsorted.parquet' (FORMAT parquet);
COPY (SELECT method, status FROM logs ORDER BY method, status) TO 'sorted.parquet' (FORMAT parquet);
SELECT (SELECT sum(total_compressed_size) FROM parquet_metadata('sorted.parquet')) < (SELECT sum(total_compressed_size) FROM parquet_metadata('unsorted.parquet')) / 2 AS less_than_half;
```

**Result:** True. The same two columns sorted take less than half the space, because runs of equal values compress very well.

**How many files a streaming job creates**

```python
writers, triggers_per_hour, hours = 20, 60, 24
files_per_day = writers * triggers_per_hour * hours
mb_per_day = 30_000
print(files_per_day, round(mb_per_day / files_per_day, 1))
```

**Output:** 28800 1.0. One-minute triggers with 20 writers create about 29,000 files of 1 MB per day: compaction is required.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Lake layout | S3 with Iceberg or Hive partitions, Glue Data Catalog | Cloud Storage with Iceberg, BigLake tables |
| Warehouse layout | Redshift sort keys and distribution styles | BigQuery partitioning and clustering |
| Compaction | S3 Tables automatic compaction, Glue jobs | BigQuery manages storage; BigLake Iceberg maintenance |

## Examples

**SQL: partition pruning in a Hive layout**

```sql
COPY (SELECT i AS id, DATE '2026-12-01' + CAST(i % 5 AS INTEGER) AS day, i % 100 AS v FROM range(50000) t(i)) TO 'events' (FORMAT parquet, PARTITION_BY (day));
SELECT count(*) FROM read_parquet('events/*/*.parquet', hive_partitioning = true) WHERE day = '2026-12-03';
```

**Result:** 10000. Only the day=2026-12-03 folder needs to be read.

**SQL: column statistics let the engine skip row groups**

```sql
COPY (SELECT i AS id, i % 7 AS k FROM range(1000000) t(i) ORDER BY id) TO 'sorted.parquet' (FORMAT parquet, ROW_GROUP_SIZE 100000);
SELECT count(*) AS groups, min(stats_min_value), max(stats_max_value) FROM parquet_metadata('sorted.parquet') WHERE path_in_schema = 'id';
```

**Result:** (10, '0', '999999'). Ten row groups, each with its own min and max for id, so a filter like id < 50000 only needs the first group.

**Python: how many files should a partition have**

```python
import math

partition_gb = 42
target_file_mb = 512
print(math.ceil(partition_gb * 1024 / target_file_mb))
```

**Output:** 84. About 84 files of 512 MB, not 20,000 tiny files.

## Common Pitfalls

- Partitioning on a high-cardinality column
- Too many partitions with tiny files
- No compaction for streaming writes
- Sorting by a column nobody filters on

## Interview Questions

**1. How do you choose a partition column?**

One that most queries filter on, usually a date, with enough data per partition to avoid tiny files.

**2. What is the small files problem?**

Many small files cause slow listing, too many tasks and poor compression; fix with larger writes and compaction.

**3. Partitioning or clustering for customer_id?**

Clustering or sorting, because it has too many values to partition on.

## Interview Answers in Depth

**How would you lay out a 50 TB event table that is queried by date and customer?**

**Strong answer:** Parquet in an open table format, partitioned by event date (or a days transform), clustered or sorted by customer_id within each partition, with target file sizes around 256 MB to 1 GB. Streaming writes go through optimized writes, and compaction plus snapshot expiry run daily. I would check with real queries that most of them prune partitions and skip files.

**Follow-up: queries also filter by country and event type.** Use multi-column clustering (Z-order or liquid clustering), knowing that each column skips less than with a single sort key.

**Trap:** partitioning by customer_id, which creates millions of tiny partitions.

**Why does sorting make Parquet files smaller?**

**Strong answer:** Sorted columns have long runs of the same value and similar values next to each other, which run-length and dictionary encoding compress very well. It also gives narrow min and max ranges per row group, so filters can skip more.

## Links

- Folder Layout and Partitioning
- The Small Files Problem and Compaction
- File Formats: CSV, JSON, Avro, Parquet, ORC
