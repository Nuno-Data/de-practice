# The Data Engineering Lifecycle

## Summary

The lifecycle describes how data moves from **source systems** to **useful outcomes**: generation, storage, ingestion, transformation and serving. Security, quality, orchestration and other supporting practices apply at every stage.

## Key Concepts

**Stages**

| Stage | Purpose | Key question |
|---|---|---|
| Generation | Source systems create data | Who owns it and how does it change? |
| Storage | Keep data durable and accessible | How will it be read, and for how long? |
| Ingestion | Move data out of sources | Batch or streaming? Full or incremental? |
| Transformation | Clean, combine and model | What business meaning is needed? |
| Serving | Deliver data to users and systems | Who uses it and how fresh must it be? |

Storage supports several stages, so the lifecycle is not a strict straight line.

**Supporting practices**

- **Security:** least privilege, encryption and privacy
- **Data management:** quality, metadata, lineage and governance
- **DataOps:** automation, monitoring and incident response
- **Architecture:** choices that balance needs, cost and change
- **Orchestration:** running work in the right order
- **Software engineering:** version control, testing and review

## AWS and GCP

| Stage | AWS | GCP |
|---|---|---|
| Generation | RDS, Aurora, DynamoDB | Cloud SQL, AlloyDB, Firestore |
| Ingestion | DMS, Kinesis, Amazon Data Firehose | Datastream, Pub/Sub, Dataflow |
| Storage | S3, Redshift | Cloud Storage, BigQuery |
| Transformation | Glue, EMR, Redshift | BigQuery, Dataflow, Managed Service for Apache Spark |
| Serving | Redshift, Athena, AWS Quick Sight | BigQuery, Looker |

## Examples

**Food delivery orders:**

1. The app records an order in its database
1. Change events are ingested throughout the day
1. Raw events are kept in object storage
1. Transformations remove duplicates and calculate delivery times
1. A dashboard serves performance metrics to city managers
1. User feedback leads to a new metric and the cycle continues

**SQL: ingest, transform and serve**

```sql
CREATE TABLE raw_events (event_id TEXT, order_id INTEGER, event_type TEXT, event_at TEXT);
INSERT INTO raw_events VALUES
    ('e1', 10, 'placed',    '2026-01-01 12:00:00'),
    ('e2', 10, 'delivered', '2026-01-01 12:35:00'),
    ('e2', 10, 'delivered', '2026-01-01 12:35:00'),
    ('e3', 11, 'placed',    '2026-01-01 13:00:00');

CREATE VIEW clean_events AS
SELECT DISTINCT event_id, order_id, event_type, event_at
FROM raw_events;

SELECT
    order_id,
    MAX(CASE WHEN event_type = 'placed' THEN event_at END) AS placed_at,
    MAX(CASE WHEN event_type = 'delivered' THEN event_at END) AS delivered_at
FROM clean_events
GROUP BY order_id
ORDER BY order_id;
```

**Result:** order 10 has both times. Order 11 has no delivery time yet.

**Python: run stages in order**

```python
def ingest():
    return [{"id": 1, "amount": "10"}, {"id": 1, "amount": "10"}, {"id": 2, "amount": "5"}]

def transform(rows):
    unique = {row["id"]: row for row in rows}
    return [{"id": r["id"], "amount": int(r["amount"])} for r in unique.values()]

def serve(rows):
    return {"orders": len(rows), "revenue": sum(r["amount"] for r in rows)}

print(serve(transform(ingest())))
```

**Output:** {'orders': 2, 'revenue': 15}

## Common Pitfalls

- Starting with a tool instead of the outcome
- Ignoring how source systems change
- Leaving security and quality until the end
- Keeping all data forever without a reason
- Building datasets that nobody uses

## Interview Questions

**1. What are the stages of the data engineering lifecycle?**

Generation, storage, ingestion, transformation and serving.

**2. Why start from the serving stage when designing?**

The users' needs determine freshness, quality, modeling and cost.

**3. Where does data quality belong?**

At every stage, with checks close to where problems can appear.

**4. Why is the lifecycle not strictly linear?**

Data may be stored several times, served back to source systems, and reprocessed.

## Links

- What Data Engineers Do
- Anatomy of a Data Pipeline
- Data Governance Basics
