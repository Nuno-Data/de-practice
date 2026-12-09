# Compression and Serialization

## Summary

**Serialization** turns in-memory data into a form that can be stored or sent. **Compression** makes that data smaller. Both trade CPU time against storage, network use and compatibility.

## Key Concepts

| Codec | Speed | Compression | Typical use |
|---|---|---|---|
| Gzip | Moderate | Good | Files and web transfer |
| Snappy | Fast | Moderate | Parquet and analytics |
| LZ4 | Very fast | Moderate | Low-latency systems |
| Zstandard | Fast, adjustable | Good to very good | Modern storage and transfer |
| Bzip2 | Slow | Very good | Older archives |

These are general tendencies. Results depend on the data, level and implementation.

- **Encoding** represents values efficiently, such as dictionary or run-length encoding
- **Deserialization** rebuilds the in-memory data
- **Lossless compression** restores the original exactly
- A plain gzip CSV is not normally splittable, while Parquet can remain splittable because compression happens inside the file

## Deep Dive

**Two different steps**

Serialization turns a structure in memory into bytes that another process can read. Compression makes bytes fewer. Encoding, in columnar formats, uses knowledge of the values, for example a dictionary, before general compression. People mix these words. Keeping them separate explains many design decisions.

**The trade in every compression choice**

You spend CPU to save storage, network and disk reading. Whether that is good depends on the slowest resource. If the disk or network is the limit, compressed data is faster overall, although the CPU works more. If the CPU is the limit, a light algorithm wins. The right question is what is the bottleneck, not which ratio is best.

**The common codecs**

| Codec | Ratio | Speed | Typical use |
|---|---|---|---|
| Snappy | Moderate | Very fast | Parquet, Spark |
| LZ4 | Moderate | Very fast | Shuffle, databases |
| Zstandard | High, adjustable | Fast | Storage, Kafka, modern default |
| Gzip | High | Slow to write | Exchange, compatibility |
| Brotli | High | Slow at high levels | Web content |
| Bzip2 | Very high | Very slow | Archives |

Exact numbers depend on your data, so measure with your own files.

**Decompression is paid again and again**

A file is written once and may be read thousands of times. Zstandard decompresses quickly at all levels, so a high level costs mostly at writing. For data that is written once and read frequently, spending more at writing is sensible. For temporary shuffle data, read once, use the fastest.

**Splittable or not**

If 64 workers must read one 10 GB file, each must be able to start in the middle. A gzip file is one continuous stream, so one worker reads everything and the others wait. Parquet, ORC and Avro compress blocks inside the file, so they remain splittable with any codec. Plain text compressed by gzip should be divided into many moderate files. This is a classic interview question.

**Similar data compresses better**

Compression finds repetition. Sorting or clustering puts similar values together. Encrypted or already compressed data has no repetition left, so compress first and then encrypt. Random identifiers, such as UUIDs, hardly compress, and they can be the largest column in a table. Storing them as 16 bytes instead of 36 characters saves more than any codec.

**Serialization formats and what they promise**

JSON is readable and loosely typed. Protobuf and Avro are compact, with schemas and evolution rules. Arrow has a memory layout that can be shared without conversion. Pickle stores Python objects, works only in Python, can break between versions, and can execute code when it is loaded, so it must never be used with untrusted data.

**Compatibility, precisely**

Backward compatible: new readers can read old data. Forward compatible: old readers can read new data. Full: both. If consumers are upgraded first, you need backward compatibility. If producers are upgraded first, you need forward. With long retention, readers must understand data that was written years ago, so compatibility with only the last version is not enough.

**Field identity**

Protobuf identifies fields by number, so names can change but numbers must never be reused. Avro identifies by name, with aliases, and defaults make evolution possible. JSON identifies by name, with no rules at all unless you add a schema.

**Numbers, dates and text**

Serialization is where precision is lost. A 64-bit integer may become a floating number in JavaScript and lose exactness above 2 to the 53. Decimals become floats. Time zones disappear. Text encodings get confused. Choose explicit representations: integer cents or decimal text, ISO 8601 with offset, UTF-8.

**Cost, in numbers**

A dataset of 100 TB of JSON at 0.023 dollars per GB and month, as an illustration, costs 2,300 dollars per month. In Parquet with Zstandard, perhaps one tenth, so 230. The larger saving often comes from queries that scan one tenth or one hundredth of the bytes. Compression is thus a cost, performance and energy decision at once.

