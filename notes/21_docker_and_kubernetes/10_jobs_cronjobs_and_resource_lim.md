# Jobs, CronJobs and Resource Limits

## Summary

A **Job** runs pods until a task completes, with retries. A **CronJob** creates Jobs on a schedule. **Requests** reserve resources for scheduling, **limits** cap use: CPU over the limit is throttled, memory over the limit kills the container. These are the core objects for batch data work on Kubernetes.

## Key Concepts

| Job field | Meaning |
|---|---|
| completions, parallelism | How many successful pods, how many at once |
| backoffLimit | Retries before the Job fails |
| activeDeadlineSeconds | Maximum run time |
| ttlSecondsAfterFinished | Clean up finished Jobs |

**CronJob settings**

| CronJob field | Meaning |
|---|---|
| schedule, timeZone | Cron expression and time zone |
| concurrencyPolicy | Allow, Forbid or Replace overlapping runs |
| startingDeadlineSeconds | Skip a run that is too late |

**QoS classes**

| QoS class | When |
|---|---|
| Guaranteed | Requests equal limits for CPU and memory in every container |
| Burstable | Some requests or limits set |
| BestEffort | None set, evicted first |

- Memory over limit: container killed, OOMKilled, exit code 137
- CPU over limit: throttled, slower but alive
- Indexed Jobs give each pod an index, useful to split partitions

## Deep Dive

**Jobs for batch data work**

A Job creates pods until the required number succeeds. restartPolicy Never creates a new pod per failure (easier to debug, logs of each attempt kept), OnFailure restarts the container in the same pod. backoffLimit caps retries with exponential delay. activeDeadlineSeconds stops runaway jobs. podFailurePolicy can fail fast on non-retryable errors (exit code 2 for bad input) and ignore disruptions (node preemption) so they do not count against retries. ttlSecondsAfterFinished cleans up.

**Parallel patterns**

Fixed completion count with parallelism processes N work items. Indexed Jobs give each pod JOB_COMPLETION_INDEX, so pod 7 processes partition 7: a simple way to split a backfill by day or file. Work queue pattern: pods take items from a queue until empty. For larger batch systems, Kueue adds queuing, quotas and fair sharing across teams.

**CronJobs in depth**

A CronJob creates a Job per schedule. timeZone (stable since 1.27) avoids UTC surprises; without it the controller's time zone applies. concurrencyPolicy Forbid skips a run while the previous is active, Replace kills the old one. startingDeadlineSeconds skips runs that cannot start in time; if too many runs are missed (100), the CronJob stops scheduling and logs an error. CronJobs are fine for simple periodic tasks. For pipelines with dependencies, backfills, data-aware scheduling and observability, use an orchestrator that launches Jobs or pods.

**Requests and limits in depth**

Requests are what the scheduler reserves; the node's allocatable capacity minus the sum of requests decides whether a pod fits. Actual usage can be higher or lower. Limits are enforced at runtime by cgroups. CPU is compressible: over the limit, the container is throttled within each 100 ms period. Memory is not: over the limit, the kernel's OOM killer kills it (exit 137, reason OOMKilled). If a node runs out of memory overall, the kubelet evicts pods, BestEffort first, then Burstable using more than requested.

**Practical settings for data jobs**

Set memory request equal to memory limit for batch jobs: predictable placement and no surprise eviction. Set CPU requests from measured usage. Many teams avoid CPU limits for latency-sensitive services because throttling hurts, but keep them for noisy batch jobs on shared nodes. Measure with metrics (container_memory_working_set_bytes, throttling counters) and right-size; tools like the Vertical Pod Autoscaler in recommendation mode help.

**JVM and Python memory**

The JVM sizes its heap from the container limit (MaxRAMPercentage), but off-heap memory, metaspace and native libraries add to it. pandas and pyarrow allocate native memory outside Python's view. Leave headroom: a job that uses 1.9 GB of a 2 GB limit will be killed by the next spike.

**Cost: bin packing and spot**

Requests drive node count, so oversized requests waste money even if usage is low. Batch jobs that can retry fit spot or preemptible nodes at a large discount; use node affinity and tolerations to place them there and keep drivers or coordinators on on-demand nodes. Cluster autoscalers (Karpenter, GKE autoscaler) add nodes for pending pods and remove empty ones.

**Indexed job: one partition per pod**

