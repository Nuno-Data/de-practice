# What dbt Does

## Summary

dbt transforms data with SQL models, dependencies, tests and documentation. It runs transformations **inside a data platform** rather than extracting data itself.

## Key Concepts

| dbt does | Another tool may do |
|---|---|
| Build SQL models | Extract source data |
| Resolve dependencies | Store all raw data |
| Test transformations | Operate the platform |
| Document lineage | Replace every orchestrator |

- A model is usually a SELECT statement
- dbt turns references into a dependency graph

## Deep Dive

**What existed before**

Transformations lived in stored procedures, scheduled scripts and BI tools. Nobody knew the order, there were few tests, and changing one table was a risk. dbt brought ordinary software practice to SQL: files in Git, dependencies, environments, tests, documentation, review. Its success is more about this discipline than about any technical invention. Say that and you explain why companies adopt it.

**What happens when you run it**

Parse: read every file and build the graph. Compile: replace Jinja by SQL for the target. Execute: send statements to the platform in dependency order, with several threads. Record: write manifest.json and run_results.json. dbt itself processes no rows. If a model needs 40 minutes, the warehouse needs 40 minutes, and a bigger laptop changes nothing.

**A model is a SELECT, dbt writes the rest**

You write the query. The materialization wraps it: create a view, create a table, merge, swap. Because you do not write CREATE or INSERT, the same model works in development and production in different schemas, and can change from view to table with one setting.

**The graph decides the order**

ref('stg_orders') does two things: it inserts the correct relation name for the environment, and adds an edge. dbt sorts the graph, runs independent models in parallel up to the number of threads, and skips everything downstream of a failure. With 4 threads and the graph in the example the minimum time is set by the critical path and not by the sum.

**Where dbt stops**

It does not extract from APIs, move files, schedule itself (Core), or stream. It can run Python models on some platforms, inside the platform. For orchestration between ingestion, dbt and reverse ETL you use Airflow, Dagster or a platform scheduler. Interviewers often ask this boundary.

**When dbt is not a good fit**

Row-by-row procedures, sub-minute latency, heavy machine learning, transformations before loading for privacy, teams who do not know SQL. Also five models with no change: a scheduled query is enough.

**What it costs**

A project of 800 models that rebuild every hour can be the largest warehouse bill. dbt makes building easy, so teams build too much. Review: which models are read, how often do sources change, which can be daily. The run_results file has times per model, and the warehouse history has cost by query tag or comment.

**Alternatives**

SQLMesh has virtual environments and column-level understanding. Dataform is integrated with BigQuery. Databricks has Lakeflow declarative pipelines. Coalesce is visual. The comparison is about environments, state and lock-in, not about SQL, which is the same.

**The artifacts are an interface**

manifest.json describes every node, catalog.json columns, run_results.json times and status, sources.json freshness. CI, lineage tools, cost reports and orchestrators read them. Being able to say "I parsed run_results to find the slowest models" is a sign of practical experience.

**Critical path**

```python
minutes = {"stg_a": 2, "stg_b": 5, "int_x": 4, "fct": 6, "dim": 3}
needs = {"stg_a": [], "stg_b": [], "int_x": ["stg_a", "stg_b"], "fct": ["int_x"], "dim": ["stg_a"]}
done = {}
for node in ["stg_a", "stg_b", "int_x", "fct", "dim"]:
    done[node] = minutes[node] + max((done[n] for n in needs[node]), default=0)
print(sum(minutes.values()), max(done.values()), max(done, key=done.get))
```

**Output:** 20 15 fct. Twenty minutes of work, and fifteen at best with enough threads.

**Find slow models in run_results**

```python
import json

run_results = json.loads('{"results": [{"unique_id": "model.shop.fct_orders", "execution_time": 420.5}, {"unique_id": "model.shop.dim_customer", "execution_time": 31.0}, {"unique_id": "model.shop.stg_orders", "execution_time": 2.1}]}')
slow = sorted(run_results["results"], key=lambda r: -r["execution_time"])[:2]
print([(r["unique_id"].split(".")[-1], r["execution_time"]) for r in slow])
```

**Output:** [('fct_orders', 420.5), ('dim_customer', 31.0)]

## AWS and GCP

| Platform | AWS | GCP |
|---|---|---|
| Warehouse | Redshift | BigQuery |
| Lake SQL | Athena | BigQuery and compatible engines |
| Scheduling | MWAA | Managed Service for Apache Airflow |

## Examples

**Seed: seeds/raw_orders.csv**

```text
id,city,total
1,Porto,50
2,Lisbon,20
3,Porto,30
```

**Model: models/city_sales.sql**

```text
select city, sum(total) as revenue
from {{ ref('raw_orders') }}
group by city
```

**Build it**

```text
dbt build
```

**Query the result**

```sql
select * from city_sales order by city;
```

**Result:** Lisbon 20, Porto 80

## Common Pitfalls

- Using dbt as an extraction tool
- Assuming a successful model is correct without tests
- Copying SQL instead of using shared models

## Interview Questions

**1. Where does dbt fit?**

Mainly in transformation, after data reaches a platform.

**2. What does dbt add to SQL?**

Dependencies, environments, tests, documentation and repeatable builds.

**3. Is dbt an orchestrator?**

It orders its own graph, but broader workflows may need another orchestrator.

## Interview Answers in Depth

**What is dbt and what problem does it solve?**

**Strong answer:** It turns SQL SELECT models into warehouse objects with dependencies, environments, tests and documentation, managed in Git. It solves unordered scripts, untested logic and unknown impact. It runs inside the platform and does only the transformation step.

**Follow-up: what does it not do?** Extraction, loading, general scheduling in Core, and streaming.

**Trap:** calling it an ETL tool that processes data.

**What happens when a model fails in the middle of a run?**

**Strong answer:** Downstream models are skipped, independent branches continue, the command returns an error, and the old tables usually remain since a new relation is swapped only after success. I fix it and can use dbt retry to continue from the failure.

**A dbt run takes three hours. How do you reduce it?**

**Strong answer:** I look at the critical path from run_results, not only the longest model. Then incremental models, removing unused models, less frequent builds, threads and warehouse size, and checking queueing. I also ask if all needs to run every time.

## Links

- ETL vs ELT
- Warehouse Architecture and Layers
