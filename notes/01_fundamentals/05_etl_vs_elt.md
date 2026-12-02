# ETL vs ELT

## Summary

**ETL** transforms data before loading it into the target. **ELT** loads data first and transforms it in the target. ELT is common with scalable warehouses, while ETL remains useful when data must be changed before it is stored.

## Key Concepts

| Aspect | ETL | ELT |
|---|---|---|
| Order | Extract, transform, load | Extract, load, transform |
| Transform location | Separate processing engine | Target platform |
| Raw data in target | Often not kept | Usually kept |
| Reprocessing | May need another extract | Can use loaded raw data |
| Good for | Pre-load masking, constrained targets | Flexible cloud analytics |
| Main risk | Rigid or hidden logic | Raw data exposure and compute cost |

- Many real pipelines combine both, with light cleaning before load and business logic after
- **Reverse ETL** sends modeled data back to business applications

## AWS and GCP

| Pattern | AWS | GCP |
|---|---|---|
| ETL | Glue, EMR | Dataflow, Managed Service for Apache Spark |
| ELT | Redshift SQL, dbt | BigQuery SQL, Dataform, dbt |
| CDC | DMS, zero-ETL integrations | Datastream |
| Raw storage | S3 | Cloud Storage, BigQuery |

## Examples

**ETL:** remove card data from a file before loading permitted fields.

**ELT:** load raw orders, then create a clean table in the warehouse:

```text
CREATE TABLE clean_orders AS
SELECT
order_id,
CAST(order_date AS DATE) AS order_date,
UPPER(currency) AS currency,
total
FROM raw_orders
WHERE order_id IS NOT NULL;
```

**Python: ETL that masks before loading**

```python
import hashlib, hmac, sqlite3

# Demo key only. Load a real key from a secrets manager.
key = b"demo-only"

def pseudonymize(email):
    return hmac.new(key, email.lower().encode(), hashlib.sha256).hexdigest()

source = [(1, "Ana@example.com", 20.0), (2, "ana@example.com", 30.0)]
rows = [(oid, pseudonymize(email), total) for oid, email, total in source]

with sqlite3.connect(":memory:") as db:
    db.execute("CREATE TABLE orders (order_id INTEGER, customer_hash TEXT, total REAL)")
    db.executemany("INSERT INTO orders VALUES (?, ?, ?)", rows)
    print(db.execute("SELECT COUNT(DISTINCT customer_hash) FROM orders").fetchone())
```

**Output:** (1,) because both emails represent the same customer.

**SQL: ELT that cleans inside the target**

```sql
CREATE TABLE raw_orders (order_id TEXT, currency TEXT, total TEXT, loaded_at TEXT);
INSERT INTO raw_orders VALUES
    ('1', ' eur ', '20.00', '2026-01-01'),
    ('1', 'EUR',   '25.00', '2026-01-02'),
    ('2', 'usd',   '10.00', '2026-01-01');

WITH ranked AS (
    SELECT *, ROW_NUMBER() OVER (
        PARTITION BY order_id ORDER BY loaded_at DESC
    ) AS rn
    FROM raw_orders
)
SELECT
    CAST(order_id AS INTEGER) AS order_id,
    UPPER(TRIM(currency)) AS currency,
    CAST(total AS REAL) AS total
FROM ranked
WHERE rn = 1
ORDER BY order_id;
```

**Result:** order 1 is EUR 25 and order 2 is USD 10.

## Common Pitfalls

- Loading sensitive raw data without access controls
- Treating ELT as a reason to skip data modeling
- Losing raw inputs needed for reprocessing
- Running costly full transformations when incremental ones would work
- Spreading the same business rule across several tools

## Interview Questions

**1. What is the difference between ETL and ELT?**

The order and location of the transformation: before loading or inside the target.

**2. Why did ELT become popular?**

Cloud platforms offer scalable compute and affordable storage, making it practical to keep raw data.

**3. When is ETL the better choice?**

When data must be masked, reduced or validated before it reaches the target.

**4. Where does dbt fit?**

Mainly in the transform step of ELT.

## Links

- What dbt Does
- Full vs Incremental Loads
- PII: Masking, Tokenization, Anonymization
