# What Orchestration Solves

## Summary

Orchestration coordinates **when work runs, in what order, with which inputs, and what happens after failure**. It should manage pipelines rather than do heavy data processing itself.

## Key Concepts

| Need | Orchestrator feature |
|---|---|
| Order | Dependencies |
| Timing | Schedules and triggers |
| Recovery | Retries and reruns |
| Visibility | Status, logs and history |
| Resource control | Pools and concurrency limits |
| Parameters | Run configuration |

- A **scheduler** decides when work is ready
- An **executor or worker** runs it
- **Choreography** lets services react to events without one central controller

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed Airflow | MWAA | Managed Service for Apache Airflow (formerly Cloud Composer) |
| Workflow service | Step Functions | Workflows |
| Simple schedule | EventBridge Scheduler | Cloud Scheduler |
| Events | EventBridge | Eventarc, Pub/Sub |

## Examples

**Python: run dependencies in order**

```python
from graphlib import TopologicalSorter

dependencies = {"transform": {"extract"}, "check": {"transform"}, "publish": {"check"}}
print(list(TopologicalSorter(dependencies).static_order()))
```

**Output:** ['extract', 'transform', 'check', 'publish']

**Python: stop downstream work after failure**

```python
tasks = {"extract": [], "transform": ["extract"], "publish": ["transform"], "audit": []}
outcomes = {"extract": True, "transform": False, "audit": True}
states = {}
for name, upstream in tasks.items():
    if any(states[parent] != "success" for parent in upstream):
        states[name] = "upstream_failed"
    else:
        states[name] = "success" if outcomes[name] else "failed"
print(states)
```

**Output:** transform failed, publish is upstream_failed, and audit succeeds.

**SQL: record orchestration state**

```sql
CREATE TABLE task_runs (
    run_id TEXT, task_id TEXT, attempt INTEGER, status TEXT,
    PRIMARY KEY (run_id, task_id, attempt)
);
INSERT INTO task_runs VALUES ('r1', 'load', 1, 'failed'), ('r1', 'load', 2, 'success');
SELECT task_id, status FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY run_id, task_id ORDER BY attempt DESC) AS rn
    FROM task_runs
) AS x WHERE rn = 1;
```

**Result:** load succeeded on its latest attempt.

## Common Pitfalls

- Using an orchestrator as a distributed compute engine
- Treating task success as proof of correct data
- Scheduling one large task with no useful recovery points
- Adding an orchestrator when a simple schedule is enough

## Interview Questions

**1. What does orchestration add beyond cron?**

Dependencies, retries, history, visibility, parameters and coordinated recovery.

**2. Orchestration or choreography?**

Orchestration has a coordinating workflow. Choreography uses independent event reactions.

**3. What should an orchestrator not do?**

Process large datasets in its control process when a suitable engine can do it.

## Links

- Anatomy of a Data Pipeline
- Choosing a Tool: Airflow, Dagster, Prefect, Cloud-Native
