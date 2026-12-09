# Row vs Columnar Storage

## Summary

Row stores keep values from a row together. Column stores keep values from a column together. **Rows suit complete-record access, while columns suit analytical scans.**

## Key Concepts

| Aspect | Row store | Column store |
|---|---|---|
| Read one full record | Efficient | Less efficient |
| Scan few columns | Reads extra data | Efficient |
| Small updates | Efficient | Often more costly |
| Compression | Moderate | Usually strong |
| Typical use | OLTP | OLAP |

- **Zone maps** or block statistics help skip data
- **Vectorized execution** processes batches of values

## Deep Dive

**The same table, two layouts**

A disk stores a sequence of bytes. A row store writes all values of row 1, then all of row 2. A column store writes all values of column 1, then all of column 2. Nothing else differs in what you can ask. Everything differs in what is cheap.

**Arithmetic that explains it**

Take 100 million rows with 50 columns of 8 bytes. That is 40 GB. SELECT SUM(total) needs one column: 0.8 GB. A row store must read 40 GB, because the values are mixed on each page. The column store reads 0.8 GB, and after compression perhaps 0.2 GB. That is a factor of 50 to 200 before any clever execution. Now fetch one complete row by key: the row store reads one page, the column store must gather 50 pieces and decompress blocks. Here the row store wins.

**Why columns compress**

Values of one column have one type and are similar. A status column with five values needs three bits each. Sorted dates become runs: this value, 400,000 times. Dictionary, run-length, delta and bit packing use this. A row page mixes names, numbers and dates, so there is less repetition next to each other.

**Executing on compressed data**

An engine can compare a filter with the dictionary once and then test small codes, without decompressing strings. With run-length encoding it can add a value times its count. This saves processor work, not just storage.

**Vectorized execution**

A traditional row engine calls several functions per row. A vectorized engine processes a batch of perhaps 1,000 to 2,000 values from a column in a tight loop, which uses processor caches and parallel instructions well. The gain in processor time may be 10 times or more, on top of reading less.

**Zone maps and skipping**

For each block the engine keeps minimum and maximum. A filter on a date skips blocks that cannot match. This only works if rows with similar dates are stored together. Clustering, sort keys and partitions exist to create that order. Choosing them is the analytical version of choosing an index.

**Why updates are expensive**

Changing one row touches a block of every column, all compressed. So column stores write changes to a delta area or a new file, mark old rows as deleted, and merge later. Frequent single-row updates create small pieces and slow reading. Load in batches, and use MERGE with moderate frequency.

**Late materialization**

The engine first reads only the filter columns, finds which row positions qualify, and then fetches other columns only for those. It is why adding a selective filter makes a wide SELECT much cheaper, and why SELECT * is a problem: it removes the main advantage.

**Hybrids**

| Design | Idea |
|---|---|
| PAX, Parquet | Columns inside groups of rows |
| HTAP | Row store and column copy together |
| Delta store | New rows in row form, merged later |
| Covering index | A small column-like copy in a row store |

The world is less binary than the interview question suggests. Parquet is a hybrid: row groups keep related columns near each other.

**When each is wrong**

A column store under an application that reads and updates single orders has slow lookups and write conflicts. A row store under a dashboard that scans five years reads fifty times too much. Copying data from one to the other with change data capture is often the right architecture.

**Design consequences**

Wide tables are affordable in a column store, since unread columns cost almost nothing. Choose narrow types where safe. Keep high-cardinality text separate if rarely used. Avoid many tiny loads.

**Bytes read**

```python
rows, columns, width = 100_000_000, 50, 8
row_store = rows * columns * width / 1e9
column_store = rows * 1 * width / 1e9
print(row_store, column_store, round(row_store / column_store))
```

**Output:** 40.0 0.8 50

**Runs after sorting**

