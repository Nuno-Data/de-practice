# Dynamic DAGs and Task Mapping

## Summary

Dynamic patterns create work from configuration or runtime data. Use **task mapping** for variable inputs in one run, and generate DAGs only from stable, controlled configuration.

## Key Concepts

| Pattern | When work is known |
|---|---|
| Loop of tasks | DAG parse time |
| Generated DAGs | DAG parse time |
| Task mapping | Run time |
| Dynamic task group | Run time, for several steps |

- **partial** holds constant arguments
- **expand** maps changing arguments
- Limit mapped items and active tasks

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Mapped work | MWAA, Step Functions Map | Managed Service for Apache Airflow, Workflows |
| Large parallel processing | Step Functions Distributed Map, EMR | Dataflow, Managed Service for Apache Spark |

## Examples

**Python: turn configuration into work**

```python
configurations = [{"name": "orders", "enabled": True}, {"name": "old", "enabled": False}, {"name": "customers", "enabled": True}]
jobs = sorted(item["name"] for item in configurations if item["enabled"])
print(jobs)
```

**Output:** ['customers', 'orders']

**Python: group many files into batches**

```python
from itertools import batched

files = [f"part-{n}" for n in range(7)]
print([list(batch) for batch in batched(files, 3)])
```

**Output:** three batches with 3, 3 and 1 files

**Python: partial and expand idea**

```python
from functools import partial

def process(path, mode):
    return f"{mode}:{path}"

mapped = partial(process, mode="validate")
print(list(map(mapped, ["a", "b"])))
```

**Output:** ['validate:a', 'validate:b']

**Airflow task mapping**

```text
from airflow.sdk import dag, task
from pendulum import datetime

@dag(start_date=datetime(2026, 1, 1, tz="UTC"), schedule=None, catchup=False)
def mapped_files():
    @task
    def list_files():
        return ["a.parquet", "b.parquet"]

    @task(max_active_tis_per_dag=5)
    def process(path, mode):
        return {"path": path, "mode": mode, "rows": 10}

    @task
    def summarize(results):
        print(sum(result["rows"] for result in results))

    summarize(process.partial(mode="validate").expand(path=list_files()))

mapped_files()
```

**Generate controlled DAGs**

```text
from airflow.sdk import dag, task
from pendulum import datetime

def create(source):
    @dag(dag_id=f"load_{source}", start_date=datetime(2026, 1, 1, tz="UTC"), schedule="@daily", catchup=False)
    def pipeline():
        @task
        def load():
            print(source)

        load()

    return pipeline()

for source in ["orders", "customers"]:
    globals()[f"load_{source}"] = create(source)
```

## Common Pitfalls

- Querying a database while generating DAGs
- Creating an unlimited number of mapped tasks
- Generating unstable DAG or task IDs
- Returning large mapped results

## Interview Questions

**1. Dynamic DAG or task mapping?**

Dynamic DAGs are created while parsing. Task mapping creates instances at run time.

**2. partial or expand?**

partial supplies constants. expand supplies changing values.

**3. When should mapping move to Spark?**

When scheduling and state overhead outweigh the benefit of separate tasks.

## Links

- DAGs, Tasks and Dependencies
- Partitioning, Repartition and Coalesce
