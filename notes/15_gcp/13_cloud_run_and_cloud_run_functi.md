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

## Links

- Writing Dockerfiles
- API Ingestion
