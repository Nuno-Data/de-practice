# Airflow Architecture

## Summary

Airflow separates DAG parsing, scheduling, execution, APIs and metadata. Understanding these parts helps locate failures and scale safely.

## Key Concepts

| Component | Responsibility |
|---|---|
| DAG processor | Parses and serializes DAGs |
| Scheduler | Finds and queues ready tasks |
| Executor | Chooses how tasks run |
| Worker | Runs task code |
| API server | Serves the UI, REST API and task execution API |
| Triggerer | Runs async triggers for deferred tasks |
| Metadata database | Stores runs and state |

- In Airflow 3, workers use the Task Execution API instead of direct metadata database access
- The DAG processor runs separately from the scheduler
- A **DAG bundle** is a source of DAG files

## AWS and GCP

| Responsibility | AWS MWAA | GCP Managed Airflow |
|---|---|---|
| Managed control plane | Yes | Yes |
| DAG files | S3 | Environment storage bucket |
| Logs | CloudWatch | Cloud Logging |
| Access | IAM and network settings | IAM and network settings |

## Examples

**Python: follow a simplified task lifecycle**

```python
allowed = {
    "scheduled": {"queued"},
    "queued": {"running"},
    "running": {"success", "failed", "up_for_retry", "deferred"},
    "up_for_retry": {"scheduled"},
    "deferred": {"scheduled"},
}

path = ["scheduled", "queued", "running", "up_for_retry", "scheduled", "queued", "running", "success"]
print(all(after in allowed[before] for before, after in zip(path, path[1:])))
```

**Output:** True. Real Airflow has more states.

**Python: estimate simultaneous tasks**

```python
limits = {"worker_slots": 32, "global_parallelism": 24, "pool_slots": 8}
print(min(limits.values()))
```

**Output:** 8 for tasks using that pool, before DAG and task limits

**Start local components (Linux or container)**

```text
airflow db migrate
airflow api-server
airflow scheduler
airflow dag-processor
airflow triggerer
```

Run the long-lived components separately. airflow standalone is intended for local development.

**Failure guide**

| Symptom | Check first |
|---|---|
| DAG is missing | DAG processor and import errors |
| Task stays queued | Executor, workers and pools |
| Deferred task never resumes | Triggerer and its logs |
| UI is unavailable | API server |
| State changes fail | API server, database and network |

## Common Pitfalls

- Running heavy work while a DAG file is parsed
- Accessing the metadata database directly from tasks
- Scaling workers without checking the database and pools
- Forgetting the DAG processor or triggerer

## Interview Questions

**1. Scheduler or executor?**

The scheduler decides what is ready. The executor determines how it is run.

**2. What does the triggerer do?**

It runs asynchronous triggers for deferred tasks.

**3. What changed in Airflow 3?**

Examples include the separate task execution API, DAG processor requirements and airflow.sdk authoring imports.

## Links

- Distributed Systems Basics
- Running Airflow and Spark on Kubernetes
