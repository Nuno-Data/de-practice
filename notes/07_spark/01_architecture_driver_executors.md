# Architecture: Driver, Executors, Cluster Manager

## Summary

Spark splits work across a cluster. The **driver** plans the work, **executors** run tasks and keep data, and the **cluster manager** provides resources.

## Key Concepts

| Component | Responsibility |
|---|---|
| Driver | Runs the application and creates plans |
| Executor | Runs tasks and stores cached blocks |
| Task slot | Runs one task at a time, based on cores and task settings |
| Cluster manager | Allocates resources |
| SparkSession | Entry point to Spark SQL and DataFrames |

- **Client mode:** the driver runs with the client
- **Cluster mode:** the driver runs in the cluster
- **Local mode:** driver and tasks run on one machine
- Common cluster managers are Standalone, YARN and Kubernetes

## Deep Dive

**What problem the architecture solves**

One machine can read perhaps a few gigabytes per second and hold a limited amount in memory. To process terabytes in minutes, you split the data into pieces and let many machines work at once. That creates three new problems: someone must decide who does what, machines fail in the middle, and pieces must sometimes be brought together. Spark's architecture is a set of answers. The driver decides, the executors do, and lineage plus retries handle failure.

**The driver: a brain, not a muscle**

The driver runs your main program. It builds plans, turns them into stages and tasks, decides where tasks should run, and tracks their results. It does not process the rows of your DataFrames, with important exceptions. When you call collect, all rows travel to it. When you broadcast a table, the data usually passes through it. When you have hundreds of thousands of tasks or files, it must remember information about each. So a driver can run out of memory although every executor is healthy. If the driver dies, the application normally dies with it.

**Executors: long-lived workers**

An executor is a process, normally a JVM, that starts for your application and stays until it ends or is released. It has a number of cores and some memory. Each core usually runs one task at a time, and each task processes one partition. With 5 executors of 4 cores, 20 tasks run at once. If your stage has 200 tasks, they run in about 10 waves. This simple arithmetic explains much of Spark performance: more partitions than cores means waves, fewer means idle cores.

Executors also keep cached partitions and write shuffle files to local disk for other executors to fetch. This is why losing an executor can force earlier work to be repeated: its shuffle files are gone, unless an external shuffle service or similar feature keeps them.

**The cluster manager: the landlord**

Kubernetes, YARN or Spark Standalone gives your application resources and takes them back. It does not know anything about your tasks. The distinction matters when debugging: if the application waits with no executors, it is a resource problem for the cluster manager. If executors exist but tasks wait, it is a scheduling, locality or partition problem inside Spark.

**What happens when you submit a job**

1. The driver starts and creates a SparkSession
1. It asks the cluster manager for executors
1. Executors start and register with the driver
1. Your code builds a logical plan and nothing runs yet
1. An action triggers planning into jobs, stages and tasks
1. Tasks with their code are sent to executors
1. Executors read partitions, compute, and write shuffle or output files
1. The driver collects results or commit messages and finishes

**Sizing: a calculation you may be asked to do**

Take 10 nodes with 16 cores and 64 GB each. Leave 1 core and about 1 GB per node for the system. That leaves 15 cores and 63 GB. With 5 cores per executor you get 3 executors per node, or 30 in total, and one slot may be used for the driver. Memory per executor is about 21 GB including overhead, so perhaps 19 GB of heap. Why 5 cores? Very large executors suffer from long garbage collection and shared I/O limits. Very small ones waste overhead and cannot share broadcast data. Four or five is a common starting point, not a law. On managed or serverless platforms, some of this is decided for you.

**Failure and retry**

If a task fails, Spark tries it again, by default up to four times in total. Because partitions can be recomputed from their lineage, most failures are invisible. But retries mean your code may run more than once. Writing to an external system inside a task can therefore duplicate effects, unless the write is idempotent. Speculative execution, when enabled, deliberately runs a second copy of a slow task, with the same consequence.

**Client, cluster and local mode**