```python
from itertools import groupby
import random

random.seed(5)
status = [random.choice("ABCDE") for _ in range(100_000)]
runs = lambda v: sum(1 for _ in groupby(v))
print(runs(status) > 75_000, runs(sorted(status)))
```

**Output:** True 5. Sorted, the whole column is five pairs of value and count.

## AWS and GCP

| Storage | AWS | GCP |
|---|---|---|
| Row-oriented relational | RDS, Aurora | Cloud SQL |
| Columnar warehouse | Redshift | BigQuery |
| Columnar lake files | Parquet on S3 with Athena | Parquet on Cloud Storage with BigQuery |
| Operational database with columnar acceleration | Choose and test per workload | AlloyDB columnar engine |

## Examples

**Python: the same data in two layouts**

```python
rows = [(1, "Porto", 50), (2, "Porto", 30), (3, "Lisbon", 20)]
columns = {
    "id": [1, 2, 3],
    "city": ["Porto", "Porto", "Lisbon"],
    "total": [50, 30, 20],
}
print(sum(row[2] for row in rows), sum(columns["total"]))
```

**Output:** 100 100. Only the columnar version can leave other columns unread on disk.

**Python: why similar values compress**

```python
import zlib

cities = ["Porto", "Lisbon", "Faro", "Braga"] * 500
sorted_bytes = ",".join(sorted(cities)).encode()
mixed_bytes = ",".join(cities[i * 7 % len(cities)] for i in range(len(cities))).encode()
print(len(sorted_bytes) == len(mixed_bytes))
print(len(zlib.compress(sorted_bytes)) < len(sorted_bytes))
```

**Output:** True, then True

**Python: skip blocks with statistics**

```python
blocks = [{"min": 1, "max": 100}, {"min": 101, "max": 200}, {"min": 201, "max": 300}]
wanted = 150
print([i for i, b in enumerate(blocks) if b["min"] <= wanted <= b["max"]])
```

**Output:** [1]. Two of three blocks can be skipped.

**Warehouse: request only what you need**

```sql
CREATE TABLE fact_orders (order_id INTEGER, city TEXT, total REAL, notes TEXT);
INSERT INTO fact_orders VALUES (1, 'Porto', 50, 'x'), (2, 'Lisbon', 20, 'y');
SELECT city, SUM(total) FROM fact_orders GROUP BY city ORDER BY city;
```

**Result:** Lisbon 20, Porto 50. A column store does not need to read notes.

## Common Pitfalls

- Using SELECT * in a columnar warehouse
- Sending single-row updates to an analytical table
- Creating blocks or files that are too small
- Assuming columnar storage fixes poor data layout

## Interview Questions

**1. Why are column stores fast for analytics?**

They read fewer columns, skip blocks, compress well and process batches.

**2. Why are row stores good for OLTP?**

One record can be read or changed with little extra work.

**3. What is a zone map?**

Statistics such as minimum and maximum that help skip blocks.

## Interview Answers in Depth

**Why are columnar databases fast for analytics?**

**Strong answer:** They read only the needed columns, compress similar values strongly, skip blocks using minimum and maximum, and process vectors of values, sometimes directly on compressed data. For 1 of 50 columns the read is about 50 times smaller even before compression. They are weak at single-row reads and updates.

**Follow-up: what makes skipping work?** Data clustered by the filter columns.

**Would you run an application on a columnar warehouse?**

**Strong answer:** Normally not: many small reads and writes with low latency and concurrency fit a row store. I would serve from a relational or key-value database and copy to the warehouse. There are hybrid systems, but I would test them with the real concurrency.

**Why is SELECT * bad in BigQuery or Parquet?**

**Strong answer:** It reads every column, so it loses the column advantage, costs more in pricing by bytes scanned, and breaks when columns change. LIMIT does not necessarily reduce the bytes read.

**Trap:** believing LIMIT 10 makes it free.

## Links

- OLTP vs OLAP
- File Formats: CSV, JSON, Avro, Parquet, ORC
