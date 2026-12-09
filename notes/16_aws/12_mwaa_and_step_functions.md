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

## Deep Dive

**Choose by graph and people**

MWAA: many scheduled data DAGs, backfill, Python, community operators, data engineers. Step Functions: state machine as JSON, deep AWS integration, per-execution history, no servers, pay per transition. EventBridge Scheduler: one thing at a time. Glue workflows: simple chains in Glue. Two good sentences per tool are better than a feature list.

**Step Functions, Standard and Express**

Standard: up to one year, exactly-once state execution, charged per transition. Express: up to five minutes, at least once for asynchronous, charged by duration, high volume. A workflow with 1,000 items and 5 transitions each: 5,000 transitions per run. Every minute that is 7.2 million a day, at 25 per million illustrative 180 per day. With Express or batching far less.

**Integrations**

Request-response (fire), .sync (wait for the job), and waitForTaskToken (wait until somebody calls back, with heartbeat). .sync for Glue, EMR, ECS, Batch and nested executions avoids polling loops. The payload limit is 256 KB, so pass S3 references. Distributed Map reads lists from S3 and runs thousands of child executions: limit concurrency to protect services.

**Error handling**

Retry by error name with interval, maximum, backoff, jitter. Catch to a recovery path. States.ALL last. Business errors are not to be retried. Redrive restarts a failed Standard execution at the failed step.

**Idempotent start**

Standard execution names are unique for 90 days: use sales-2026-01-10 and a duplicate event cannot start a second run. Small and excellent detail.

**MWAA environment**

Classes by size, workers scale between minimum and maximum, requirements file with constraints, DAGs on S3, plugins. Failing dependency installation stops the environment update for a long time: test in the local runner. Cost continues when idle. Serverless MWAA options appeared recently, so check.

**Airflow principles remain**

Light DAG files, no processing in workers, idempotent tasks by data interval, deferrable operators, pools for fragile systems, secrets backend (Secrets Manager).

**Network**

Private subnets with NAT or endpoints, otherwise installation and APIs fail. Web server public or private.

**Observability**

Step Functions: execution failed and timed out alarms, X-Ray, logs. MWAA: scheduler heartbeat, queued tasks, DAG processing time, database. And independent freshness check of data.

**Mixed design**

EventBridge rule on S3 arrival starts Step Functions for a file. Airflow handles nightly dependent models. Keep each pipeline's logic in one place.

**Transitions cost**

```python
items, per_item, runs_day, price_per_million = 1000, 5, 1440, 25
transitions = items * per_item * runs_day
batched = (items // 100) * per_item * runs_day
print(transitions, transitions / 1e6 * price_per_million, round(batched / 1e6 * price_per_million, 2))
```

**Output:** 7200000 180.0 1.8. Per day, illustrative, and with 100 items in each batch.

**Unique execution names**

```python
started = set()

def start(name):
    if name in started:
        return "ExecutionAlreadyExists"
    started.add(name)
    return "started"

print(start("sales-2026-01-10"), start("sales-2026-01-10"))
```

**Output:** started ExecutionAlreadyExists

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

## Interview Answers in Depth

**MWAA or Step Functions?**

**Strong answer:** Step Functions for AWS service flows, event-driven, serverless. MWAA for many data DAGs with calendars, backfills and operators beyond AWS. I consider fixed cost, team, and debugging.

**Trap:** running data processing inside Airflow workers.

**How do you avoid starting a workflow twice for one file?**

**Strong answer:** Deterministic execution name or a conditional write in DynamoDB, plus idempotent output, since events come at least once.

**Follow-up: the file is replaced with a new version?** Include the version ID in the name.

**A Step Functions execution fails with a payload error. Why?**

**Strong answer:** State data exceeds 256 KB. I store results in S3 and pass keys, select only needed fields with ResultSelector, and use Distributed Map for lists.

## Links

- Choosing a Tool: Airflow, Dagster, Prefect, Cloud-Native
- Managed Service for Apache Airflow (formerly Cloud Composer) and Workflows
