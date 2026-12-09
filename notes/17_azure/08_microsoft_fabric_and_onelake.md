# Microsoft Fabric and OneLake

## Summary

Microsoft Fabric is a SaaS analytics platform. **All engines share one lake, OneLake, in Delta format, and one capacity** measured in capacity units.

## Key Concepts

| Item | Purpose |
|---|---|
| OneLake | One logical lake for the tenant, on ADLS |
| Workspace | Collaboration, access and Git unit |
| Lakehouse | Files and Delta tables, Spark plus SQL endpoint |
| Warehouse | Full T-SQL transactions on Delta |
| Eventhouse | KQL database for event data |
| Data Factory | Pipelines, copy jobs, Dataflows Gen2 |
| Shortcut | Reference to data without copying |
| Mirroring | Replicates databases to OneLake |
| Direct Lake | Power BI reads Delta without import |
| Capacity (F SKU) | Shared compute units |

- The SQL endpoint of a lakehouse is read only
- Bursting uses more compute than bought, smoothing spreads the use over time

## Deep Dive

**The idea**

Before Fabric you connected Data Factory, storage, Synapse and Power BI, with separate security and bills. Fabric gives one SaaS product with one lake. OneLake exists once for each tenant, as OneDrive does for files. Each workspace is a top folder, each item a subfolder. All engines write Delta Parquet. So Spark writes a table, T-SQL reads it, and Power BI reads the same files without import.

**Lakehouse and warehouse**

Lakehouse: Spark writes. A SQL analytics endpoint is created automatically, read only, with views and permissions. Its metadata sync may be late, so a table written a second ago may not be visible there. Warehouse: T-SQL writes with multi-table transactions, snapshot isolation. Delta logs are published for other engines, but only the warehouse writes. Choose by who writes: engineers with Python, or SQL developers.

**Medallion in Fabric**

Bronze lakehouse with shortcuts and mirrored data, silver by notebooks or materialized lake views, gold in warehouse or lakehouse, semantic model in Direct Lake mode. Separate workspaces for layers or domains and for environments.

**Direct Lake**

Power BI loads columns of Delta files into memory when needed. Faster refresh than import and faster queries than DirectQuery. It depends on file quality: V-Order, large row groups, not too many files or deleted rows. Over capacity limits, or with some features, it falls back to DirectQuery on certain variants, or fails. Check for fallback when a report is slow.

**Shortcuts and mirroring**

Shortcut: pointer to OneLake, ADLS, S3, Google Cloud Storage and others. No copy, but the source's latency, egress and availability apply. Deleting a shortcut does not delete the data, while deleting files through it might. Mirroring: continuous replication of databases such as Azure SQL, Cosmos DB, PostgreSQL or Snowflake into Delta. Simpler than a CDC platform, with less control on transformation.

**Capacity**

An F SKU has that number of capacity units. All work of assigned workspaces uses it. Bursting lets one job use more, and smoothing spreads the cost: background jobs over 24 hours, interactive over minutes up to about an hour. If the future is filled, throttling starts in stages: first interactive delay, then interactive rejection, and then background rejection. So the pipeline that ran fine at night may cause slow reports the next day. Tools: the Capacity Metrics app, separate capacities for production and for critical reports, surge protection.

**Cost thinking**

Pause unused development capacity: pausing also bills the smoothed debt at once. Reservation for stable use. Storage is separate. Spark autoscale billing can move Spark out of the capacity. Compare with what you replace.

**Security**

Workspace roles (Admin, Member, Contributor, Viewer) are broad. Item permissions and OneLake security are finer. Row and column security in warehouse and semantic model protect those paths only: a user with file access in OneLake can read all. Ask always "by which path can the user reach the files".

**Lifecycle**

Git integration stores definitions, deployment pipelines promote from dev to test to prod with rules for connections. Data is not in Git. fabric-cicd and REST APIs automate. Not every item type is supported, so check.

**Fabric or Databricks**

Fabric: Power BI organization, SaaS, one bill, less tuning. Databricks: mature engineering, Unity Catalog, multi-cloud, deep Spark control. Both can share Delta or Iceberg. Many companies use both, with Databricks for engineering and Fabric for reports. A balanced answer is better than a favorite.

