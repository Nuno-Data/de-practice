# File Formats: CSV, JSON, Avro, Parquet, ORC

## Summary

File format affects **speed, size, compatibility and schema handling**. Text formats are easy to exchange. Avro suits record-based pipelines, while Parquet and ORC suit analytical reads.

## Key Concepts

| Format | Layout | Schema | Best for |
|---|---|---|---|
| CSV | Text rows | Not embedded | Simple exchange |
| JSON | Text, nested | Field names in data | APIs and logs |
| Avro | Binary rows | Stored in data files | Events and ingestion |
| Parquet | Binary columns | Stored in file | Analytics and data lakes |
| ORC | Binary columns | Stored in file | Analytics, especially Hive |

- **Column pruning:** read only required columns
- **Predicate pushdown:** use filters and file statistics to skip data
- **Splittable:** parts of one file can be processed in parallel
- **JSON Lines:** one JSON record per line, useful for large files

Kafka messages often store an Avro schema ID instead of the full schema.

## Deep Dive

**Two questions decide almost everything**

Do you read entire records or a few columns? And do you write one record at a time or many at once? Row formats such as CSV, JSON and Avro put a record's values together, which suits writing and transmitting. Column formats such as Parquet and ORC put a column's values together, which suits reading few columns over many rows, and compresses better because neighboring values are similar.

**Inside a Parquet file**

A file contains row groups. Each row group contains one chunk per column. Each chunk contains pages, the unit of encoding and compression. At the end is the footer, with the schema and statistics such as minimum, maximum and null count for each chunk. A reader opens the footer first, decides which row groups can contain matching rows, and reads only the needed column chunks. The footer at the end is why a file that was not completely written cannot be read at all.

**Why columns compress so well**

Dictionary encoding stores each distinct value once and then small numbers. Run-length encoding stores a repeated value with a count. Bit packing uses only as many bits as needed: 200 countries fit in 8 bits. Delta encoding stores differences, good for times and sequences. After encoding, general compression such as Snappy or Zstandard is applied. A country column with 100 million rows can shrink from about 200 MB of text to a few megabytes if the data is sorted by it.

**Skipping needs order**

Statistics help only if values are clustered. If each row group contains dates from all years, its minimum and maximum exclude nothing. Sort or cluster by the columns that people filter. The same file, sorted differently, can be read ten times faster. This is frequently the cheapest optimization available.

**Row group and file size**

Small row groups allow finer skipping and more metadata. Large ones compress better and need more memory to write. A typical target is 128 MB, or around one million rows. File sizes of 128 MB to 1 GB are common for analytics. 100,000 files of 100 KB hold just 10 GB, but the engine must open each one, read its footer, and plan it.

**Avro: built for exchange and change**

Avro is a row format with a schema written in JSON. Data is compact binary without field names. The reader uses the writer's schema and its own schema, and resolves the differences: a new field with a default works for old data, a removed field is ignored. With a schema registry, each message carries only a schema ID. That is why it is common with Kafka. It is weak for analytics because reading one column still requires decoding whole records.

**JSON and CSV: good at the border**

JSON is readable, nested and universal, and large and slow to parse. CSV is universal and without types, with every dialect different. Use them where people or external systems require it, and convert as soon as possible. Keep the original in the raw zone.

**ORC**

ORC is columnar like Parquet, with stripes, indexes and statistics, and strong in the Hive ecosystem. The technical differences are smaller than the ecosystem differences. Choose the one your engines support best, which for most new systems is Parquet.

**Table formats are another level**

Delta Lake, Iceberg and Hudi are not file formats. They add a transaction log or metadata over Parquet files, so that a set of files behaves as a table with atomic changes, time travel and schema evolution. Interviewers often check if you can separate the two levels.

**Comparison**

| Need | Format |
|---|---|
| Exchange with people | CSV |
| API and logs | JSON Lines |
| Events with evolving schema | Avro or Protobuf |
| Analytics | Parquet or ORC |
| Analytics with updates | Parquet with a table format |
| Memory exchange between tools | Arrow |

A platform normally uses several, each at its border.

**Evolution rules**

Add optional fields with defaults. Do not change the meaning of an existing field. Do not reuse a removed name with another type. In Parquet, each file has its own schema, so a folder can contain conflicting ones: a column that is an integer in January and text in February fails or gives null, depending on the engine.

**Sorting changes size and skipping**

