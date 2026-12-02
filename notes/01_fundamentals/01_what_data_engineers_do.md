# What Data Engineers Do

## AWS and GCP

| Responsibility | AWS | GCP |
|---|---|---|
| Ingest | DMS, Glue, Kinesis | Datastream, Pub/Sub, Dataflow |
| Store | S3, Redshift | Cloud Storage, BigQuery |
| Transform | Glue, EMR, Redshift | BigQuery, Dataflow, Managed Service for Apache Spark (formerly Dataproc) |
| Orchestrate | MWAA, Step Functions | Managed Service for Apache Airflow (formerly Cloud Composer), Workflows |
| Monitor | CloudWatch | Cloud Monitoring, Cloud Logging |

## Examples

**SQL: check quality before publishing**

```sql
CREATE TABLE clean_orders (order_id INTEGER, order_date TEXT, status TEXT, order_total REAL);
INSERT INTO clean_orders VALUES
    (1, '2026-01-01', 'completed', 20.0),
    (2, '2026-01-01', 'completed', 30.0),
    (2, '2026-01-01', 'completed', 30.0),
    (3, '2026-01-02', 'cancelled', 15.0);

SELECT order_id, COUNT(*) AS copies
FROM clean_orders
GROUP BY order_id
HAVING COUNT(*) > 1;
```

**Result:** order 2 appears twice, so the load should stop or remove the duplicate.

**Python: a tiny extract, transform, load job**

```python
import csv, io, sqlite3

raw = io.StringIO("order_id,total\n1,20.00\n2,bad\n3,15.50\n")
good, rejected = [], []

for row in csv.DictReader(raw):
    try:
        good.append((int(row["order_id"]), float(row["total"])))
    except ValueError:
        rejected.append(row)

with sqlite3.connect(":memory:") as db:
    db.execute("CREATE TABLE orders (order_id INTEGER PRIMARY KEY, total REAL)")
    db.executemany("INSERT INTO orders VALUES (?, ?)", good)
    print(db.execute("SELECT COUNT(*), SUM(total) FROM orders").fetchone())
print(len(rejected), "rejected")
```

**Output:** (2, 35.5) and 1 rejected

