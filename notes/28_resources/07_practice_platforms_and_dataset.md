# Practice Platforms and Datasets

## Overview

Interviews reward **practice under time pressure**. Use platforms for SQL and Python exercises, and realistic open datasets for projects. Mix both: platforms train speed and patterns; datasets train real problems such as dirty data, volume and modeling. Track every session in the practice logs of the Interview Prep pages.

**A weekly practice routine**

- Three SQL problems and two Python problems on a platform, timed
- One hour on a project with a real dataset
- One system design or modeling case aloud

## To Explore

**Practice platforms**

| Platform | Good for |
|---|---|
| LeetCode (Database and easy to medium problems) | Classic SQL and coding questions used by many companies |
| DataLemur | SQL interview questions from real companies, with explanations |
| StrataScratch | SQL and Python data interview questions by company |
| HackerRank | SQL and Python skill tracks; often used for online assessments |
| SQLBolt and Select Star SQL | Interactive beginner SQL lessons |
| Exercism (Python track) | Python practice with mentor feedback |
| Advent of Code | Yearly puzzles in December: parsing and algorithms |

**Open datasets**

| Dataset | Size and type | Good for |
|---|---|---|
| NYC TLC Trip Record Data | Monthly Parquet files, millions of rows each | Spark, partitioning, data quality, performance |
| BigQuery public datasets | Many large public tables | SQL at scale, cost control with partitions |
| AWS Registry of Open Data | Large datasets on S3 | Athena, Glue and EMR practice |
| Kaggle datasets | Many sizes and domains | Modeling and quick experiments |
| Government open data portals | Public transport, weather, statistics | API ingestion projects |
| Wikimedia EventStreams | Real-time stream of Wikipedia edits | Kafka and streaming projects |
| GH Archive | Public GitHub event history | Large JSON processing |
| TPC-H and TPC-DS | Generated benchmark data | Benchmarking and SQL tuning |

## In Progress

| Platform or dataset | Goal | Weekly target | Current count |
|---|---|---|---|
| example: DataLemur SQL | All medium window-function questions | 5 problems | 12 of 30 |

**SQL: generate a practice dataset when no real one is available**

```sql
CREATE TABLE orders AS SELECT i AS order_id, 1 + i % 500 AS customer_id, DATE '2026-01-01' + CAST(i % 334 AS INTEGER) AS order_date, round(5 + (i * 37 % 1000) / 10.0, 2) AS amount, CASE WHEN i % 50 = 0 THEN NULL ELSE ['web', 'app', 'store'][1 + i % 3] END AS channel FROM range(20000) t(i);
INSERT INTO orders SELECT * FROM orders WHERE order_id % 400 = 0;
SELECT count(*) AS rows_total, count(DISTINCT order_id) AS unique_orders, count(*) FILTER (WHERE channel IS NULL) AS null_channel FROM orders;
```

**Result:** (20050, 20000, 450). The 50 duplicated orders all have a NULL channel too, so NULLs rise from 400 to 450. Synthetic data with deliberate duplicates and NULLs is perfect for practicing deduplication and data quality checks.

## Completed

| Platform or dataset | Finished | What I practiced | Result |
|---|---|---|---|
| example: SQLBolt | 2026-11-05 | All 18 lessons | Comfortable with joins and aggregation |

## Notes

- Time every practice problem; interview problems usually allow 10 to 20 minutes each
- After solving, read other solutions for a cleaner or faster approach
- Check the licence of a dataset before publishing a project with it
- Large datasets cost money in the cloud: start with one month or a sample

## Links

- SQL Questions
- Python Coding Questions
- Project Ideas
