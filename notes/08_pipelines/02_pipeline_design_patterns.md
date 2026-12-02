# Pipeline Design Patterns

## Summary

Patterns provide proven ways to organize data movement. Choose one from **freshness, volume, recovery and ownership needs**.

## Key Concepts

| Pattern | Use | Trade-off |
|---|---|---|
| Full refresh | Small or simple datasets | Reprocesses everything |
| Incremental | Large changing datasets | Needs reliable state |
| CDC | Fresh changes and deletes | More operations |
| Event-driven | React to new data | Duplicate and ordering concerns |
| Medallion | Raw to business-ready layers | More stored layers |
| Write, audit, publish | Protect consumers | Extra staging step |
| Fan-out and fan-in | Parallel work | Coordination |

## AWS and GCP

| Pattern | AWS | GCP |
|---|---|---|
| Event-driven | S3 events, EventBridge, Lambda | Cloud Storage notifications, Eventarc, Cloud Run |
| Orchestrated batch | MWAA, Step Functions, Glue | Managed Service for Apache Airflow, Workflows, Dataflow |
| CDC | DMS | Datastream |
| Fan-out | SNS to SQS | Pub/Sub subscriptions |

## Examples

**SQL: write, audit, publish**

```sql
CREATE TABLE published_orders (id INTEGER PRIMARY KEY, total REAL);
CREATE TABLE staged_orders (id INTEGER, total REAL);
INSERT INTO staged_orders VALUES (1, 20), (2, 30);
SELECT COUNT(*) AS problems FROM (
    SELECT id FROM staged_orders GROUP BY id HAVING COUNT(*) > 1
    UNION ALL
    SELECT id FROM staged_orders WHERE total < 0
) AS x;
BEGIN;
DELETE FROM published_orders;
INSERT INTO published_orders SELECT * FROM staged_orders;
COMMIT;
SELECT COUNT(*), SUM(total) FROM published_orders;
```

**Result:** 0 problems, then 2 rows totaling 50

**Python: fan out and combine**

```python
from concurrent.futures import ThreadPoolExecutor

def process(region):
    return {"region": region, "rows": {"north": 3, "south": 2}[region]}

with ThreadPoolExecutor(max_workers=2) as pool:
    results = list(pool.map(process, ["north", "south"]))
print(sum(result["rows"] for result in results))
```

**Output:** 5

**Python: medallion layers**

```python
bronze = [{"id": 1, "city": " porto "}, {"id": 1, "city": " porto "}, {"id": 2, "city": "LISBON"}]
silver = {row["id"]: {"id": row["id"], "city": row["city"].strip().title()} for row in bronze}
gold = {"customers": len(silver), "cities": sorted(row["city"] for row in silver.values())}
print(gold)
```

**Output:** {'customers': 2, 'cities': ['Lisbon', 'Porto']}

## Common Pitfalls

- Choosing streaming without a freshness need
- Publishing before checking quality
- Adding layers without a purpose
- Letting parallel tasks write the same output

## Interview Questions

**1. What is write, audit, publish?**

Write privately, check the result, then make it visible.

**2. When is full refresh reasonable?**

When data is small, simplicity matters and rebuilding meets the deadline.

**3. What does event-driven mean?**

Processing starts in response to an event rather than only a schedule.

## Links

- Data Architecture Patterns: Lambda, Kappa, Data Mesh
- Zones and Medallion Architecture
