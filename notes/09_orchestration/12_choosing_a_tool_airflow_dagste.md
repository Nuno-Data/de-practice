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

## Deep Dive

**The tool is the smaller decision**

Idempotent tasks, clear intervals, quality gates and ownership matter more than which orchestrator you use. A team with these habits succeeds with any of them. Without these, the newest tool makes the same failures look nicer. Start an answer with this and you sound like someone who has operated a platform.

**What differs: the central idea**

| Tool | The main unit | Natural question |
|---|---|---|
| Airflow | Task and run | Did the job run? |
| Dagster | Data asset | Is the table up to date? |
| Prefect | Python flow | Did my function succeed? |
| Step Functions | State machine | Which state is it in? |
| dbt | SQL model | Which models to build? |

Airflow has added assets, and others have added schedules, so they are becoming similar. Still the central idea shapes how you think and how people use it.

**Airflow: strengths and costs**

Very large community, providers for almost everything, managed services on AWS and Google Cloud, and many people who know it. Costs: several components, upgrades, parse-time rules, and historically weak awareness of data. A safe choice for scheduled, mixed workloads.

**Dagster**

Assets with lineage, partitions, checks and local development are part of the model. It helps teams that think in datasets. The team must learn its concepts, and the ecosystem is smaller.

**Prefect**

Very natural Python, dynamic flows, easy start, with execution separated from coordination. Governance and structure depend more on your conventions.

**Cloud-native**

Step Functions, Google Workflows, EventBridge, and Cloud Scheduler need no servers, scale well and integrate with permissions. They suit service coordination and events. Less suited for backfills by date, data lineage and complex calendars. Definitions are in JSON or YAML, which becomes hard to read when logic grows. Limits on state size and history need checking.

**Platform-integrated**

Databricks has its own jobs, warehouses have tasks and scheduled queries, and dbt platforms run models. If all work happens within one platform, its scheduler may be enough. As soon as you must coordinate three systems, you need something above them.

**Managed or self-hosted**

Managed reduces operation and limits freedom of versions and plugins. Cost usually begins at a few hundred euros per month even when idle. Self-hosting requires people for upgrades, security, database and on-call. Half an engineer's time normally costs more than the managed service. Make this calculation explicit.

**Evaluation that gives an answer**

Choose three real pipelines: an easy one, one with backfill and late data, and one with several systems. Build them in two tools. Measure time to build, to find a failure, to rerun a past day, to onboard a person, and monthly cost. Two weeks of testing beat a month of reading.

**Migration**

Never all at once. Keep business logic independent of the tool, so a migration is about coordination only. Move by domain, run both for a period with one clear owner per table, and stop the old one. If both write, you have a new problem. Estimate also the migration of history, alerts and permissions.

**Reasons to stay**

The existing tool is often good enough. A migration of 400 DAGs can take a year and produce no business value. Improve parsing, testing, pools and standards first. Saying no to a migration is sometimes the senior answer.

**Security and tenancy**

Who may see logs, run jobs and use credentials? Can teams be separated? Is there an audit? Does it work with your identity provider? These may decide before any feature.

**Total cost, not price**

```python
def yearly(service, engineer_share, engineer_cost=70_000):
    return service * 12 + engineer_share * engineer_cost

print(yearly(800, 0.1), yearly(250, 0.5))
```

**Output:** 16600.0 38000.0. With these illustrative numbers the managed service, which looks three times more expensive, costs less than half in total.

**Must-haves before scores**

```python
tools = {"A": {"backfill": True, "tenancy": True, "score": 7}, "B": {"backfill": False, "tenancy": True, "score": 9}, "C": {"backfill": True, "tenancy": True, "score": 6}}
must = ("backfill", "tenancy")
valid = {n: t["score"] for n, t in tools.items() if all(t[m] for m in must)}
print(max(valid, key=valid.get), sorted(valid))
```

**Output:** A ['A', 'C']. B has the best score and fails a requirement.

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

## Interview Answers in Depth

**Airflow, Dagster or Prefect?**

**Strong answer:** I ask about the workload, team, existing systems and operations. Airflow for broad integration and scheduled mixed work with a large talent pool. Dagster when datasets, partitions and lineage are the center. Prefect for flexible Python flows. I test two on real pipelines, including a backfill and a failure. Habits such as idempotency matter more than the choice.

**Trap:** recommending the newest with no context.

**When would you use Step Functions instead of Airflow?**

**Strong answer:** For coordination of AWS services, event-driven processes, per-item workflows, high numbers of short executions and no servers to run. Airflow for date-based data pipelines, backfills, many external systems and analyst visibility. They can work together.

**Follow-up: how would you handle a large payload?** Put it in S3 and pass the reference.

**Your manager wants to migrate 400 DAGs to a new tool. What do you say?**

**Strong answer:** I ask which problem it solves and measure it. I estimate effort, double operation and risk, try improvements in the current tool, and run a pilot on three pipelines. If the benefit holds, I migrate by domain with clear ownership, comparison and a stop date for the old one.

## Links

- Trade-offs and Decision Records
- Airflow Architecture
