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

## Links

- Pipeline Design Patterns
- Types of Data Tests
