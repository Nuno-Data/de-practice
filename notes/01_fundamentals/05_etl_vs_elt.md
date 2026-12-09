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

## Deep Dive

**The letters describe where the work happens**

In ETL a separate engine transforms the data before loading it. In ELT the data is loaded first and transformed inside the warehouse or lakehouse. The change was economic: cloud warehouses separated storage from compute, storage became cheap and compute elastic. Before, loading raw data into an expensive, fixed-size warehouse was wasteful, so it made sense to prepare it outside.

**What ELT gives you**

- The raw data stays available, so a wrong transformation can be corrected and rerun without the source
- Transformations are SQL, readable by more people, versioned and tested
- One engine scales the work, with less movement
- New questions can be answered from history that nobody modeled at first

The first one is the most important. In ETL, if you drop a column in the transformation, its history is gone.

**What ELT takes from you**

Raw personal data enters the warehouse, where more people have access. Costs move to warehouse compute, and become easy to increase by accident. Teams may create hundreds of models with unclear ownership. And raw data is often messy: if validation is skipped because it can be done later, it often never happens.

**When ETL is right**

Sensitive values must be removed or tokenized before they enter the platform. The data is binary or needs special code, such as images or device protocols. The volume should be reduced before transfer, for example at the edge. The target has no strong compute. Or the output feeds an operational system that expects a clean form.

**Most real systems are EtLT**

Extract, light transform, load, and transform again. The small t includes masking, type conversion, adding load metadata, splitting bad records and converting to Parquet. The large T contains business rules. Saying this in an interview is better than choosing a side.

| Step | Belongs in the small t | Belongs in the large T |
|---|---|---|
| Remove a card number | Yes | No |
| Add load time and source | Yes | No |
| Convert CSV to Parquet | Yes | No |
| Calculate revenue | No | Yes |
| Join customers and orders | No | Yes |

The test is simple: if a business person could change their mind about it, it belongs in the large T.

**Layers give each transformation a place**

Raw keeps what arrived. Staging gives each source clean types and names, one to one with the source table. Intermediate combines. Marts express business meaning for users. Each layer has one job, so when a number is wrong you can find the layer where it became wrong. Without layers you read a 900-line query.

**The cost trap, in numbers**

A model scans a 2 TB table every hour to rebuild a result where only 1 percent changed. With a price of 5 dollars per TB scanned, as an illustration, that is 10 dollars per run, 240 per day and 87,600 per year. An incremental model that scans 20 GB costs 876. ELT makes the expensive version a five-line query that works on the first day, so it needs monitoring and review.

**Incremental is harder than it looks**

Late rows, updates, deletes, changed logic and the first load all need an answer. A safe pattern is to reprocess a recent window, merge by a unique key and rebuild completely from time to time. If incremental and full results differ, the incremental logic is wrong. Test that they agree.

**Zero-ETL and replication**

Managed replication from a database to a warehouse reduces ingestion work. It does not remove modeling, quality, history, or the dependency on an operational schema. If analysts query the replicated application tables directly, every application change becomes a reporting incident. Put a staging layer between.

**Full rebuild and incremental must agree**

```sql
CREATE TABLE src(id INT, day INT, total INT);
INSERT INTO src VALUES (1, 1, 10), (2, 1, 20);
CREATE TABLE mart(id INT PRIMARY KEY, day INT, total INT);
INSERT INTO mart SELECT * FROM src;
UPDATE src SET total = 25 WHERE id = 2;
INSERT INTO src VALUES (3, 2, 30);
INSERT INTO mart SELECT * FROM src WHERE day >= 2;
SELECT (SELECT SUM(total) FROM src) AS full_total, (SELECT SUM(total) FROM mart) AS incremental_total;
```

**Result:** 65 and 60. The filter missed the late change to order 2.

**The same load with a window and an upsert**

```sql
CREATE OR REPLACE TABLE src(id INT, day INT, total INT);
INSERT INTO src VALUES (1, 1, 10), (2, 1, 25), (3, 2, 30);
CREATE OR REPLACE TABLE mart(id INT PRIMARY KEY, day INT, total INT);
INSERT INTO mart VALUES (1, 1, 10), (2, 1, 20);
INSERT OR REPLACE INTO mart SELECT * FROM src WHERE day >= 1;
SELECT SUM(total) AS incremental_total FROM mart;
```

**Result:** 65, equal to the full rebuild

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

## Interview Answers in Depth

**ETL or ELT: which do you prefer?**

**Strong answer:** It depends on where compute, governance and change are best handled. With a cloud warehouse I usually do ELT, because raw history allows reprocessing and SQL models are testable. I still do light transformation before loading: masking sensitive fields, adding metadata and converting formats. I choose ETL if data must not enter in raw form or needs special processing.

**Trap:** saying ETL is obsolete.

**Why keep raw data?**

**Strong answer:** To repair logic errors, answer new questions, audit, and avoid asking the source again. I keep it immutable, with origin and load time, restricted access and a retention rule. For personal data I balance this with deletion duties.

**Your warehouse bill doubled. How do you investigate?**

**Strong answer:** I attribute cost by query, model, user and schedule, and look for full rebuilds, missing partition filters, unused models, too frequent refreshes and idle compute. I fix the few largest first, then add budgets and review of query cost in CI.

**Follow-up: what if every run is needed?** Make it incremental, pre-aggregate, or reduce the frequency with the user's agreement.

## Links

- What dbt Does
- Full vs Incremental Loads
- PII: Masking, Tokenization, Anonymization
