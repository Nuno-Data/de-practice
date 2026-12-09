# Running Airflow and Spark on Kubernetes

## Summary

Kubernetes can run both the **orchestrator** and the **compute**. Airflow runs each task in its own pod with the KubernetesExecutor or KubernetesPodOperator. Spark runs natively on Kubernetes: the driver is a pod that requests executor pods. This gives isolated dependencies and elastic capacity at the price of operating the cluster.

## Key Concepts

| Option | How it works | Good for |
|---|---|---|
| KubernetesExecutor | Every Airflow task runs in a new pod | Isolation, scaling to zero |
| CeleryExecutor | Long-running workers take tasks | Many short tasks, low latency |
| KubernetesPodOperator | A task that runs any container image | Jobs with their own dependencies |
| spark-submit to k8s | Driver pod creates executor pods | Spark without YARN |
| Spark Operator | SparkApplication custom resource | Declarative, managed Spark jobs |

**Spark on Kubernetes**

- Master URL k8s://https://<api-server>, a container image with Spark and your code
- Executor pod memory = executor memory + overhead (default 10 percent, minimum 384 MiB)
- Dynamic allocation needs shuffle tracking or an external shuffle service
- Spot nodes for executors, on-demand for the driver

**Airflow on Kubernetes**

- The official Apache Airflow Helm chart
- DAGs delivered by git-sync, baked into the image, or a shared volume
- Logs to object storage because task pods disappear

## Deep Dive

**Why run data tools on Kubernetes**

Companies that already run a Kubernetes platform want data workloads on it too: one way to deploy, secure, observe and pay. Each Airflow task or Spark job can use its own image with its own dependencies, so teams stop fighting over library versions on shared workers. Capacity is elastic: nodes appear for a big nightly backfill and disappear afterwards. The price is operational complexity that managed services (MWAA, Composer, EMR Serverless, serverless Spark, Databricks) otherwise handle.

**Airflow components on Kubernetes**

The official chart deploys the API server and UI, scheduler, DAG processor, triggerer, and a metadata database (use a managed Postgres in production, not the bundled one). With KubernetesExecutor, the scheduler creates one pod per task instance; the pod runs the task and exits. With CeleryExecutor, worker Deployments pull tasks from a broker (Redis); KEDA can scale workers on queued tasks. Airflow supports multiple executors at once, so latency-sensitive tasks can use Celery and heavy isolated ones Kubernetes.

**KubernetesPodOperator**

Runs any container image as a task, independent of the Airflow image. This is the cleanest separation: Airflow orchestrates, your job image contains code and dependencies, built and versioned by its own CI. Pass the logical date as an argument for idempotent partitions. Set resources, node selectors for spot pools, and service accounts with workload identity. Use deferrable mode to free worker slots while pods run.

**DAG delivery**

Baking DAGs into the image gives versioned, reproducible deployments but needs a rebuild for each DAG change. git-sync sidecars pull DAGs from a repository branch, fast to update but less controlled. DAG bundles (Airflow 3) formalize versioned DAG sources. Choose based on change frequency and audit needs.

**Spark on Kubernetes**

spark-submit with master k8s://... creates a driver pod. The driver requests executor pods from the API server with the configured image, cores and memory, and deletes them at the end. Pod templates set tolerations, node selectors, volumes and sidecars. The Kubeflow Spark Operator adds a SparkApplication resource with restart policies, monitoring and scheduled applications, easier to manage declaratively and from Airflow.

**Spark specifics to know**

Executor pod memory equals spark.executor.memory plus memoryOverhead (default factor 0.10, minimum 384 MiB) plus PySpark memory if set; Python workers live in the overhead, so PySpark jobs often need a higher overheadFactor. Dynamic allocation works with shuffle tracking (spark.dynamicAllocation.shuffleTracking.enabled), which keeps executors holding shuffle data alive. Spot interruptions lose executors and their shuffle files; Spark recomputes, but frequent losses slow jobs, so decommissioning and storage migration settings help. Use local SSD for spark.local.dir. Event logs go to object storage for the history server.

**Observability**

Pods vanish after tasks finish, so logs must go to object storage or a log system (remote logging in Airflow, a log agent DaemonSet). Export metrics: Airflow StatsD or OpenTelemetry, Spark metrics to Prometheus. Track pod startup time, image pull time and pending time, which add latency that does not exist on long-running workers.

**Cost and capacity**

Separate node pools: system, Airflow core on on-demand, task pods and Spark executors on spot with autoscaling. Use ResourceQuotas per team namespace, and priority classes so production pipelines preempt development jobs.

**Choosing managed versus self-run**

Self-run when you already have a strong Kubernetes platform, need customization, or must run in a specific environment. Managed when the team is small or wants to focus on pipelines. Many companies use managed Airflow plus KubernetesPodOperator into their own cluster, a pragmatic middle ground.

**PySpark needs more overhead**

