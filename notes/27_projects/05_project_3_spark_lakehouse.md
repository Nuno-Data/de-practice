# Project 3: Spark Lakehouse

## Goal

Build a **lakehouse with bronze, silver and gold layers** using PySpark: ingest raw events as they arrive, clean and deduplicate them into silver tables, and build gold aggregates for analytics. Store tables in an open table format (Delta Lake or Iceberg) with partitioning, and handle schema changes, duplicates and late data. The project shows distributed processing, file layout and table format knowledge.

**Requirements**

- Raw events arrive as JSON files every hour, with duplicates and some invalid records
- Silver keeps one valid row per event ID; invalid rows go to a quarantine table
- Gold has daily metrics per country and device, rebuilt only for affected days

## Architecture

| Layer | Content | Write mode |
|---|---|---|
| Bronze | Raw events as received, plus ingestion time and source file | Append only |
| Silver | Typed, validated, deduplicated events | MERGE on event ID, partitioned by event date |
| Quarantine | Invalid rows with the reason | Append |
| Gold | Daily aggregates for BI | Overwrite only the affected partitions |
| Maintenance | Compaction, statistics, snapshot expiry | Scheduled job |

## Tech Stack

| Part | Local | AWS | GCP |
|---|---|---|---|
| Compute | PySpark local mode | EMR Serverless or Glue | Serverless for Apache Spark or Managed Spark |
| Table format | Delta Lake or Iceberg | Iceberg on S3 (S3 Tables) or Delta | Iceberg with BigLake |
| Catalog | Local metastore or Hadoop catalog | Glue Data Catalog | BigLake metastore |
| Query | Spark SQL, DuckDB | Athena | BigQuery on BigLake tables |
| Orchestration | Airflow | MWAA, Step Functions | Managed Airflow |

## Steps

1. Generate or download raw JSON events, including duplicates, bad values and late events.
1. Ingest into bronze with ingestion metadata, without changing the data.
1. Validate and type the data into silver; send invalid rows to quarantine.
1. Deduplicate by event ID, keeping the latest version, and MERGE into silver.
1. Build gold aggregates for the event dates present in the new batch only.
1. Add compaction and check file sizes, then document the layout decisions.

**PySpark: bronze to silver with validation and deduplication**

```python
raw = spark.createDataFrame([
    ("e1", "2026-12-01 10:00:00", "PT", "mobile", "12.5"),
    ("e1", "2026-12-01 10:00:00", "PT", "mobile", "12.5"),
    ("e2", "2026-12-01 11:30:00", "DE", "web", "8.0"),
    ("e3", "not a time", "DE", "web", "5.0"),
    ("e4", "2026-12-02 09:15:00", "pt", "web", "-3.0"),
    ("e5", "2026-12-02 12:00:00", "FR", "mobile", "20.0"),
], "event_id string, ts string, country string, device string, amount string")
typed = (raw.withColumn("event_ts", F.try_to_timestamp("ts"))
    .withColumn("amount", F.col("amount").cast("double"))
    .withColumn("country", F.upper("country")))
valid_rule = F.col("event_ts").isNotNull() & (F.col("amount") >= 0)
quarantine = typed.filter(~valid_rule).withColumn("reason", F.when(F.col("event_ts").isNull(), "bad timestamp").otherwise("negative amount"))
w = Window.partitionBy("event_id").orderBy(F.col("event_ts").desc())
silver = (typed.filter(valid_rule)
    .withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn", "ts")
    .withColumn("event_date", F.to_date("event_ts")))
print(silver.count(), sorted((r.event_id, r.reason) for r in quarantine.collect()))
```

**Output:** 3 [('e3', 'bad timestamp'), ('e4', 'negative amount')]. Six raw rows become three silver rows: one duplicate is removed and two invalid rows go to quarantine with a reason.

**PySpark: gold aggregates for the affected dates only**

```python
affected = [r.event_date for r in silver.select("event_date").distinct().collect()]
gold = (silver.filter(F.col("event_date").isin(affected))
    .groupBy("event_date", "country").agg(F.count("*").alias("events"), F.sum("amount").alias("revenue"))
    .orderBy("event_date", "country"))
print([(str(r.event_date), r.country, r.events, r.revenue) for r in gold.collect()])
```

**Output:** [('2026-12-01', 'DE', 1, 8.0), ('2026-12-01', 'PT', 1, 12.5), ('2026-12-02', 'FR', 1, 20.0)]. In the real job these partitions are overwritten in the gold table (replaceWhere in Delta, overwrite of partitions in Iceberg), so reruns are safe. Writing to Delta or Iceberg was not run here.

## Challenges and Lessons

- Keep bronze immutable: every bug in silver or gold can be fixed by replaying bronze
- Use try_to_timestamp or similar safe casts and quarantine bad rows instead of failing the job
- Partition silver by event date, not ingestion date, so analysts can prune
- Small files from frequent writes need compaction
- Schema evolution: allow added columns, alert on type changes

## Links

- Zones and Medallion Architecture
- DataFrame Operations
- Spark Tuning Checklist
