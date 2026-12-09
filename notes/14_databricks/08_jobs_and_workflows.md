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

## Deep Dive

**A job is a contract with operations**

Name, owner, schedule, parameters, tasks, compute, retries, timeouts, alerts, permissions, tags. Everything declared in a bundle. If a job exists only in the interface, nobody knows why a setting has its value.

**Triggers**

Schedule by cron with time zone. File arrival, for a path. Table update, when tables change. Continuous, always one run active. Manual or API. Use events when arrival is variable: a schedule at 06:00 for data arriving between 05:30 and 07:00 is wrong every second day.

**Time zone trap**

A job at 02:30 in Lisbon time does not exist on one spring night and exists twice in autumn. Use UTC or a time outside 01:00 to 03:00.

**Task design**

One task has one responsibility and can be repeated. Too large: a retry repeats two hours. Too small: 200 tasks of 10 seconds with overhead. Between tasks pass small values (task values), and data by tables. Idempotency is a condition for every retry: delete and insert by date, or MERGE.

**Retries with thought**

Retry network and capacity failures two or three times with delay. Do not retry a failing data test: it will fail again and cost money. Timeouts are necessary: a hanging task without one blocks the next run forever. Set timeout at about 2 to 3 times the p95 duration.

**Concurrency**

max_concurrent_runs of 1 for jobs that write the same table. With queueing, the next waits. Backfills use a separate job or parameter with limited parallelism, writing other partitions.

**Repair run**

Runs only failed and dependent tasks with the same parameters, after a fix. Correct only if successful tasks are still valid: if the first task read "now", the repair mixes two times. Another reason for explicit parameters.

**If/else, for each, run job**

Conditions on values (if the new row count is zero, skip), loops over a list (per country), and jobs calling jobs. Good in moderation. If you need a hundred dynamic dependencies over other systems, Airflow is better.

**Databricks jobs or Airflow?**

All work in Databricks: jobs, less to operate, integrated compute and lineage. Many systems: Airflow calls Databricks jobs. Avoid splitting the logic of one pipeline between both, because nobody sees the complete state.

**Identity**

Run as a service principal with least privilege. Jobs running as a person stop when the person leaves, with a password change or a permission change. A favorite practical question.

**Cost per run**

Tags on job and compute, then system tables give cost per job per day. Alert when a run costs twice its median. Duration alerts find the problem earlier than budget alerts.

**Alert design**

On failure after final retry, on duration above limit, and on "did not start". The last one is missing in most setups: a paused schedule produces no failure. A freshness check on the output finds it.

**Which tasks can be repaired safely?**

```python
tasks = {"extract": ("success", "reads param"), "clean": ("failed", "reads param"), "report": ("skipped", "reads now")}
rerun = [t for t, (s, _) in tasks.items() if s != "success"]
risky = [t for t in rerun if tasks[t][1] == "reads now"]
print(rerun, risky)
```

**Output:** ['clean', 'report'] ['report']

**Timeout and cost alert from history**

```python
import statistics

minutes = [20, 22, 21, 25, 23, 24, 22, 40, 21, 23]
p95 = sorted(minutes)[round(0.95 * len(minutes)) - 1]
print(statistics.median(minutes), p95, p95 * 2, [m for m in minutes if m > 1.5 * statistics.median(minutes)])
```

**Output:** 22.5 40 80 [40]. With ten runs the p95 is the maximum.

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

## Interview Answers in Depth

**How do you design a reliable job?**

**Strong answer:** Idempotent tasks with explicit date parameters, dependencies, limited retries for transient errors, timeouts, one writer, service principal, tests before publication, and alerts on failure, duration and missing output. Defined in code.

**Follow-up: how do you backfill?** The same tasks with date parameters, limited parallelism, separate compute, validated per period.

**The job shows green but data is missing. How?**

**Strong answer:** Empty input treated as success, an exception swallowed, a schedule paused, a wrong date parameter or filter. I add row count and freshness checks on the output.

**Trap:** relying on task status only.

**Databricks jobs or Airflow?**

**Strong answer:** Jobs when work is mainly in Databricks. Airflow when many systems and teams need one orchestrator. I keep pipeline logic in one place.

## Links

- Retries, Catchup and Backfills
- Choosing a Tool: Airflow, Dagster, Prefect, Cloud-Native