```python
def executor_pod_mib(heap, overhead_factor=0.10, pyspark_mib=0, minimum=384):
    return heap + max(int(heap * overhead_factor), minimum) + pyspark_mib

jvm_only = executor_pod_mib(4096)
pyspark = executor_pod_mib(4096, overhead_factor=0.4)
print(jvm_only, pyspark)
```

**Output:** 4505 5734. With an overhead factor of 0.4 for Python workers, the pod requests about 1.2 GiB more than a pure JVM job.

**Executors lost to spot interruptions**

```python
import random

random.seed(7)
executors, rate = 40, 0.05
lost = sum(random.random() < rate for _ in range(executors))
print(lost, "executors lost; their shuffle data is recomputed unless decommissioning migrates it")
```

**Output:** 2 executors lost with seed 7, as expected at a 5 percent rate: cheap capacity, but plan for recomputation.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed Airflow | MWAA | Managed Service for Apache Airflow (Composer, runs on GKE) |
| Spark on Kubernetes | EMR on EKS | Managed Service for Apache Spark (serverless batches, GKE option) |
| Run a container task | ECS RunTask, AWS Batch | Cloud Run jobs |

## Examples

**Python: executor pod memory**

```python
def pod_memory_mib(executor_mib, factor=0.10, minimum=384):
    return executor_mib + max(int(executor_mib * factor), minimum)

print(pod_memory_mib(2048), pod_memory_mib(8192))
```

**Output:** 2432 9011. Small executors get the 384 MiB minimum, larger ones 10 percent.

**Python: how many executors fit**

```python
node_mem_mib, node_cores, reserved_mib = 32768, 8, 2048
exec_mem, exec_cores = 9011, 2
print(min((node_mem_mib - reserved_mib) // exec_mem, node_cores // exec_cores))
```

**Output:** 3. Memory, not CPU, limits this node to three executors.

**SQL: task duration per executor type**

```sql
CREATE TABLE runs AS SELECT * FROM (VALUES ('k8s', 'extract', 45, 30), ('k8s', 'load', 40, 120), ('celery', 'extract', 2, 30), ('celery', 'load', 2, 120)) AS t(executor, task, startup_s, work_s);
SELECT executor, SUM(startup_s) AS startup, SUM(startup_s + work_s) AS total FROM runs GROUP BY executor ORDER BY executor;
```

**Result:** celery 4 and 154, k8s 85 and 235. Pod startup adds overhead, which matters for many short tasks. Illustrative numbers.

**Airflow: KubernetesPodOperator (not run here)**

```text
from airflow.providers.cncf.kubernetes.operators.pod import KubernetesPodOperator

load = KubernetesPodOperator(
    task_id="load_orders",
    name="load-orders",
    namespace="data",
    image="registry.example.com/etl:1.4.2",
    arguments=["--date", "{{ ds }}"],
    container_resources={"requests": {"cpu": "1", "memory": "2Gi"}, "limits": {"memory": "2Gi"}},
    get_logs=True,
)
```

## Common Pitfalls

- Task logs lost because they stay in deleted pods
- Executors on spot nodes without handling lost shuffle data
- Underestimating memory overhead, so executors are OOMKilled
- Large Airflow images rebuilt for every DAG change

## Interview Questions

**1. KubernetesExecutor or CeleryExecutor?**

KubernetesExecutor for isolation and scale to zero, Celery for many short tasks with low start latency. Both can be combined.

**2. How does Spark run on Kubernetes?**

spark-submit creates a driver pod, which asks the API server for executor pods and cleans them up at the end.

**3. Why are Spark executors OOMKilled on Kubernetes?**

The pod limit includes memory overhead outside the JVM heap. Increase overhead or memory.

## Interview Answers in Depth

**How would you run Airflow on Kubernetes in production?**

**Strong answer:** The official chart pinned and managed through GitOps, managed Postgres for metadata, KubernetesExecutor or Celery plus Kubernetes depending on task profile, DAGs in versioned images or bundles, remote logging to object storage, workload identity for cloud access, tasks running as KubernetesPodOperator with their own images on autoscaled spot node pools, and monitoring of scheduler health and task latency.

**Follow-up: why not use MWAA or Composer?** I would, unless we have a mature Kubernetes platform or special requirements. Managed Airflow plus pod tasks is a good middle ground.

**Spark executors on Kubernetes are OOMKilled although the heap looks fine. Why?**

**Strong answer:** The pod limit covers heap plus overhead; Python workers, Arrow buffers and off-heap memory use the overhead. Increase memoryOverheadFactor or executor memory.

**What is the downside of KubernetesExecutor?**

**Strong answer:** Pod startup latency per task, noticeable with many short tasks, and more load on the API server.

**Trap:** claiming Spark on Kubernetes is always cheaper than managed Spark without counting operations.

## Links

- Airflow Architecture
- Memory Management and Tuning
