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

## Deep Dive

**Choose by the shape of work**

Airflow: many dependent scheduled data tasks, backfills, history by data interval, Python definitions, people watching a grid. Workflows: a few API calls with conditions, serverless, cheap, started by event. Scheduler: one thing at a time of day. Cloud Tasks: many independent requests with rate limits. Eventarc: react to something. Using managed Airflow for one daily call means paying for an environment that runs all day.

**What a managed environment is**

GKE or managed workers, a metadata database, scheduler, web server, a bucket for DAGs, logging. It costs even when idle, some hundreds per month at minimum by size. So share one environment among teams with separated permissions, up to a limit where dependencies conflict.

**DAG files**

Copied to a bucket and parsed again and again. Code at top level that queries a database or lists a bucket runs every parse cycle and slows everything. Parsing above a few seconds is a warning. Keep the top level light.

**Dependencies**

One Python environment for all DAGs: package conflicts. Solutions: run work outside, in BigQuery, Spark, Cloud Run jobs or Kubernetes pods, with Airflow only starting and waiting. The best practice in one sentence: Airflow orchestrates, it does not process.

**Deferrable operators**

A task waiting for a 2-hour BigQuery job normally holds a worker slot. Deferrable mode moves waiting to the triggerer, so 200 waits use few slots. With 16 slots and 50 waiting sensors, nothing else runs: the classic deadlock.

**Idempotent operators for BigQuery**

Write to a partition decorator with WRITE_TRUNCATE, not append. Use a deterministic job ID, so retry attaches to the running job. Set location. Labels with dag and task for cost.

**Identity**

Environment's service account has all rights of all DAGs if used directly. Prefer impersonation per task or DAG.

**Upgrades**

Airflow major version 3 changes APIs and removes old ones. Snapshot the environment, create a new one at the new version, test DAGs, move in waves. In-place upgrade is possible for minor versions with caution.

**Workflows detail**

YAML or JSON steps, connectors that wait for long operations, retries with policies, parallel steps, callbacks. State up to limits on memory and step count, so pass references rather than data. At-least-once start from events: idempotency.

**Failure design**

Retry transient errors with exponential delay and limit, no retry for invalid input. Alert on final failure and on lateness. A heartbeat DAG tells whether the scheduler itself lives, with the alert outside Airflow.

**Recovery**

If the environment is lost: DAGs in Git, variables and connections in Secret Manager, history in the database snapshot. Can you recreate within the time you promised? Try.

**Sensors can block everything**

```python
slots, waiting_sensors, ready_tasks = 16, 50, 10
blocked = max(0, slots - waiting_sensors)
deferrable = min(ready_tasks, slots)
print(blocked, deferrable)
```

**Output:** 0 10. Tasks that can start with ordinary sensors, and with deferrable ones.

**Retry with deterministic job identity**

```python
jobs = {}

def submit(job_id):
    if job_id in jobs:
        return "attached"
    jobs[job_id] = "running"
    return "started"

job_id = "sales__load__2026-01-10"
print(submit(job_id), submit(job_id), len(jobs))
```

**Output:** started attached 1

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

## Interview Answers in Depth

**Airflow, Workflows or Scheduler?**

**Strong answer:** One timed action: Scheduler. Short API process with branches: Workflows. Many dependent data tasks with backfill and history: Airflow. I include fixed cost and team knowledge.

**Trap:** Airflow for everything.

**Tasks remain queued though workers look free. Why?**

**Strong answer:** Slots taken by sensors, pool or concurrency limits, scheduler overload from heavy parsing, database pressure, or worker memory. I check each metric and use deferrable operators and lighter DAGs.

**Follow-up: how do you prevent heavy parsing?** No calls at top level and measured parse time in CI.

**How do you make a BigQuery task repeatable?**

**Strong answer:** Partition replacement or merge, explicit interval dates, deterministic job ID, write disposition truncate on that partition, checks before publishing.

## Links

- Choosing a Tool: Airflow, Dagster, Prefect, Cloud-Native
- Airflow Architecture
