# System Design Framework

## Summary

A data system design interview tests **how you think**, not whether you know one right answer. Use a repeatable framework: **clarify requirements, estimate scale, sketch the end-to-end flow, go deep on the hard parts, and discuss trade-offs, failures and cost**. Talk out loud and check in with the interviewer.

## Key Concepts

| Step | Time (45 to 60 min) | Output |
|---|---|---|
| 1. Clarify | 5 to 10 min | Use cases, users, data sources, freshness, volume, constraints |
| 2. Estimate | 3 to 5 min | Events per second, bytes per day, storage per year, query load |
| 3. High-level design | 10 min | Sources, ingestion, storage, processing, serving, orchestration |
| 4. Deep dives | 15 to 20 min | The hardest parts: exactly-once, late data, skew, schema change |
| 5. Operations | 5 to 10 min | Monitoring, data quality, failures, backfills, security, cost |
| 6. Wrap up | 2 min | Summary, trade-offs, what you would do next |

**Layers of a data platform**

- Sources: databases, APIs, events, files, SaaS tools
- Ingestion: batch loads, CDC, streaming
- Storage: lake, lakehouse, warehouse, operational stores
- Processing: SQL transformations, Spark, Flink
- Serving: BI, APIs, reverse ETL, feature stores
- Cross-cutting: orchestration, quality, governance, security, observability, cost

**Habits that score well**

- State assumptions with numbers and ask if they are right
- Start simple, then scale the parts that need it
- Name alternatives and say why you chose one

## Deep Dive

**What the interviewer is really scoring**

Most companies score data system design on a few dimensions: requirement gathering (did you find out what matters), technical breadth (can you build the whole flow), depth (can you go deep where it is hard), trade-off reasoning (do you know why, not just what), operational maturity (monitoring, failures, quality, cost), and communication (structured, collaborative, adaptable when the interviewer changes constraints). A correct but silent design scores worse than a simpler design explained clearly with trade-offs.

**Step 1 in practice: clarify**

Restate the problem in your own words. Ask about consumers and use cases first, because they decide everything else. Then sources, volume, freshness, correctness, history, access patterns, security and constraints. Write the answers in a corner of the whiteboard as numbered requirements, functional and non-functional. If the interviewer says "you decide", state a reasonable assumption out loud and move on. Do not spend more than about ten minutes here.

**Step 2: estimate**

Convert volume into events per second (average and peak), bytes per day, storage per year after compression, and query load. The goal is to decide whether this is a single-node problem (DuckDB or Postgres could handle it), a warehouse problem, or a distributed streaming problem. Saying "this is only 20 GB a day, so a managed warehouse with hourly loads is plenty" is a strong signal of judgment.

**Step 3: high-level design**

Draw the flow left to right: sources, ingestion, raw storage, processing layers, serving, with orchestration, quality, governance and monitoring across the bottom. Name concrete technologies but say they are examples, and mention cloud equivalents if the company uses a specific cloud. Walk through one record's journey end to end. Keep it simple enough to finish in ten minutes.

**Step 4: deep dives**

Pick two or three hard parts, or let the interviewer choose: exactly-once and deduplication, late and out-of-order data, schema evolution, slowly changing dimensions, skewed keys, backfills, multi-region, PII handling, or serving latency. For each: explain the problem, two possible approaches, the trade-off and your choice. This is where seniority shows.

**Step 5: operations**

Monitoring (freshness, volume, failures, lag), data quality checks with blocking and warning levels, alerting with owners, backfill and reprocessing strategy, deployment and testing (CI, environments), security (least privilege, encryption, masking), and cost controls. Mention what happens when each major component fails.

**Step 6: evolve**

End by saying how the design grows: "At ten times the volume I would move this step to Spark", or "if latency must drop to seconds, I would replace micro-batches with a streaming job". Interviewers often push with new constraints; adapt calmly, keep what still works, and change the minimum.

**Communication techniques**

