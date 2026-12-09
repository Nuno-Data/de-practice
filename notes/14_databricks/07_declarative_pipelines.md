# Declarative Pipelines

## Summary

Declarative pipelines describe tables and quality rules while the platform plans dependencies and execution. Databricks now calls the former Delta Live Tables product **Lakeflow pipelines**.

## Key Concepts

| Item | Purpose |
|---|---|
| Streaming table | Processes incremental input |
| Materialized view | Maintains a query result |
| Temporary view | Reusable intermediate logic |
| Expectation | Data quality rule |
| Flow | Writes into a target |

- Apache Spark Declarative Pipelines is the open-source project beneath related functionality
- Expectations can record, drop or fail on invalid rows

## Deep Dive

**Say what, not how**

You declare tables and their queries. The system finds dependencies, order, parallelism, checkpoints, retries, incremental refresh and maintenance. In imperative code you write all this yourself, and each team writes it differently. The price: less control, framework rules, and debugging through the event log.

**Streaming table or materialized view**

Streaming table: each input row is processed once, append-only source, state kept. Good for ingestion and simple row transformations, huge volumes. Materialized view: the result is always equal to the query over current data, refreshed incrementally if possible and fully otherwise. Good for joins, aggregates and changes in inputs. Choosing the streaming table for a join with a changing dimension gives results frozen at processing time. That is the main conceptual error.

**Why a streaming table fails on updates**

Its source must be append-only. If someone updates or deletes in the source Delta table, the stream stops with an error, unless skipChangeCommits (ignores the changes) or a change feed is used. After a privacy deletion in bronze this really occurs.

**Expectations**

EXPECT (condition) alone records and keeps. ON VIOLATION DROP ROW discards and counts. FAIL UPDATE stops. Dropped rows are gone: for evidence, create a quarantine table with the inverse condition. Numbers are in the event log, so quality becomes a dashboard.

**AUTO CDC**

Declares keys, sequence column, delete condition, columns to exclude, and Type 1 or Type 2. It handles out-of-order events through the sequence. Type 2 creates __START_AT and __END_AT. It was called APPLY CHANGES before. If the sequence has ties for the same key, results are not determined, so use a combined sequence.

**Full refresh, dangerous and useful**

It clears streaming tables and reprocesses all available source. If bronze came from Kafka with 7 days retention, or files already deleted, older data is lost. Set pipelines.reset.allowed to false on bronze. Essential detail.

**Development and production mode**

Development keeps compute running and does not retry. Production retries and stops. Triggered or continuous. Triggered by a job is usually cheaper.

**Testing**

Keep transformation functions in modules and test with small frames. Validate with a dry run. Run the pipeline in a development catalog with sampled input.

**Observability**

The event log contains flow progress, expectations, cluster use and errors, and is queryable. Alert on dropped share and on duration.

**When not**

Complex custom writes to external systems, fine control over merges, several pipelines writing one table, or team rules against platform-specific code. Apache Spark Declarative Pipelines (Spark 4.1 and later) makes the core ideas open, while some platform features are not part of it.

**Frozen or current join**

```python
orders = [("o1", "c1"), ("o2", "c1")]
city = {"c1": "Porto"}
streaming = [(orders[0][0], city["c1"])]
city["c1"] = "Lisbon"
streaming.append((orders[1][0], city["c1"]))
materialized = [(o, city[c]) for o, c in orders]
print(streaming, materialized)
```

**Output:** [('o1', 'Porto'), ('o2', 'Lisbon')] [('o1', 'Lisbon'), ('o2', 'Lisbon')]

**Type 2 from out-of-order events**

```sql
CREATE OR REPLACE TABLE ev AS SELECT * FROM (VALUES (1, 'Lisbon', 3), (1, 'Porto', 1), (1, 'Faro', 2)) AS t(id, city, seq);
SELECT id, city, seq AS start_at, LEAD(seq) OVER (PARTITION BY id ORDER BY seq) AS end_at FROM ev ORDER BY seq;
```

**Result:** Porto 1 to 2, Faro 2 to 3, Lisbon from 3 with no end. Order comes from the sequence and not from arrival.

## AWS and GCP

| Need | AWS alternative | GCP alternative |
|---|---|---|
| Managed pipelines | Glue, Managed Service for Apache Flink | Dataflow |
| SQL transformation | Redshift with dbt | BigQuery with Dataform or dbt |

## Examples

**Python: expectation policies (simulation)**

```python
rows = [{"id": 1, "total": 20}, {"id": 2, "total": -1}]

def apply(policy):
    valid = [row for row in rows if row["total"] >= 0]
    if policy == "fail" and len(valid) != len(rows):
        return "failed"
    return len(rows if policy == "record" else valid)

print(apply("record"), apply("drop"), apply("fail"))
```

**Output:** 2 1 failed

**SQL: declarative result in DuckDB**

```sql
CREATE TABLE bronze AS SELECT * FROM (VALUES (1, 20), (2, -1), (3, 30)) AS t(id, total);
CREATE VIEW silver AS SELECT * FROM bronze WHERE total >= 0;
CREATE VIEW gold AS SELECT SUM(total) AS revenue FROM silver;
SELECT * FROM gold;
```

**Result:** 50

**Lakeflow pipeline SQL**

```text
CREATE OR REFRESH STREAMING TABLE bronze_orders
AS SELECT * FROM STREAM read_files('/Volumes/main/raw/orders/', format => 'json');

CREATE OR REFRESH STREAMING TABLE silver_orders (
    CONSTRAINT valid_total EXPECT (total >= 0) ON VIOLATION DROP ROW
)
AS SELECT * FROM STREAM bronze_orders;

CREATE OR REFRESH MATERIALIZED VIEW daily_sales
AS SELECT order_date, SUM(total) AS revenue FROM silver_orders GROUP BY order_date;
```

## Common Pitfalls

- Using the old product name in new designs without context
- Dropping bad data without measuring it
- Expecting one pipeline mode to fit every workload

## Interview Questions

**1. Streaming table or materialized view?**

A streaming table processes incremental input. A materialized view maintains a result.

**2. What can an expectation do?**

Record, drop or fail on rule violations.

**3. What replaced the DLT name?**

The Databricks product is called Lakeflow pipelines.

## Interview Answers in Depth

**Streaming table or materialized view?**

**Strong answer:** Streaming table for append-only ingestion where each row is handled once. Materialized view where the result must reflect the current state of all inputs, such as aggregations and joins with changing data. I check refresh type and cost.

**Trap:** using streaming everywhere because it sounds faster.

**How do you keep bad rows in a declarative pipeline?**

**Strong answer:** Expectations for metrics and dropping, plus a quarantine table with the opposite rule, alert on share, and a replay path. FAIL only for violations that make everything wrong.

**What is the risk of full refresh?**

**Strong answer:** It deletes streaming table contents and rebuilds from sources that may no longer have history. I disable reset on bronze, limit who may run it, and prefer targeted refresh.

**Follow-up: what if a transformation was wrong?** Refresh silver and gold only, from an intact bronze.

## Links

- Pipeline Design Patterns
- Types of Data Tests
