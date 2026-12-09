# Azure Data Factory

## Summary

Azure Data Factory is a managed **orchestration and data movement** service. Pipelines contain activities, and integration runtimes do the work.

## Key Concepts

| Item | Purpose |
|---|---|
| Pipeline | Ordered activities |
| Copy activity | Moves data |
| Mapping data flow | Visual Spark transformation |
| Linked service | Connection |
| Dataset | Structure and location |
| Trigger | Schedule, tumbling window, storage or custom event |
| Azure integration runtime | Managed compute |
| Self-hosted integration runtime | Access to private networks |
| Parameters and expressions | Reuse |

- Microsoft calls Fabric Data Factory the next generation. No end date for Azure Data Factory was found on 2026-12-03
- Memory optimized data flows are announced to retire on 1 April 2027

## Deep Dive

**Control and data are separate**

The pipeline is a control plane: it starts and watches. Copy runs in an integration runtime, data flows run on Spark, notebooks run on Databricks. Data does not flow through activities' outputs, which are small JSON. A Lookup returns at most 5,000 rows and limited size. Trying to process data with ForEach row by row is the most common beginner error.

**Integration runtimes**

Azure runtime: managed, public or managed virtual network. Self-hosted: software on your machines, connects outbound only, for private sources. Use two or more nodes, watch CPU and memory, keep version up to date, credentials encrypted locally or in Key Vault. SSIS runtime: for old packages. A managed virtual network runtime needs minutes to warm up for some activities, so set time to live.

**Copy performance**

Throughput is the minimum of source, network, runtime and sink. The activity output gives the time in queue, reading and writing: read it first. Options: more data integration units, parallel copies, partitioned reads of a table by key ranges, staging for warehouse loads by COPY, binary copy when no change is needed. More parallelism on a slow source makes it slower.

**Incremental load, correct order**

Lookup old watermark. Lookup new upper limit. Copy rows greater than old and up to new, to a path with the run or window ID. Merge idempotently. Only after that update the watermark. If it fails anywhere before, the rerun gives the same result. Update by a stored procedure that checks the old value, so two parallel runs cannot overwrite each other.

**Triggers**

Schedule: fires. Tumbling window: one run for each interval with start and end, retry, concurrency, dependency on other windows, and backfill. Storage event by Event Grid: one run per file, at least once. For a thousand files this means a thousand runs: use a batch. Set pipeline concurrency to avoid overlap.

**Error handling**

Dependencies: Succeeded, Failed, Skipped, Completed. Pipeline status follows the last activities. If an activity fails and a failure branch succeeds, the pipeline may count as succeeded. Then nobody is alerted. End the error branch with a Fail activity. That is a question that separates users from experts. Retry on activity for temporary errors only. Until has a timeout.

**Parameters and expressions**

Linked services, datasets and pipelines take parameters. One pipeline plus a control table loads hundreds of tables. ForEach has a batch count (maximum 50), and nesting of ForEach is not allowed: call a child pipeline. Use pipeline().RunId in paths and log rows.

**Lifecycle**

Git for the development factory only. Publish makes ARM templates in the adf_publish branch, or use automated publishing with the npm package. Deploy by CI to test and production with parameters for each environment. Stop triggers before deployment and start after. Other environments are never edited by hand.

**Cost**

Activity runs, data integration unit hours, data flow vCore hours, self-hosted hours, pipeline monitoring. Thousands of tiny activities cost more than expected, as copy has a minimum billed time of one minute. Data flows need cluster start: group them with the same runtime and time to live.

**Fabric**

Fabric Data Factory has pipelines, copy job, Dataflow Gen2 and mirroring, with connections in place of linked services and no datasets. Migration tools help. Global concepts stay, so learning Data Factory is still useful.

**A failure branch can hide a failure**

```python
def pipeline(copy_ok, has_fail_activity):
    if copy_ok:
        return "Succeeded"
    return "Failed" if has_fail_activity else "Succeeded"

print(pipeline(False, False), pipeline(False, True))
```

