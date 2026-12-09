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

## Deep Dive

**A map, not a schedule**

The lifecycle describes what must happen to data: it is generated, stored, ingested, transformed and served. Underneath, some concerns are always present: security, data management, operations, architecture, orchestration and software engineering. The stages are not strictly in order. Storage happens everywhere, and serving creates new data that becomes a source. Use the map to see what you forgot.

**Generation: you do not control it**

Sources are applications, devices, partners and people. Learn how the source works before you read from it. Does it update rows or only insert? Does it delete? Is there a reliable change time? Does it have a quiet hour? How will you learn about a schema change? Most serious pipeline problems begin with a wrong assumption here, for example that updated_at changes whenever the row changes, when a support script updates rows without touching it.

**Ingestion: the first design choice**

Full copy or incremental? Pull or push? Batch or stream? A daily full copy of a table with 2 million rows is simple and self-correcting. The same for 2 billion rows is impossible. Choose the simplest one that fits size, freshness and source load. Keep an unmodified copy of what arrived, with the time and origin, because it lets you repair later mistakes without asking the source again. Sometimes the source no longer has the data.

**Storage: decided by access**

Think about who reads, how much at once, how often, and how long it must be kept. Key lookups, scans, full-text search and event replay need different storage. Separate hot, warm and cold data. Retention is a requirement, not an afterthought: some data must be kept for years and some must be deleted.

**Transformation: where meaning is created**

Cleaning fixes form. Business logic creates meaning: revenue, active, churned. Put meaning in one place. If three dashboards calculate revenue separately, they will disagree, and the meeting will be about whose number is right. Transformations should be repeatable: the same input gives the same output.

**Serving: the reason for everything**

A table nobody uses is cost without value. Serving means more than a table: documentation, definitions, access, performance, freshness information and support. Different consumers need different forms: a dimensional model for analysts, features for a model, an API for an application, or files for a partner. Reverse ETL sends results back to operational tools, which makes your warehouse part of a business process. Then its errors have direct effects on customers.

**The undercurrents, with a test question for each**

| Concern | Ask yourself |
|---|---|
| Security | Who can read this, and who should not? |
| Data management | Who owns it, and what does each field mean? |
| Operations | How will I know that it broke, before users do? |
| Architecture | What is hard to change later? |
| Orchestration | What runs after what, and what if it fails? |
| Software engineering | Can another person change it safely? |

A design that has boxes for all stages and no answers for these is a drawing, not a design.

**Reversible and irreversible decisions**

Changing a SQL transformation is easy. Changing the keys of a core model, the provider, or the format given to external partners is hard. Spend thinking time in proportion to how difficult the decision is to reverse. For reversible ones, choose quickly and learn.

**Requirements, as numbers**

Ask for freshness, volume, growth, retention, number of users, query time, tolerance for error, recovery time and budget. Suppose 5 million events per day, 1 KB each: that is 5 GB per day, 1.8 TB per year, and 58 events per second on average. If the peak is ten times the average, you design for about 600 per second. These four calculations already exclude many unnecessary technologies.

**Data has an end**

Deletion is the stage most often missing. Data you keep can leak, costs money and must be searched when a person asks for deletion. Copies in raw zones, extracts, backups, caches and notebooks count. A design should say how one person's data can be found and removed.

**Capacity in four lines**

```python
events, kb, peak = 5_000_000, 1, 10
gb_day = events * kb / 1_000_000
print(gb_day, round(gb_day * 365 / 1000, 1))
per_second = events / 86_400
print(round(per_second), round(per_second * peak))
```

**Output:** 5.0 GB per day and 1.8 TB per year, then 58 events per second and 579 at peak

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

## Interview Answers in Depth

**Walk me through the data engineering lifecycle.**

**Strong answer:** Data is generated in systems we rarely control, ingested in batch or stream, stored by access pattern, transformed into trusted meaning, and served to people and systems. Security, management, operations, orchestration, architecture and software practice support all stages. I usually begin from serving: who needs what, how fresh and how correct, then work backward.

**Trap:** presenting it as a one-way sequence with no feedback or deletion.

**A new source must be added. What do you ask?**

**Strong answer:** Meaning and owner, how records change and are deleted, keys, reliable change times, volume and growth, limits, schedule, history, personal data, schema-change process, and who uses the result with which freshness. Then I look at real data, because documentation is often optimistic.

**Follow-up: what if nobody knows?** I profile the data, state assumptions in writing, add checks for them, and find an owner before it becomes critical.

**Where do most pipelines fail?**

**Strong answer:** At boundaries: source changes, late or duplicate delivery, credentials, partial writes and unclear ownership. So I put contracts, validation, idempotency and alerts there.

## Links

- What Data Engineers Do
- Anatomy of a Data Pipeline
- Data Governance Basics