**Compression bombs and limits**

A small file can expand to terabytes. If you accept files from outside, limit the output size and the ratio, and stop when they are exceeded.

**Order, and data that cannot be compressed**

```python
import gzip, os, random

random.seed(3)
values = [random.choice(["Porto", "Lisbon", "Faro", "Braga"]) for _ in range(50_000)]
mixed = gzip.compress("\n".join(values).encode())
ordered = gzip.compress("\n".join(sorted(values)).encode())
noise = os.urandom(100_000)
print(len(ordered) < len(mixed) / 10, len(gzip.compress(noise)) > len(noise))
```

**Output:** True True. Sorting makes it over 10 times smaller, and random bytes become slightly larger.

**Precision lost in transit**

```python
big = 2**53 + 1
print(big, int(float(big)), big == int(float(big)))
```

**Output:** 9007199254740993 9007199254740992 False

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Compressed files | S3 | Cloud Storage |
| Schema registry | Glue Schema Registry | Pub/Sub schemas |
| Warehouse compression | Redshift column encodings | BigQuery managed storage |
| Encryption keys | KMS | Cloud KMS |

## Examples

**Write Parquet with Zstandard:**

```text
import pandas as pd
df = pd.DataFrame({"city": ["Porto", "Porto", "Lisbon"]})
df.to_parquet("cities.parquet", compression="zstd")
```

**Serialize an object as JSON:**

```text
import json
message = json.dumps({"order_id": 1042, "status": "paid"})
```

**Python: measure compression**

```python
import bz2, gzip, zlib

data = b"2026-01-01,completed,EUR\n" * 1000
print("original", len(data))
for name, codec in [("gzip", gzip), ("bzip2", bz2), ("zlib", zlib)]:
    packed = codec.compress(data)
    assert codec.decompress(packed) == data
    print(name, len(packed) < len(data))
```

**Output:** original 25000, then True for each codec

**Python: serialize a date safely as JSON**

```python
import json
from datetime import date

text = json.dumps({"order_id": 1, "order_date": date(2026, 1, 1).isoformat()})
restored = json.loads(text)
print(date.fromisoformat(restored["order_date"]).year)
```

**Output:** 2026

**Python: run-length encoding**

```python
from itertools import groupby

values = ["PT", "PT", "PT", "ES", "ES"]
print([(value, len(list(group))) for value, group in groupby(values)])
```

**Output:** [('PT', 3), ('ES', 2)]

## Common Pitfalls

- Compressing data that is already compressed
- Choosing only by file size and ignoring CPU time
- Using one huge gzip file for parallel processing
- Loading untrusted Python pickle files, which can run code
- Changing a serialized schema without a compatibility plan

## Interview Questions

**1. What is the difference between serialization and compression?**

Serialization represents data for storage or transfer. Compression reduces its size.

**2. How do you choose a codec?**

Measure size, read and write speed, CPU use and tool support on representative data.

**3. Why do columnar files compress well?**

Values in a column share a type and often repeat.

**4. Why can gzip slow down a Spark job?**

A large plain gzip text file generally must be read by one task.

## Interview Answers in Depth

**How do you choose a compression codec?**

**Strong answer:** By bottleneck, read and write frequency, splittability and engine support. Snappy or LZ4 for speed and temporary data, Zstandard as a strong general choice, gzip for compatibility. I test on real data and measure total job time and cost, not only the ratio.

**Trap:** always choosing the highest ratio.

**Why is a large gzip CSV slow in Spark?**

**Strong answer:** It is not splittable, so one task reads and decompresses it all, whatever the number of executors. I would receive several files, or convert to Parquet, and repartition after reading if needed.

**Follow-up: does gzip inside Parquet have the same problem?** No. Compression is applied per page inside column chunks, and row groups can be read independently.

**What is schema compatibility, and why does it matter?**

**Strong answer:** It defines whether readers and writers with different schema versions can work together. Backward allows upgrading consumers first, forward allows upgrading producers first. I enforce it in CI or a schema registry, and consider the retention of stored data.

## Links

- File Formats: CSV, JSON, Avro, Parquet, ORC
- Schema Registry
- Encryption and Key Management
