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

## Deep Dive

**Follow one task from file to result**

1. The DAG processor reads the Python file, executes it, and stores a serialized description in the metadata database
1. The scheduler reads descriptions and time, creates a DAG run, and finds tasks whose dependencies are met
1. It checks pools and concurrency limits, and marks tasks as queued
1. The executor gives them to a worker, a process, container or pod
1. The worker runs the code and reports state. In Airflow 3 this goes through the Task Execution API
1. The scheduler sees the success and looks at downstream tasks

When something is stuck, ask at which step. That is a complete debugging method, and a strong interview answer.

**Parsing is execution**

The file is run again and again, not only when a task runs. Top-level code that calls an API makes each parse slow, fails all its DAGs when the API is down, and puts load on it all day. A file that takes 30 seconds to parse delays every change. Only define structure at the top level. Imports of heavy libraries also count: import inside the task.

**The metadata database is the heart**

Every state change goes through it. If it is slow, everything is slow. Use PostgreSQL or MySQL of proper size, limit connections, and delete old history regularly, because years of task instances make queries heavy. Back it up before upgrades. In Airflow 3, task code should not access it directly.

**Executors**

| Executor | How tasks run | Fits |
|---|---|---|
| Local | Processes on one machine | Small, simple |
| Celery | Queue and fixed workers | Many short tasks |
| Kubernetes | One pod for each task | Isolation, variable load |

Celery starts tasks quickly and shares an environment between them. Kubernetes isolates dependencies and resources, with a start time of many seconds per task. Airflow allows several executors at once, so short and heavy tasks can be separated.

**Where can a task wait?**

Waiting for upstream, for the scheduler, for max active runs, for max active tasks, for a pool slot, for a worker slot, for a Kubernetes pod, or for an external system. Each has a different fix. Adding workers helps only for one of them. Before scaling, find which limit is reached.

**Zombies and lost tasks**

A worker may be killed for memory, and the task stays in running. Heartbeats let the scheduler detect this and fail or retry. The external job it started may continue to run. So before starting again, a good task checks if its earlier external job is still running, and can attach to it. Give it a deterministic name that includes the run.

**High availability**

Several schedulers can work together, coordinated by the database. The database must also be highly available. Triggerers need more than one instance, and workers should be in different zones. Test by stopping each.

**Triggerer**

One process holds thousands of waits asynchronously, so a worker need not sit idle for three hours while Spark runs. A blocking call in a trigger stops them all.

**DAG versioning**

A run that started with one version and continues after a deployment used to be confusing. Airflow 3 keeps versions of the structure, and bundles define where code comes from. Still, changing a running DAG is risky. Deploy between runs, or add new task IDs rather than changing meaning.

**What to monitor**

Scheduler heartbeat, parse time, queued and running tasks, time waiting in queue, pool use, database latency, worker memory, failed tasks, and above all the freshness of results.

**Which limit stops the task?**

```python
def blocked_by(limits, used):
    return [name for name, limit in limits.items() if used[name] >= limit]

limits = {"worker_slots": 64, "pool_warehouse": 8, "dag_active_tasks": 16}
used = {"worker_slots": 20, "pool_warehouse": 8, "dag_active_tasks": 9}
print(blocked_by(limits, used))
```

**Output:** ['pool_warehouse']. Adding workers would change nothing.

**Parse load in numbers**

```python
files, seconds, processes, interval = 300, 2.0, 4, 30
print(files * seconds / processes, files * 0.1 / processes, interval)
```

**Output:** 150.0 7.5 30. With 2 seconds per file a full pass takes 150 seconds instead of the 30 wanted. With 0.1 it takes 7.5.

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

## Interview Answers in Depth

**Explain the Airflow components.**

**Strong answer:** I follow a task: the DAG processor parses, the scheduler creates runs and queues ready tasks, the executor launches them on workers, workers report state, through the Task Execution API in version 3, and the metadata database stores it. The API server serves the interface and APIs, and the triggerer handles deferred waits.

**Tasks stay in queued for a long time. What do you check?**

**Strong answer:** Scheduler health, pool slots, DAG and task concurrency, worker or pod capacity, executor errors, database latency and priority. I compare each limit with its use, as each has a different fix. I look at whether one DAG takes everything.

**Trap:** immediately adding workers.

**Celery or Kubernetes executor?**

**Strong answer:** Celery for many short tasks with a common environment and low start time. Kubernetes for isolation, different images and bursts, accepting start time and cluster operation. They can be combined.

**Follow-up: what if a task needs 60 GB?** A pod with that size, or better, send the work to an engine.

## Links

- Distributed Systems Basics
- Running Airflow and Spark on Kubernetes