```python
from datetime import date, timedelta

start, completions = date(2026, 11, 1), 30
def partition_for(index):
    return (start + timedelta(days=index)).isoformat()

print(partition_for(0), partition_for(29), completions)
```

**Output:** 2026-11-01 2026-11-30 30. A 30-day backfill as an Indexed Job: pod i processes day i, with parallelism controlling how many run at once.

**Right-sizing from measured usage**

```sql
CREATE TABLE usage AS SELECT 'etl' AS job, mem_mi FROM (VALUES (1100), (1250), (1180), (1900), (1300), (1220), (1270), (1150), (1310), (1240)) AS t(mem_mi);
SELECT job, quantile_cont(mem_mi, 0.95) AS p95, CAST(ceil(MAX(mem_mi) * 1.25 / 256) * 256 AS INTEGER) AS limit_mi FROM usage GROUP BY job;
```

**Result:** p95 about 1634 MiB and a limit of 2560 MiB: peak plus 25 percent headroom, rounded up to 256 MiB steps.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Batch containers without a cluster | AWS Batch, ECS scheduled tasks | Cloud Run jobs with Cloud Scheduler |
| Batch on Kubernetes | EKS with Karpenter | GKE, Batch on GKE |
| Cheap interruptible nodes | Spot Instances | Spot VMs |

## Examples

**cronjob.yaml (not run here)**

```text
apiVersion: batch/v1
kind: CronJob
metadata: {name: daily-orders}
spec:
  schedule: "0 2 * * *"
  timeZone: Europe/Lisbon
  concurrencyPolicy: Forbid
  jobTemplate:
    spec:
      backoffLimit: 3
      activeDeadlineSeconds: 3600
      ttlSecondsAfterFinished: 86400
      template:
        spec:
          restartPolicy: Never
          containers:
            - name: etl
              image: registry.example.com/etl:1.4.2
              args: ["--date", "yesterday"]
              resources:
                requests: {cpu: "1", memory: 2Gi}
                limits: {memory: 2Gi}
```

**Python: QoS class**

```python
def qos(requests, limits):
    if not requests and not limits:
        return "BestEffort"
    if limits and requests == limits and {"cpu", "memory"} <= limits.keys():
        return "Guaranteed"
    return "Burstable"

print(qos({}, {}), qos({"cpu": "1", "memory": "2Gi"}, {"cpu": "1", "memory": "2Gi"}), qos({"cpu": "1", "memory": "2Gi"}, {"memory": "2Gi"}))
```

**Output:** BestEffort Guaranteed Burstable

**Python: does the pod fit on the node**

```python
node_free = {"cpu_m": 3500, "mem_mi": 6144}
pod = {"cpu_m": 1000, "mem_mi": 2048}
print(min(node_free["cpu_m"] // pod["cpu_m"], node_free["mem_mi"] // pod["mem_mi"]))
```

**Output:** 3. The scheduler uses requests, not real usage, so three pods fit.

## Common Pitfalls

- No memory limit, so one job can starve a node
- CPU limits so tight that jobs are throttled and slow
- concurrencyPolicy Allow on a long job, so runs overlap and write twice
- Forgetting the time zone, so the job runs at 02:00 UTC

## Interview Questions

**1. Requests or limits?**

Requests reserve capacity and drive scheduling. Limits cap usage at runtime.

**2. What does exit code 137 mean?**

The container was killed, usually OOMKilled for passing its memory limit.

**3. How do you prevent overlapping CronJob runs?**

concurrencyPolicy Forbid, plus idempotent jobs.

## Interview Answers in Depth

**A Spark or Python job on Kubernetes keeps failing with exit code 137. What do you do?**

**Strong answer:** Confirm OOMKilled in the pod status and events, compare memory usage with the limit, look for native memory (pyarrow, JVM off-heap) and data skew, then increase the limit or overhead, reduce partition sizes or fix the skew. Set request equal to limit for predictability.

**Follow-up: and if it is evicted rather than OOMKilled?** The node was under memory or disk pressure: set requests correctly and ephemeral-storage requests.

**CronJob or Airflow?**

**Strong answer:** CronJob for independent periodic tasks. An orchestrator when there are dependencies, backfills, SLAs, retries per step and lineage.

**Why does my job run slowly with low CPU usage?**

**Strong answer:** Likely CPU throttling from a tight limit, or waiting on I/O. Check throttling metrics.

**Trap:** setting very low requests to fit more pods, then getting evictions.

## Links

- Scheduling, Intervals and Time Zones
- Idempotency and Reprocessing
