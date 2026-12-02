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

## Links

- OLTP vs OLAP
- File Formats: CSV, JSON, Avro, Parquet, ORC