In client mode the driver runs where you submit, which is good for interactive work and bad when your laptop closes. In cluster mode it runs inside the cluster and survives your session. In local mode everything is one process. Local mode hides serialization, network and skew problems, so code that works locally can still fail in production.

**PySpark adds another process**

Your Python code controls the JVM. DataFrame expressions are executed in the JVM or native engine, so they cost almost the same from Python or Scala. But Python functions need Python worker processes beside each executor, and rows must be sent to them and back. That memory is outside the JVM heap, which explains some mysterious container kills.

**Waves of tasks**

```python
import math

executors, cores, tasks, seconds = 5, 4, 200, 6
slots = executors * cores
print(slots, math.ceil(tasks / slots), math.ceil(tasks / slots) * seconds)
```

**Output:** 20 slots, 10 waves and about 60 seconds, if all tasks were equal.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed cluster | EMR | Managed Service for Apache Spark (formerly Dataproc) |
| Serverless Spark | EMR Serverless, Glue | Managed Service for Apache Spark serverless |
| Kubernetes | EMR on EKS | Spark on GKE |

## Examples

**Setup for the examples in this section**

```python
from pyspark.sql import SparkSession, Window, functions as F

spark = (
    SparkSession.builder
    .appName("notes")
    .master("local[2]")
    .config("spark.sql.shuffle.partitions", "2")
    .config("spark.sql.session.timeZone", "UTC")
    .getOrCreate()
)
print(spark.range(5).count())
```

**Output:** 5. On a managed cluster, use its existing session and master settings.

**See how data is divided**

```python
df = spark.range(0, 8, numPartitions=4)
print(df.rdd.getNumPartitions(), df.rdd.glom().map(len).collect())
```

**Output:** 4 [2, 2, 2, 2]

**Submit an application (PowerShell)**

```text
spark-submit --master yarn --deploy-mode cluster --num-executors 4 --executor-cores 4 --executor-memory 8g job.py
```

**Estimate task slots**

```python
executors, cores, task_cpus = 4, 4, 1
print(executors * (cores // task_cpus))
```

**Output:** 16 tasks can run at once.

## Common Pitfalls

- Collecting a large dataset to the driver
- Hardcoding local master settings in deployable code
- Giving every executor too many cores
- Assuming the driver performs all the distributed work

## Interview Questions

**1. What does the driver do?**

It creates plans, schedules work and coordinates executors.

**2. What does an executor do?**

It runs tasks and stores shuffle or cached data.

**3. Client or cluster mode?**

Client mode keeps the driver with the submitter. Cluster mode runs it inside the cluster.

## Interview Answers in Depth

**Explain Spark's architecture.**

**Strong answer:** The driver runs the main program, builds the plan and schedules tasks. Executors are processes on worker nodes that run tasks, cache data and store shuffle output. A cluster manager such as Kubernetes or YARN allocates resources. An action creates jobs, jobs are divided into stages at shuffles, and stages contain one task per partition. Failed tasks are retried and lost partitions recomputed from lineage.

**Follow-up: what if the driver fails?** The application usually fails. Batch jobs are resubmitted, and streaming recovers from its checkpoint.

**Trap:** saying the driver processes data, or forgetting the cluster manager's limited role.

**How would you size executors?**

**Strong answer:** I start from the workload: data size, shuffles, memory per task. As a rule of thumb, about 4 to 5 cores per executor, leaving cores and memory for the system and overhead. Then I run it and look at the UI: spill, garbage collection, idle cores and skew. I change the number of partitions before adding memory, because partition size determines memory per task.

**Your job sits there with no progress. How do you diagnose it?**

**Strong answer:** I check whether executors exist. If not, it is resources, quotas or scheduling in the cluster manager. If they do, I look at the active stage: are tasks running, waiting or failing repeatedly? One running task suggests skew. Zero tasks with a busy driver suggests planning, listing many files or collecting. Then I read logs for the first error.

## Links

- Distributed Systems Basics
- Running Airflow and Spark on Kubernetes
