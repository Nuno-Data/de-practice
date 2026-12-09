# Writing Airflow DAGs

## Summary

A good DAG is **small, deterministic and easy to parse**. Put business logic in testable functions and use Airflow for coordination.

## Key Concepts

| Setting | Why it matters |
|---|---|
| dag_id | Stable identity |
| start_date | Fixed schedule start |
| schedule | When runs are created |
| catchup | Whether missed runs are created |
| max_active_runs | Parallel DAG runs |
| retries | Temporary failure handling |
| tags | Organization |

- Set important defaults explicitly
- Avoid network or database calls at module level
- Airflow 3 code should use airflow.sdk for core authoring imports

## Deep Dive

**A DAG file is configuration that happens to be Python**

Its purpose is to describe. The more logic it contains, the harder it is to test and to parse. A healthy DAG reads like a table of contents: extract orders, validate, load, publish. The work is in a package with tests, in SQL files or in containers.

**Determinism**

The same file must give the same structure each time it is parsed. If task names come from a random value, the current time or a query, tasks appear and disappear, and history becomes unreadable. A start_date of now never becomes past in a stable way. Use a fixed date.

**Naming is an interface**

dag_id and task_id identify history, alerts, dashboards and permissions. Renaming creates a new object, and the old history is separated. Choose names by what it produces, with domain and dataset, for example sales_orders_daily, not new_dag_2.

**Defaults that protect**

Set retries with a delay and growth, execution_timeout on every task, a limit of active runs, catchup explicitly, an owner, tags, and a failure callback that says what is affected and where the runbook is. A task without timeout can hang for days with all in green and yellow.

**Templates and context**

Values for the run, such as the interval start, should enter through templates or the task context, not from Variables or now(). SQL rendered from templates is visible in the interface, which helps a lot when debugging. Pass values as query parameters when the operator supports it, since templating text into SQL can be unsafe with user input.

**TaskFlow and classic operators**

The TaskFlow decorator makes Python functions into tasks, and dependencies follow from values. Classic operators are explicit and good for external systems. Mixing is normal. The mistake is passing large return values because it looks like normal Python: they travel through XCom.

**Dependencies of code**

Workers share an environment, so two DAGs needing different versions of pandas conflict. Solutions: run the task in its own container or virtual environment, or move it out. Importing heavy libraries inside the function keeps parsing fast.

**One writer per table**

If two DAGs write the same table, reruns and ownership become unclear. Give each table one producing task. Then lineage is readable, and a bad value has one place to look.

**Publish last**

Build in staging, test, then publish in one step. Readers depend on the published dataset. If a check fails, users keep yesterday's correct data, with a visible freshness warning. That is better than today's wrong data.

**Configuration-driven DAGs**

Twenty similar sources should not be twenty copied files. Use one factory function and a validated configuration file in the repository. Keep an escape for special cases, as a configuration that tries to express everything becomes a bad programming language.

**Documentation inside**

Add doc_md: purpose, owner, upstream and downstream, how to rerun, known problems. People read it at 3 a.m. in the interface, not in a wiki.

**Review questions**

Is parsing cheap? Is each task safe to run twice? What happens if it stops in the middle? Which limits protect the source? What will the alert say? Can a colleague rerun last Tuesday?

**A factory that stays deterministic**

```python
import json

config = json.loads('[{"name": "orders", "key": "id"}, {"name": "customers", "key": "id"}]')

def build(config):
    tasks, edges = [], []
    for c in sorted(config, key=lambda c: c["name"]):
        steps = [f"{step}_{c['name']}" for step in ("extract", "test", "publish")]
        tasks += steps
        edges += list(zip(steps, steps[1:]))
    return tasks, edges

print(build(config) == build(list(reversed(config))))
print(build(config)[0][:3])
```

**Output:** True, then ['extract_customers', 'test_customers', 'publish_customers']

## AWS and GCP

| Step | AWS | GCP |
|---|---|---|
| Deploy DAG | MWAA S3 bucket through CI | Managed Airflow environment bucket through CI |
| Process | Trigger Glue, EMR or Redshift | Trigger BigQuery, Dataflow or Spark |
| Secret | Secrets Manager backend | Secret Manager backend |

## Examples

**Python: test the business rule separately**

```python
def clean(rows):
    return [{"id": row["id"], "city": row["city"].strip().title()} for row in rows if row.get("city")]

print(clean([{"id": 1, "city": " porto "}, {"id": 2, "city": None}]))
```

**Output:** [{'id': 1, 'city': 'Porto'}]

**Airflow 3 TaskFlow DAG**

```text
from airflow.sdk import dag, task
from pendulum import datetime, duration

@dag(
    dag_id="daily_sales",
    start_date=datetime(2026, 1, 1, tz="UTC"),
    schedule="0 2 * * *",
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": duration(minutes=5)},
    tags=["sales"],
)
def daily_sales():
    @task
    def extract():
        return "s3://my-bucket/raw/sales/run.json"

    @task
    def transform(path):
        return path.replace("raw", "clean")

    @task
    def load(path):
        print(f"load {path}")

    load(transform(extract()))

daily_sales()
```

**Task groups**

```text
from airflow.sdk import dag, task, task_group
from pendulum import datetime

@dag(start_date=datetime(2026, 1, 1, tz="UTC"), schedule=None, catchup=False)
def quality_example():
    @task_group
    def checks():
        @task
        def row_count():
            print("check rows")

        @task
        def freshness():
            print("check freshness")

        row_count()
        freshness()

    checks()

quality_example()
```

**SQL: make the load safe to retry**

```sql
CREATE TABLE daily_sales (day TEXT PRIMARY KEY, total REAL);
INSERT INTO daily_sales VALUES ('2026-01-01', 20) ON CONFLICT (day) DO UPDATE SET total = excluded.total;
INSERT INTO daily_sales VALUES ('2026-01-01', 25) ON CONFLICT (day) DO UPDATE SET total = excluded.total;
SELECT * FROM daily_sales;
```

**Result:** one row with 25

## Common Pitfalls

- Calling an API while the DAG file loads
- Using a moving start date
- Hiding business logic inside operators
- Changing task IDs without considering history

## Interview Questions

**1. What makes a DAG reliable?**

Fast parsing, explicit time, idempotent tasks, limits, retries and tested logic.

**2. Why avoid module-level work?**

The DAG processor can parse a file repeatedly.

**3. Why keep business logic separate?**

It is easier to test, reuse and change without an orchestrator.

## Interview Answers in Depth

**What are best practices for DAGs?**

**Strong answer:** Cheap and deterministic parsing, small idempotent tasks with timeouts and retries, intervals from the context, logic in tested packages, explicit catchup and concurrency, quality checks before publication, one writer for each table, clear ownership and documentation. I give an example of an incident each prevents.

**Trap:** listing settings with no reasons.

**Two teams need different versions of the same library. What do you do?**

**Strong answer:** I isolate execution: a container image per task, an isolated virtual environment, or an external service. I keep the scheduler environment minimal and follow the official constraints for provider versions.

**How do you handle 200 similar tables?**

**Strong answer:** A factory from validated, versioned configuration, or task mapping if the list is known only at run time. I group by schedule and owner, limit concurrency, isolate failure so that one table does not stop the rest, and test the generated structure.

**Follow-up: one DAG or 200?** Depends on ownership, schedule and recovery. One with mapped tasks is compact, and several give independent runs and alerts.

## Links

- Project Structure and Packaging
- Testing and Deploying DAGs