**Debt from smoothing**

```python
capacity_cu = 8
jobs_cu_seconds = [300_000, 250_000, 260_000]
daily_budget = capacity_cu * 86_400
print(daily_budget, sum(jobs_cu_seconds), round(sum(jobs_cu_seconds) / daily_budget * 100))
```

**Output:** 691200 810000 117. Background work alone needs 117 percent of the day, so throttling follows.

**Which path reads the files**

```python
paths = {"sql_endpoint": {"rls": True}, "semantic_model": {"rls": True}, "onelake_files": {"rls": False}}
granted = {"semantic_model", "onelake_files"}
print([p for p in sorted(granted) if not paths[p]["rls"]])
```

**Output:** ['onelake_files']. In this invented setup row security is avoided by file access.

## AWS and GCP

| Need | Azure | AWS | GCP |
|---|---|---|---|
| Unified platform | Fabric | SageMaker Unified Studio | BigQuery platform |
| Data in place | Shortcut | S3 and Glue tables | Lakehouse tables, BigQuery Omni |
| Replication | Mirroring | Zero-ETL | Datastream |

## Examples

**Python: smoothing over 24 hours**

```python
cu_seconds = 345_600
per_second = cu_seconds / 86_400
for capacity in (2, 8, 64):
    print(capacity, round(per_second / capacity * 100, 1))
```

**Output:** 2 200.0, 8 50.0, 64 6.2. Percent of capacity used by one background job.

**Python: lakehouse or warehouse**

```python
def choose(language, multi_table_transactions):
    return "warehouse" if language == "T-SQL" and multi_table_transactions else "lakehouse"

print(choose("T-SQL", True), choose("PySpark", False))
```

**Output:** warehouse lakehouse

**SQL: silver to gold**

```sql
CREATE TABLE silver_orders AS SELECT * FROM (VALUES (1, 'PT', 20), (2, 'PT', 30), (3, 'ES', 10)) AS t(id, country, total);
CREATE TABLE gold_sales AS SELECT country, COUNT(*) AS orders, SUM(total) AS revenue FROM silver_orders GROUP BY country;
SELECT * FROM gold_sales ORDER BY country;
```

**Result:** ES 1 10, PT 2 50

**PySpark in a Fabric notebook**

```text
df = spark.read.table("bronze_orders").dropDuplicates(["order_id"])
df.write.mode("overwrite").format("delta").saveAsTable("silver_orders")
```

## Common Pitfalls

- One capacity for development and production
- Copying data that a shortcut can reference
- Expecting writes through the SQL endpoint
- Files that do not suit Direct Lake, so it falls back or slows

## Interview Questions

**1. Lakehouse or warehouse?**

Lakehouse for Spark and files. Warehouse for T-SQL developers and multi-table transactions. Both store Delta.

**2. Shortcut or mirroring?**

A shortcut points to files or tables in place. Mirroring copies changes from a database continuously.

**3. What happens when capacity is exceeded?**

Smoothing delays the effect. If it continues, interactive work is delayed, then rejected, and finally background work too.

## Interview Answers in Depth

**Explain Fabric to a company that uses Synapse and Data Factory.**

**Strong answer:** One SaaS platform with shared capacity and one Delta lake. Pipelines, Spark, warehouse, real-time and Power BI work on the same data. Migration tools exist, but code, security and cost model change, so I would pilot one domain.

**Follow-up: main risk?** Capacity contention and lock-in to one capacity model. Separate capacities and monitor.

**Reports are slow every morning. Why?**

**Strong answer:** I check the Capacity Metrics app for overuse from nightly jobs that are smoothed into the day, then Direct Lake fallback, file quality and the model. Fix: move jobs to another capacity, optimize, or size up.

**Trap:** looking only at what runs at 9 o'clock.

**Lakehouse or warehouse?**

**Strong answer:** By writer and transactions. Spark and files: lakehouse. T-SQL and multi-table transactions: warehouse. Gold may be either, and both are Delta.

## Links

- Lake vs Warehouse vs Lakehouse
- Delta Lake
