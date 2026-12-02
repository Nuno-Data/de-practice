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

## Links

- Distributed Systems Basics
- Running Airflow and Spark on Kubernetes
