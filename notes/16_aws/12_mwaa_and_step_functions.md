# MWAA and Step Functions

## Summary

MWAA runs Airflow DAGs. Step Functions coordinates **state-based AWS and service workflows**. Choose from dependencies, integrations, state and operations.

## Key Concepts

| Tool | Strong fit |
|---|---|
| MWAA | Scheduled data DAGs |
| Step Functions Standard | Durable auditable workflows |
| Step Functions Express | High-volume shorter workflows |
| EventBridge Scheduler | Simple schedules |

- MWAA documentation checked for these notes listed Airflow 3.3.1
- Confirm service quotas and version support

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Airflow | MWAA | Managed Service for Apache Airflow |
| Workflow | Step Functions | Workflows |
| Schedule | EventBridge Scheduler | Cloud Scheduler |

## Examples

**Python: a small state machine**

```python
transitions = {"extract": "load", "load": "check", "check": "done"}
state, visited = "extract", []
while state != "done":
    visited.append(state)
    state = transitions[state]
print(visited)
```

**Output:** ['extract', 'load', 'check']

**Python: bounded map batches**

```python
from itertools import batched

print([len(batch) for batch in batched(range(10), 4)])
```

**Output:** [4, 4, 2]

**Python: retry schedule**

```python
interval, rate = 2, 2
print([interval * rate ** attempt for attempt in range(4)])
```

**Output:** [2, 4, 8, 16]

**Step Functions definition**

```text
{
  "StartAt": "RunGlue",
  "States": {
    "RunGlue": {
      "Type": "Task",
      "Resource": "arn:aws:states:::glue:startJobRun.sync",
      "Parameters": {"JobName": "clean-orders"},
      "Retry": [{"ErrorEquals": ["States.TaskFailed"], "IntervalSeconds": 2, "BackoffRate": 2, "MaxAttempts": 3}],
      "End": true
    }
  }
}
```

## Common Pitfalls

- Processing large data inside Airflow workers
- Passing full datasets as state
- Retrying non-idempotent tasks

## Interview Questions

**1. MWAA or Step Functions?**

MWAA suits data DAGs. Step Functions suits service state workflows.

**2. Standard or Express?**

Standard suits durable audited execution. Express suits high-volume shorter work.

**3. What should state contain?**

Small references, IDs and results needed for decisions.

## Links

- Choosing a Tool: Airflow, Dagster, Prefect, Cloud-Native
- Managed Service for Apache Airflow (formerly Cloud Composer) and Workflows
