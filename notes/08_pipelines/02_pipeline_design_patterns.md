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

## Deep Dive

**Patterns are answers to forces**

A pattern is not a diagram to copy. It is a known way to balance forces such as freshness, cost, simplicity, recovery and ownership. If you can name the force, the pattern follows. If you only know the pattern's name, you will apply it where it hurts.

**Start with the most boring thing**

Full refresh in a transaction is the most reliable pattern in existence. It has no state, handles deletes and late changes, and repairs itself at the next run. Its only problems are cost and time. Many teams build complex incremental logic for tables that could be rebuilt in two minutes. Ask first whether a rebuild meets the deadline and budget.

**Incremental: efficiency bought with state**

Incremental loading processes only what changed. The price is that you must know what changed, remember where you were, and handle what arrives late or disappears. Its typical slow failure is drift: after months of tiny misses, the target differs from the source and nobody notices. So every incremental pipeline should have a periodic full comparison or rebuild.

**Write, audit, publish**

Write the new result somewhere private. Audit it with checks. Publish only if it passes. This turns data quality from a report about damage into a gate that prevents it. In a warehouse, use a staging table and a swap. In table formats, branches or staged snapshots can do it. Decide what happens when the audit fails: keeping yesterday's data visible is usually better than showing wrong data, but users must be told that it is old.

**Medallion layers, honestly**

Bronze preserves, silver cleans and integrates, gold serves. The value is not the colors. It is that you can rebuild silver when the rules change, because bronze kept the original, and that people know which layer to trust. If a layer only copies the previous one, remove it.

**Fan-out, fan-in**

Process many independent units in parallel, then combine. The important questions: are the units really independent? What if 3 of 200 fail: fail everything, publish partial results, or retry just those? Can two units write the same target? And how do you limit the load on a source when 200 tasks start at once?

**Event-driven and scheduled**

Event-driven pipelines react quickly and avoid empty runs. But events are lost, duplicated and reordered, and a missing event is silent. A scheduled reconciliation that asks what should have been processed but was not is the safety net. Many robust systems are both: events for speed, a schedule for completeness.

**Lambda, Kappa and their modern form**

Lambda keeps a fast approximate path and a slow correct one, with logic written twice. Kappa keeps one streaming path and reprocesses by replay. Today, an incremental table with a table format often removes the need to choose: the same code processes small batches frequently and large ones for backfills.

**Choosing with a table**

| Force | Suggests |
|---|---|
| Small data | Full refresh |
| Immutable large events | Append, partitioned by date |
| Changing records with a version | Upsert |
| Recomputed periods | Partition replacement |
| Deletes and low latency | CDC |
| Consumers must not see bad data | Write, audit, publish |
| Many tables with the same logic | Metadata-driven pipeline |

**Metadata-driven pipelines**

If 80 tables follow the same pattern, do not write 80 pipelines. Describe them in configuration: source, key, load type, checks. One engine runs them all. The risks are an engine that grows a special case for each table, and a bug that affects all 80 at once. Keep the engine small, tested and versioned, and allow an ordinary hand-written pipeline for the unusual case.

**Anti-patterns worth naming**

- One enormous job with no recovery points
- Two pipelines writing the same table
- Hidden dependencies by clock time, such as starting at 4:00 because the other usually ends by 3:30
- Business rules spread across ingestion, SQL and dashboards
- Retry of everything, always

**Full refresh or incremental: calculate**

```python
def daily_cost(full_gb, change_gb, price, incremental_fixed):
    return round(full_gb * price, 2), round(change_gb * price + incremental_fixed, 2)

print(daily_cost(20, 1, 0.02, 1.0), daily_cost(5000, 50, 0.02, 1.0))
```

**Output:** (0.4, 1.02) and (100.0, 2.0). With invented prices, small data is cheaper to rebuild, and large data is not.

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

## Interview Answers in Depth

**How do you choose between full refresh and incremental?**

**Strong answer:** I begin with full refresh, because it is simple and self-correcting. I move to incremental when time, cost or source load requires it, and only if changes can be identified reliably. Then I handle late data, deletes and reruns, and I keep a periodic reconciliation or rebuild. I would show the calculation for the specific table.

**Trap:** assuming incremental is always the professional choice.

**Explain write, audit, publish.**

**Strong answer:** I build the result in a place consumers cannot see, run checks such as uniqueness, volume, totals and freshness, then publish atomically. If checks fail, consumers keep the last good version, and we alert the owner and show the data's age. It separates building from releasing, as in software delivery.

**You must build ingestion for 150 similar tables. How?**

**Strong answer:** A metadata-driven framework: configuration for source, key, load type, schedule and checks, plus one well-tested engine with per-table isolation, so one failure does not stop the rest. I limit parallelism toward the source, version the configuration, and keep an escape route for unusual tables. I start with five real tables before generalizing.

## Links

- Data Architecture Patterns: Lambda, Kappa, Data Mesh
- Zones and Medallion Architecture