```python
import io, random
import pyarrow as pa, pyarrow.parquet as pq

random.seed(1)
values = [random.randint(1, 1000) for _ in range(200_000)]

def stats(data):
    buf = io.BytesIO()
    pq.write_table(pa.table({"v": data}), buf, row_group_size=20_000)
    meta = pq.ParquetFile(buf).metadata
    groups = [meta.row_group(i).column(0).statistics for i in range(meta.num_row_groups)]
    return buf.tell(), sum(s.min <= 500 <= s.max for s in groups)

(size_a, read_a), (size_b, read_b) = stats(values), stats(sorted(values))
print(read_a, read_b <= 2, size_b < size_a / 5)
```

**Output:** 10 True True. Unsorted, all 10 row groups must be read. Sorted, at most 2, and the file is less than a fifth of the size.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Store files | S3 | Cloud Storage |
| Query files | Athena, Redshift Spectrum | BigQuery external tables |
| Convert formats | Glue, Athena CTAS, EMR | BigQuery, Dataflow, Managed Service for Apache Spark |
| Open table formats | Iceberg with Glue and S3 | Lakehouse (formerly BigLake) with Iceberg |

## Examples

**Convert CSV to Parquet in Python:**

```text
import pandas as pd
df = pd.read_csv("orders.csv", dtype={"postal_code": "string"})
df.to_parquet("orders.parquet", index=False)
```

pandas needs a Parquet engine such as PyArrow.

**A common pattern:** receive JSON from an API, keep the raw files, and publish cleaned data as Parquet.

**Python: protect identifiers in CSV**

```python
import csv, io

data = io.StringIO('customer_id,name\n00042,"Silva, Ana"\n')
row = next(csv.DictReader(data))
print(row["customer_id"], row["name"])
```

**Output:** 00042 Silva, Ana

**Python: read JSON Lines one record at a time**

```python
import io, json

file = io.StringIO('{"id": 1, "total": 20}\n{"id": 2, "total": 30}\n')
total = sum(json.loads(line)["total"] for line in file)
print(total)
```

**Output:** 50

**Python: read selected Parquet columns (needs PyArrow)**

```text
import pyarrow.parquet as pq

table = pq.read_table(
    "orders.parquet",
    columns=["order_id", "total"],
    filters=[("total", ">", 100)],
)
print(table.num_rows)
```

**SQL: query Parquet directly (DuckDB)**

```text
SELECT customer_id, SUM(total) AS revenue
FROM read_parquet('orders/*.parquet')
GROUP BY customer_id;
```

## Common Pitfalls

- Letting a CSV reader guess important types
- Losing leading zeros in identifiers
- Writing thousands of tiny Parquet files
- Using a columnar format for frequent single-record updates
- Assuming every reader supports the same types and compression

## Interview Questions

**1. Why is Parquet good for analytics?**

It can skip unneeded columns and data blocks, and its columns compress well.

**2. When would you use Avro instead of Parquet?**

For record-by-record exchange or events, especially with schema evolution.

**3. What are the limits of CSV?**

It has no embedded types, weak nesting, and inconsistent escaping and encoding.

**4. Are Parquet and Delta Lake the same?**

No. Parquet is a file format. Delta Lake adds a transaction log and table features over Parquet files.

## Interview Answers in Depth

**Why is Parquet faster than CSV for analytics?**

**Strong answer:** It is columnar, so only the needed columns are read. It is typed, encoded and compressed, so fewer bytes are read and no text is parsed. Its statistics allow skipping row groups. With sorted data the effect is stronger. For whole-row access or single-record writes, it is not a good choice.

**Follow-up: what is predicate pushdown?** The filter is given to the reader, which uses partition values and statistics to avoid reading data that cannot match.

**Trap:** saying only that it is compressed.

**Parquet or Avro?**

**Strong answer:** Parquet for analytical storage, Avro for messages and record-by-record exchange with schema evolution. A common design uses Avro in Kafka and writes Parquet in the lake.

**What is the small-file problem and how do you solve it?**

**Strong answer:** Many small files cause listing, opening and planning overhead and poor compression. I write fewer, larger files by batching and correct partitioning, avoid high-cardinality partitions, and compact regularly. With table formats I use their compaction and clean old versions with a safe retention.

**What is the difference between Parquet and Iceberg?**

**Strong answer:** Parquet defines how one file stores columns. Iceberg defines which files make up a table version, with metadata, atomic commits, schema and partition evolution. Iceberg usually stores data in Parquet.

## Links

- Row vs Columnar Storage
- Open Table Formats Overview
- Working with Files: CSV, JSON, Parquet
