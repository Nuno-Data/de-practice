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

## Deep Dive

**Where cron stops being enough**

One script at 2 a.m. needs only cron. The second script needs the first one's result, so you start it at 3 a.m. and hope. One night the first takes 70 minutes, and the second reads yesterday's data without any error. Time was used in place of dependency. Orchestration replaces "it should be finished by now" with "start when it has finished successfully". That one change removes a whole class of silent errors.

**What it remembers for you**

The real product of an orchestrator is memory: which run, for which data, with which parameters, at which attempt, with what result. With this memory you can ask what is missing, rerun only the failed part, process last month again and prove what happened. Cron has no memory. A log file is not memory, because nothing can decide from it.

**Control plane and data plane**

The orchestrator should say "run this query in the warehouse", and wait. It should not pull 50 GB through its own worker. If it does, a large file can stop every other pipeline, and its size limits your data. Small Python steps are fine. Move heavy work to engines made for it.

**Orchestration and choreography**

In orchestration one component knows the complete process. It is easy to see, to rerun and to explain. In choreography each service reacts to events, so teams are independent, but nobody sees the whole. When an order is stuck, you search in five services. Many platforms use events between domains and orchestration within a domain.

**Success of a task is not success of the data**

A task ends with exit code 0. The table may be empty, duplicated or a day old. An orchestrator sees processes, not meaning. So quality checks must be tasks, and publication must depend on them. If a check is separate and nobody waits for it, users see wrong data first.

**State, and who owns it**

If a job keeps its own "last processed date" and the orchestrator also has run dates, they can disagree. A rerun of last Tuesday reads what the job's own state says, which is today. Prefer runs that receive their interval as a parameter and calculate only from it. Then a rerun is the same as the first run.

**Granularity of tasks**

One giant task must be repeated from the beginning. 500 tiny tasks spend more time being scheduled than working. A good boundary is where you would like to restart, where the owner or resource changes, or where a result is published. If a task cannot be explained in one short sentence, it is probably too large.

**What it costs**

A scheduler, database, workers, upgrades, access control, monitoring and knowledge. If everything in the company waits on it, it is a critical system and needs its own recovery plan. A managed service removes part of that work, not the responsibility for your workflows.

**Who watches the watcher**

If the scheduler stops, no task fails, so no failure alert is sent. Everything is quiet, and stale. You need a check from outside: an alert if an expected dataset is not fresh, or a heartbeat that must arrive. This is called a dead man's switch, and it is a favorite question.

**When not to use one**

A single daily query: use the warehouse's scheduled queries. Reacting to one file: a cloud function. Pure SQL models: a dbt job. Add an orchestrator when there are several systems, real dependencies, backfills or people who need to see status.

**The quiet failure, caught from outside**

```python
from datetime import datetime, timedelta

def freshness_alert(last_success, now, expected_every, grace):
    late = now - last_success - expected_every
    return "ok" if late <= grace else f"stale by {late}"

now = datetime(2026, 1, 3, 9, 0)
day, grace = timedelta(days=1), timedelta(hours=2)
print(freshness_alert(datetime(2026, 1, 2, 8, 0), now, day, grace))
print(freshness_alert(datetime(2026, 1, 1, 8, 0), now, day, grace))
```

**Output:** ok, then stale by 1 day, 1:00:00. No task failed on the second day, as nothing ran.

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

## Interview Answers in Depth

**Why do you need an orchestrator and not cron?**

**Strong answer:** I need dependencies on real completion, retries with limits, history, parameters per data interval, backfills, concurrency control and alerts in one place. Cron starts processes at a time and knows nothing more. For one independent job, cron is enough and I would keep it.

**Trap:** describing only a nicer interface.

**The scheduler was down for six hours and nobody noticed. How do you prevent this?**

**Strong answer:** I monitor outcomes from an independent system: freshness of important tables, a heartbeat with a deadline, and scheduler health metrics. The alert must not depend on the component that can fail. Then I check catch-up behavior, so that missed runs are created in a controlled way.

**Follow-up: which tables?** Those with a promise to users, each with its own limit.

**Should transformations run inside the orchestrator?**

**Strong answer:** Light coordination code can. Heavy work belongs in the warehouse, Spark or a container. This isolates failures and dependencies, and lets each part scale by itself.

## Links

- Anatomy of a Data Pipeline
- Choosing a Tool: Airflow, Dagster, Prefect, Cloud-Native
