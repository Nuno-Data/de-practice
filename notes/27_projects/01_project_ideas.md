# Project Ideas

## Goal

Portfolio projects prove that you can **build a working data system end to end**, not only answer questions. A good project solves a realistic problem, uses the tools from the job descriptions you target, handles failure cases (reruns, bad data, late data), has tests and a clear README, and gives you stories for interviews. Two to four finished projects beat many unfinished ones.

**What makes a project stand out**

- A real or realistic data source, not only a cleaned Kaggle CSV
- An end-to-end flow: ingestion, storage, transformation, quality checks, serving, orchestration
- Engineering practices: tests, CI, infrastructure as code, logging, idempotent reruns
- Numbers: data volume, runtime, cost, freshness
- A README with an architecture diagram and the decisions you made

## Architecture

Every project in this section follows the same layered flow, so you can reuse code and explain it the same way in interviews.

| Layer | Purpose | Example |
|---|---|---|
| Source | Where data comes from | Public API, database, event generator, files |
| Ingestion | Move data reliably | Python extractor, CDC, Kafka producer |
| Raw storage | Keep the original data for replay | Object storage or raw tables, partitioned by load date |
| Transformation | Clean, model, aggregate | dbt, Spark, SQL |
| Quality | Catch bad data early | dbt tests, custom checks, quarantine tables |
| Serving | Make data useful | Warehouse marts, dashboard, API |
| Operations | Run and watch it | Orchestrator, alerts, CI, Terraform |

## Tech Stack

| Level | Project idea | Main skills shown |
|---|---|---|
| Beginner | Weather or public transport API to DuckDB or Postgres, daily schedule | Python, REST APIs, SQL, scheduling, idempotent loads |
| Beginner | Personal finance or sports data modeled as a star schema | Data modeling, SQL, dbt basics |
| Intermediate | Dimensional model with dbt on an open e-commerce dataset | dbt, tests, SCD type 2, documentation |
| Intermediate | Spark lakehouse with bronze, silver and gold layers | PySpark, Delta or Iceberg, partitioning |
| Intermediate | Airflow pipeline with backfills and data quality checks | Orchestration, retries, backfills |
| Advanced | Kafka streaming pipeline with windowed aggregates | Kafka, stream processing, event time, exactly-once ideas |
| Advanced | CDC from Postgres to a lakehouse | Debezium, MERGE, deletes, ordering |
| Advanced | Full cloud platform built with Terraform and CI | IaC, IAM, cost, environments |

**Good open data sources**

- Public transport and mobility data (GTFS feeds, bike sharing APIs)
- Open government data portals, weather APIs, public holiday APIs
- Wikipedia recent changes stream (real-time events)
- NYC taxi trip records (large Parquet files)
- Synthetic data you generate with Python when real data is not available

## Steps

1. List the job descriptions you target and count the tools and skills they ask for most.
1. Choose projects that cover the top skills, from simple to advanced.
1. Write a one-paragraph goal and the questions the data should answer before writing code.
1. Build the simplest end-to-end version first, then add tests, orchestration, quality and cloud.
1. Write the README and a short retrospective, then prepare a two-minute explanation.

**Python: choose projects that cover the skills you need**

```python
wanted = {"python": 9, "sql": 10, "airflow": 6, "dbt": 5, "spark": 6, "kafka": 4, "aws": 7, "terraform": 3}
projects = {"api_to_warehouse": {"python", "sql", "airflow", "aws"}, "dbt_model": {"sql", "dbt"}, "spark_lakehouse": {"python", "spark", "aws"}, "kafka_stream": {"python", "kafka"}, "terraform_platform": {"aws", "terraform"}}
chosen, covered = [], set()
for _ in range(3):
    best = max(projects, key=lambda p: sum(wanted[s] for s in projects[p] - covered))
    chosen.append(best)
    covered |= projects.pop(best)
print(chosen, sorted(set(wanted) - covered))
```

**Output:** ['api_to_warehouse', 'spark_lakehouse', 'dbt_model'] ['kafka', 'terraform']. A greedy choice of three projects covers the most-demanded skills; Kafka and Terraform would come next.

## Challenges and Lessons

- Scope creep: a project that is never finished shows nothing; ship a small version first
- Toy data hides real problems: add duplicates, late records and schema changes on purpose
- Copying a tutorial is visible in interviews; change the domain and add your own decisions
- Cloud bills: use free tiers, small sizes, budgets and destroy resources when done
- Secrets: never commit keys; use environment variables and a .gitignore from day one

## Links

- Project Template
- Portfolio and README Checklist
- CV, LinkedIn and Portfolio