**Output:** Succeeded Failed. Simplified: the error handler worked, so the pipeline looks fine without a Fail activity.

**Safe watermark update**

```sql
CREATE TABLE control (name VARCHAR, watermark INTEGER);
INSERT INTO control VALUES ('orders', 100);
UPDATE control SET watermark = 150 WHERE name = 'orders' AND watermark = 100;
UPDATE control SET watermark = 130 WHERE name = 'orders' AND watermark = 100;
SELECT watermark FROM control;
```

**Result:** 150. The second run started with an old value and changes nothing.

## AWS and GCP

| Need | Azure | AWS | GCP |
|---|---|---|---|
| Orchestration | Data Factory | Step Functions, MWAA | Workflows, managed Airflow |
| Copy between systems | Copy activity | Glue, DMS, AppFlow | Data Transfer Service, Datastream |
| Visual transformation | Mapping data flow | Glue Studio | Data Fusion |

## Examples

**Python: metadata-driven loading**

```python
tables = [
    {"name": "orders", "mode": "incremental", "column": "updated_at", "watermark": "2026-11-30"},
    {"name": "countries", "mode": "full", "column": None, "watermark": None},
]
for t in tables:
    where = f" WHERE {t['column']} > '{t['watermark']}'" if t["mode"] == "incremental" else ""
    print(f"SELECT * FROM {t['name']}{where}")
```

**Output:** SELECT * FROM orders WHERE updated_at > '2026-11-30', then SELECT * FROM countries. The values come from a trusted control table.

**Python: tumbling windows for a backfill**

```python
from datetime import datetime, timedelta

start, end = datetime(2026, 12, 1, 0), datetime(2026, 12, 1, 4)
windows = []
while start < end:
    windows.append((start.hour, (start + timedelta(hours=1)).hour))
    start += timedelta(hours=1)
print(windows)
```

**Output:** [(0, 1), (1, 2), (2, 3), (3, 4)]

**Python: dependency conditions (simulation)**

```python
def runs(condition, upstream):
    return condition == "Completed" and upstream in ("Succeeded", "Failed") or condition == upstream

print(runs("Succeeded", "Failed"), runs("Failed", "Failed"), runs("Completed", "Failed"))
```

**Output:** False True True

**Expression examples**

```text
@concat('raw/orders/', formatDateTime(trigger().outputs.windowStartTime, 'yyyy/MM/dd'))
@activity('LookupWatermark').output.firstRow.watermark
@pipeline().RunId
```

## Common Pitfalls

- Passwords in linked services instead of Key Vault or managed identity
- Updating the watermark before the load has succeeded
- An error path that makes a failed pipeline look successful
- One pipeline per table

## Interview Questions

**1. Schedule or tumbling window trigger?**

Tumbling window keeps state for each interval, supports backfill, retries and dependencies. Schedule only starts.

**2. When self-hosted integration runtime?**

When the source is in a private network that the managed runtime cannot reach.

**3. How do you load 200 tables?**

One parameterized pipeline driven by a control table, with limited parallelism.

## Interview Answers in Depth

**Design a load of 300 tables from on premises SQL Server.**

**Strong answer:** Self-hosted runtime with two nodes. Control table with mode, keys and watermark. One parent pipeline with ForEach and limited batch calling a child: lookup, copy to Parquet by run ID, merge, counts, watermark update. Errors to a log with a Fail at the end, alerts by Azure Monitor, managed identity and Key Vault, CI deployment.

**Follow-up: one table fails?** Others continue, the parent reports failure at the end, and rerun processes only failed ones.

**Copy is slow. How do you diagnose?**

**Strong answer:** Read copy details for queue, source and sink time. Then change the bottleneck: partition reads, runtime size, staging, file count, network path. One change at a time.

**Trap:** raising units without knowing the bottleneck.

**Data Factory or Airflow?**

**Strong answer:** Data Factory for managed copying and Azure connectors with little code. Airflow for code-first dependencies across systems and testing. They can be combined.

## Links

- Choosing a Tool: Airflow, Dagster, Prefect, Cloud-Native
- Monitoring, Alerting and SLAs
