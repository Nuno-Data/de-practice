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

## Links

- Project Structure and Packaging
- Testing and Deploying DAGs
