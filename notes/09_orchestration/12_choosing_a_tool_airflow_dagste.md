# Choosing a Tool: Airflow, Dagster, Prefect, Cloud-Native

## Summary

Choose an orchestrator from **workflow shape, team skill, integrations, reliability and operating cost**. The simplest tool that meets the need is often best.

## Key Concepts

| Tool | Strong fit | Consider |
|---|---|---|
| Airflow | Scheduled data workflows and integrations | Operational complexity |
| Dagster | Asset-focused data platforms | Its asset model and platform |
| Prefect | Python workflows with flexible execution | Deployment and governance model |
| Step Functions | AWS services and event workflows | AWS coupling |
| Google Workflows | Google Cloud service coordination | GCP coupling |
| dbt | SQL transformations | Not a complete general orchestrator |
| Cron or cloud scheduler | One simple job | Limited dependencies and history |

**Questions to ask**

1. Is work scheduled, event-driven or both?
1. Are data assets the main unit?
1. Which systems must it connect to?
1. Who operates and supports it?
1. What recovery, audit and security are required?

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed Airflow | MWAA | Managed Service for Apache Airflow |
| Service workflow | Step Functions | Workflows |
| Simple schedule | EventBridge Scheduler | Cloud Scheduler |
| Task queue | SQS | Cloud Tasks, Pub/Sub |

## Examples

**Python: compare with weighted criteria**

```python
weights = {"integrations": 4, "team_skill": 5, "low_operations": 3}
scores = {
    "managed Airflow": {"integrations": 5, "team_skill": 4, "low_operations": 3},
    "cloud scheduler": {"integrations": 2, "team_skill": 5, "low_operations": 5},
}
for name, values in scores.items():
    print(name, sum(weights[key] * values[key] for key in weights))
```

**Output:** managed Airflow 49, then cloud scheduler 48. Close scores need a trial and discussion.

**Python: apply a simple decision rule**

```python
def choose(tasks, dependencies, event_driven):
    if tasks == 1 and not dependencies and not event_driven:
        return "simple scheduler"
    if event_driven and tasks < 10:
        return "consider a cloud workflow"
    return "compare orchestrators"

print(choose(1, False, False), "|", choose(20, True, False))
```

**Output:** simple scheduler, then compare orchestrators

**Step Functions (simplified)**

```text
{
  "StartAt": "Load",
  "States": {
    "Load": {
      "Type": "Task",
      "Resource": "arn:aws:states:::glue:startJobRun.sync",
      "Parameters": {"JobName": "load-sales"},
      "Retry": [{"ErrorEquals": ["States.TaskFailed"], "MaxAttempts": 2}],
      "End": true
    }
  }
}
```

**Google Workflows (simplified)**

```text
main:
  steps:
    - call_service:
        call: http.post
        args:
          url: https://example.com/load
          auth:
            type: OIDC
        result: response
    - finish:
        return: ${response.body}
```

**Prefect**

```text
from prefect import flow, task

@task(retries=2, retry_delay_seconds=10)
def extract():
    return [1, 2, 3]

@flow
def pipeline():
    return sum(extract())

if __name__ == "__main__":
    print(pipeline())
```

**Dagster**

```text
import dagster as dg

@dg.asset
def orders():
    return [20, 30]

@dg.asset
def revenue(orders):
    return sum(orders)

defs = dg.Definitions(assets=[orders, revenue])
```

## Common Pitfalls

- Choosing only from popularity
- Ignoring who operates the system
- Migrating every workflow at once
- Comparing list prices without operations and failure cost

## Interview Questions

**1. When would you choose Airflow?**

For many scheduled, dependent data tasks with broad integrations and an operating team.

**2. When is cron enough?**

For one simple, recoverable job with limited dependencies and visibility needs.

**3. How would you evaluate tools?**

Use real workflows and compare reliability, development, integrations, security, operations and cost.

## Links

- Trade-offs and Decision Records
- Airflow Architecture
