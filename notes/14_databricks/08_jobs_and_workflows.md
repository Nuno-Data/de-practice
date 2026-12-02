# Jobs and Workflows

## Summary

Databricks jobs run tasks with dependencies, schedules, parameters and retries. The current product name is **Lakeflow Jobs**.

## Key Concepts

| Feature | Purpose |
|---|---|
| Task | Notebook, script, SQL, pipeline or other work |
| Dependency | Task order |
| Parameter | Run input |
| Job compute | Workload resources |
| Repair run | Rerun selected failed work |
| Notification | Alert people |

- Use idempotent tasks before enabling retries
- Pass small metadata between tasks

## AWS and GCP

| Need | AWS alternative | GCP alternative |
|---|---|---|
| Workflow | MWAA, Step Functions | Managed Service for Apache Airflow, Workflows |
| Schedule | EventBridge Scheduler | Cloud Scheduler |

## Examples

**Python: task order**

```python
from graphlib import TopologicalSorter

tasks = {"clean": {"ingest"}, "quality": {"clean"}, "publish": {"quality"}}
print(list(TopologicalSorter(tasks).static_order()))
```

**Output:** ['ingest', 'clean', 'quality', 'publish']

**Python: choose tasks to repair**

```python
dependencies = {"clean": {"ingest"}, "quality": {"clean"}, "publish": {"quality"}}
repair = {"clean"}
while True:
    extra = {task for task, parents in dependencies.items() if parents & repair} - repair
    if not extra:
        break
    repair |= extra
print(sorted(repair))
```

**Output:** clean, publish and quality need to run.

**Python: run parameters**

```python
def output_path(run_date, region):
    return f"sales/region={region}/date={run_date}"

print(output_path("2026-01-01", "north"))
```

**Output:** sales/region=north/date=2026-01-01

**Databricks job resource (shortened)**

```text
resources:
  jobs:
    daily_sales:
      name: daily-sales
      tasks:
        - task_key: ingest
          notebook_task:
            notebook_path: ../src/ingest.ipynb
        - task_key: publish
          depends_on:
            - task_key: ingest
          notebook_task:
            notebook_path: ../src/publish.ipynb
```

## Common Pitfalls

- Retrying non-idempotent work
- Passing large data as task values
- Running production jobs as a personal account

## Interview Questions

**1. Job or task?**

A job contains one or more tasks.

**2. What is repair run?**

Rerunning failed or selected work within a job run.

**3. Why use a service principal?**

For controlled non-personal production identity.

## Links

- Retries, Catchup and Backfills
- Choosing a Tool: Airflow, Dagster, Prefect, Cloud-Native
