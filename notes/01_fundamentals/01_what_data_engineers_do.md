# What Data Engineers Do

## Summary

Data engineers build and run the systems that collect, store, transform and deliver data. Their job is to make data **reliable, timely, secure and easy to use** for analysts, data scientists, applications and the business.

## Key Concepts

**Core responsibilities**

- **Ingest:** bring in data from databases, APIs, files and events
- **Store:** choose and organize databases, warehouses and lakes
- **Transform:** clean, join and model raw data
- **Serve:** deliver data to dashboards, models and applications
- **Operate:** orchestrate, test, monitor, secure and control cost

**Related roles**

| Role | Main focus | Typical output |
|---|---|---|
| Data engineer | Data systems and pipelines | Reliable datasets and platforms |
| Analytics engineer | Transformation and modeling | Tested models and metrics |
| Data analyst | Answering business questions | Reports and dashboards |
| Data scientist | Statistics and prediction | Experiments and models |
| ML engineer | Running models in production | Model services and pipelines |

Boundaries vary by company. In a small team, one person may cover several roles.

**Core skills:** SQL, Python, data modeling, distributed processing, cloud, orchestration, software engineering and communication.

## AWS and GCP

| Responsibility | AWS | GCP |
|---|---|---|
| Ingest | DMS, Glue, Kinesis | Datastream, Pub/Sub, Dataflow |
| Store | S3, Redshift | Cloud Storage, BigQuery |
| Transform | Glue, EMR, Redshift | BigQuery, Dataflow, Managed Service for Apache Spark (formerly Dataproc) |
| Orchestrate | MWAA, Step Functions | Managed Service for Apache Airflow (formerly Cloud Composer), Workflows |
| Monitor | CloudWatch | Cloud Monitoring, Cloud Logging |

## Examples

**An online store wants a daily sales dashboard:**

1. Agree on what "sales" means, how fresh the data must be, and who uses it
1. Extract new and changed orders from the production database
1. Save the raw data in object storage
1. Remove duplicates, standardize currencies, and build fact and dimension tables
1. Test for missing orders and compare totals with the source
1. Schedule the pipeline and alert someone if it fails or runs late

A simple transformation from that pipeline:

```text
SELECT
    order_date,
    COUNT(*) AS orders,
    SUM(order_total) AS revenue
FROM clean_orders
WHERE status = 'completed'
GROUP BY order_date;
```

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

## Common Pitfalls

- Choosing tools before understanding the requirement
- Building real-time pipelines when daily data is enough
- Treating a successful run as proof that the data is correct
- Leaving out ownership, documentation or monitoring
- Making pipelines that create duplicates when rerun
- Ignoring cost until the bill arrives

## Interview Questions

**1. What does a data engineer do?**

Builds and operates systems that turn raw data into reliable, usable data, from ingestion through serving.

**2. How is a data engineer different from a data analyst?**

The engineer makes trustworthy data available. The analyst uses it to answer business questions.

**3. How do you know a pipeline is successful?**

It meets its freshness and quality targets, recovers safely from failure, stays within budget, and serves a real need.

**4. What would you ask before building a pipeline?**

Who uses the data and why? What are the source, volume, freshness, quality, privacy and cost requirements?

**5. Tell me about a pipeline you built.**

Cover the problem, architecture, your decisions, one failure, and the measurable result. Add your own example here.

## Links

- The Data Engineering Lifecycle
- ETL vs ELT
- Anatomy of a Data Pipeline
- Interview Process and Study Plan
