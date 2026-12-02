# Managed Service for Apache Airflow (formerly Cloud Composer) and Workflows

## Summary

Managed Airflow suits **data DAGs and integrations**. Workflows suits coordination of services and APIs. Use Cloud Scheduler for simple time-based starts.

## Key Concepts

| Tool | Strong fit |
|---|---|
| Managed Airflow | Dependent scheduled data work |
| Workflows | Service and API steps |
| Cloud Scheduler | Simple cron |
| Cloud Tasks | Controlled asynchronous requests |

- API and CLI names can still use Composer
- Managed Airflow versions determine available features

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Airflow | MWAA | Managed Service for Apache Airflow |
| Service workflow | Step Functions | Workflows |
| Schedule | EventBridge Scheduler | Cloud Scheduler |

## Examples

**Python: choose an orchestrator**

```python
def choose(tasks, data_dependencies, http_steps):
    if tasks == 1:
        return "Cloud Scheduler"
    if http_steps and not data_dependencies:
        return "Workflows"
    return "Managed Airflow"

print(choose(1, False, False), choose(5, False, True), choose(20, True, False))
```

**Output:** Cloud Scheduler Workflows Managed Airflow

**Python: workflow retry delays**

```python
print([min(60, 2 ** attempt) for attempt in range(7)])
```

**Output:** [1, 2, 4, 8, 16, 32, 60]

**Python: validate dependencies**

```python
from graphlib import TopologicalSorter

print(list(TopologicalSorter({"load": {"extract"}, "check": {"load"}}).static_order()))
```

**Output:** ['extract', 'load', 'check']

**Google Workflows**

```text
main:
  steps:
    - load:
        call: googleapis.bigquery.v2.jobs.query
        args:
          projectId: project-id
          body:
            query: SELECT 1
            useLegacySql: false
        result: query_result
    - finish:
        return: ${query_result.jobReference.jobId}
```

## Common Pitfalls

- Running data processing inside Airflow workers
- Using Managed Airflow for one simple request
- Retrying without idempotency

## Interview Questions

**1. Airflow or Workflows?**

Airflow suits data DAGs. Workflows suits service coordination.

**2. What is Cloud Scheduler for?**

Starting supported targets on a schedule.

**3. Why do names still say Composer?**

The service was renamed, but API identifiers can remain.

## Links

- Choosing a Tool: Airflow, Dagster, Prefect, Cloud-Native
- Airflow Architecture
