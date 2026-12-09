# Cloud Run and Cloud Run functions

## Summary

Cloud Run runs containerized services, jobs and workers. Cloud Run functions provides a **function development path** for event and HTTP code.

## Key Concepts

| Resource | Good for |
|---|---|
| Service | HTTP or event requests |
| Job | Work that finishes |
| Worker pool | Continuous background work |
| Function | Small event or HTTP handler |

- Requests can be retried or delivered more than once
- Instances can stop, so keep durable state elsewhere
- Control concurrency to protect databases

## Deep Dive

**Four shapes**

Service: answers requests, scales to zero. Job: runs to the end, with parallel tasks. Worker pool: pulls work continuously. Function: source code for an event or HTTP, built to a container for you. For data engineering: jobs for batch ingestion, services for event handling and APIs.

**Request concurrency**

One instance can handle many requests at once, 80 by default. For I/O-bound work it saves cost. For CPU-heavy parsing set 1 to 4, otherwise requests compete and time out. Instances needed = requests per second x seconds per request / concurrency. 100 x 2 / 20 = 10. Give this formula in an interview.

**Protect the database**

Maximum instances x connections per instance must be below the limit. Set the maximum instances explicitly. Scale to 1,000 instances is excellent for stateless compute and fatal for a PostgreSQL with 100 connections.

**Cold start**

New instances need seconds: container size, imports, connections. Minimum instances of 1 removes most at a fixed cost. Lazy-load heavy libraries, keep the image small, startup CPU boost helps. Background work after the response may be paused if CPU is allocated only during requests.

**Timeouts**

Services up to 60 minutes per request, jobs up to much longer per task. Functions triggered by events have shorter limits. If an event handler needs 40 minutes, it should start a job and return.

**Events**

At least once, unordered. Store the event ID or object generation with the result in a transaction. Return an error only if a retry can help. Returning 500 for an invalid file causes retries for days: acknowledge and send it to quarantine.

**Jobs with many tasks**

CLOUD_RUN_TASK_INDEX and COUNT split work: files where hash(name) % count = index. Each task retries alone, so its output must be idempotent: write by task partition then publish. Uneven files give uneven tasks, so sort by size and distribute.

**Filesystem is memory**

Writing 2 GB in /tmp uses the instance memory and may kill it. Stream to Cloud Storage or mount a volume.

**Identity and access**

A service account for each service, require authentication, call with an identity token, ingress internal where possible. Secrets mounted from Secret Manager with version.

**Deployment**

Revisions are immutable, traffic can be split 95 to 5, rollback is immediate. Deploy without traffic, test with a tag URL, move traffic. Simple and strong in interviews.

**Cost**

Per vCPU-second and memory while serving. A service with constant 24-hour load may cost more than a VM. A job of 10 minutes per day costs cents. Calculate at your traffic.

**When not**

Heavy joins of 500 GB: Spark or BigQuery. Very low latency with state: another design. GPU training for days: other services, although GPUs are offered for inference.

**Instances and connections**

```python
import math

def plan(rps, seconds, concurrency, pool, db_limit):
    instances = math.ceil(rps * seconds / concurrency)
    return instances, instances * pool, db_limit // pool

print(plan(100, 2, 20, 5, 90))
```

**Output:** (10, 50, 18). Instances needed, connections used, and the maximum instances that the database allows.

**Balance files between tasks**

```python
files = [900, 800, 300, 200, 200, 100]
by_index = [sum(files[i::2]) for i in range(2)]
balanced = [0, 0]
for size in sorted(files, reverse=True):
    balanced[balanced.index(min(balanced))] += size
print(by_index, balanced)
```

**Output:** [1400, 1100] [1300, 1200]

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Function | Lambda | Cloud Run functions |
| Container service | ECS | Cloud Run service |
| Batch container | ECS task, AWS Batch | Cloud Run job |

## Examples

**Python: idempotent event handler**

```python
processed = set()

def handle(event):
    if event["id"] in processed:
        return "duplicate"
    processed.add(event["id"])
    return "processed"

print(handle({"id": "e1"}), handle({"id": "e1"}))
```

**Output:** processed duplicate. Production state must be durable.

**Python: split a job by task index**

```python
items = list(range(10))
task_count = 3
print([items[index::task_count] for index in range(task_count)])
```

**Output:** [[0, 3, 6, 9], [1, 4, 7], [2, 5, 8]]

**Python: protect database capacity**

```python
connections, per_instance = 100, 8
print(connections // per_instance)
```

**Output:** 12 maximum instances before reserve and other clients

**Cloud Run job**

```text
gcloud run jobs create load-orders --image=REGION-docker.pkg.dev/PROJECT/apps/loader:1.0 --region=europe-west1 --tasks=3 --max-retries=2
```

## Common Pitfalls

- Storing durable files on local disk
- Allowing unlimited database connections
- Acknowledging before work is durable

## Interview Questions

**1. Service or job?**

A service handles requests. A job runs to completion.

**2. When use a worker pool?**

For continuous background work without an HTTP endpoint.

**3. How do you handle retries?**

Use event IDs, durable state and idempotent effects.

## Interview Answers in Depth

**Cloud Run, functions or Dataflow for incoming files?**

**Strong answer:** Small independent files with simple parsing: function or Cloud Run by event. Many or large files with long work: Cloud Run job or Dataflow. Joins and large aggregation: BigQuery or Spark. I look at size, rate, duration and state.

**How do you handle duplicate events?**

**Strong answer:** Key by object and generation, recorded with the output atomically, deterministic output names or MERGE, and quarantine for permanent errors so they do not retry.

**Trap:** assuming one event means one execution.

**Your service overloads the database under load. What do you do?**

**Strong answer:** Limit maximum instances and pool, add a pooler or queue, batch writes, cache reads, and set timeouts. Autoscaling must respect the weakest dependency.

**Follow-up: requests are then rejected?** A queue such as Pub/Sub or Cloud Tasks smooths the rate.

## Links

- Writing Dockerfiles
- API Ingestion