Think aloud, check in ("does this level of detail work, or should I go deeper on ingestion?"), use the requirement numbers to justify choices, and admit unknowns ("I have not used Pinot in production, but I would evaluate it against ClickHouse for this"). Practice with a timer and a whiteboard tool, because time management is the most common failure.

**Self-assessment of a practice answer**

```python
rubric = {"requirements": 4, "estimates": 3, "end_to_end": 4, "depth": 2, "trade_offs": 3, "operations": 2, "communication": 4}
weakest = sorted(rubric, key=rubric.get)[:2]
print(round(sum(rubric.values()) / len(rubric), 2), weakest)
```

**Output:** 3.14 ['depth', 'operations']. Score each practice session from 1 to 5 and train the weakest dimensions.

**Is this even a distributed problem**

```python
def size_class(gb_per_day):
    if gb_per_day < 50:
        return "single node or small warehouse"
    if gb_per_day < 5000:
        return "cloud warehouse or lakehouse"
    return "distributed processing and careful partitioning"

print([size_class(g) for g in (20, 800, 20000)])
```

**Output:** ['single node or small warehouse', 'cloud warehouse or lakehouse', 'distributed processing and careful partitioning']. Rough thresholds; saying them out loud shows judgment.

## AWS and GCP

| Layer | AWS | GCP |
|---|---|---|
| Ingestion | Kinesis, MSK, DMS, AppFlow | Pub/Sub, Managed Kafka, Datastream |
| Storage | S3, Redshift | Cloud Storage, BigQuery |
| Processing | Glue, EMR, Managed Flink | Dataflow, Managed Spark |
| Orchestration | MWAA, Step Functions | Managed Airflow, Workflows |
| Governance | Lake Formation, DataZone | Knowledge Catalog, Dataplex policies |

## Examples

**Python: a checklist so nothing is forgotten**

```python
covered = {"requirements", "estimates", "ingestion", "storage", "processing", "serving", "monitoring"}
must = ["requirements", "estimates", "ingestion", "storage", "processing", "serving", "orchestration", "data quality", "security", "monitoring", "cost", "failure handling"]
print([m for m in must if m not in covered])
```

**Output:** ['orchestration', 'data quality', 'security', 'cost', 'failure handling']. The parts candidates most often skip.

**Python: time budget**

```python
budget = {"clarify": 8, "estimate": 4, "high level": 10, "deep dives": 18, "operations": 7, "wrap up": 3}
print(sum(budget.values()), max(budget, key=budget.get))
```

**Output:** 50 deep dives. Most time goes to the hard parts, not drawing boxes.

## Common Pitfalls

- Jumping to tools before understanding the requirements
- Designing for Google scale when the data is 20 GB a day
- One huge diagram with no depth anywhere
- Never mentioning failures, data quality or cost

## Interview Questions

**1. How do you start a system design question?**

Ask about use cases, consumers, sources, volumes, freshness and constraints, and write down assumptions.

**2. What makes a design answer strong?**

Clear requirements, sensible estimates, a simple end-to-end design, depth on hard parts, and explicit trade-offs.

**3. What do candidates often forget?**

Data quality, backfills, schema changes, security, monitoring and cost.

## Interview Answers in Depth

**Design a data platform for a mid-size e-commerce company.**

**Strong answer:** I would first ask who uses the data (finance reporting, marketing, product analytics, maybe recommendations), which sources (orders database, web events, payment provider, marketing tools), volumes and freshness. Then estimate, sketch ingestion with CDC for the database, event streaming or batch files for clickstream, connectors for SaaS, a raw zone, dbt models into a warehouse, and BI with certified metrics. Then go deep on order data correctness and late events, and finish with monitoring, quality, security and cost.

**Follow-up: the CEO wants sales numbers within one minute.** Add a streaming path for that metric only, keep batch for the rest, and reconcile both daily.

**What do you do if you do not know a technology the interviewer mentions?**

**Strong answer:** Say so honestly, relate it to what I know, and reason from principles about the trade-offs.

**Trap:** filling the whiteboard with tools without asking a single question.

## Links

- Gathering Requirements
- The Data Engineering Lifecycle
