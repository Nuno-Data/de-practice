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

## Links

- File Formats: CSV, JSON, Avro, Parquet, ORC
- Schema Registry
- Encryption and Key Management
