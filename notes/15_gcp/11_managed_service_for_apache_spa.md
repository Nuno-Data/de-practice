# Managed Service for Apache Spark (formerly Dataproc)

## Summary

The service runs Spark through **serverless deployments or clusters**. Choose from compatibility, startup, tuning and operating needs.

## Key Concepts

| Option | Good for |
|---|---|
| Serverless batch | Independent managed jobs |
| Serverless session | Interactive supported Spark |
| Cluster | Custom components or longer-lived work |
| Autoscaling | Changing cluster demand |
| Initialization action | Cluster customization |

- API, client and IAM names can still use Dataproc
- Use Cloud Storage for durable job inputs and outputs

## Deep Dive

**The main idea: clusters are temporary**

In Hadoop days a cluster lived for years, with data in HDFS. In the cloud data is in Cloud Storage or BigQuery, metadata in a managed catalog, and a cluster exists for one workload. Start, run, delete. It makes versions independent, cost visible and failures small. Say this first.

**Serverless or cluster?**

Serverless batch: submit code, no machines, autoscaling, pay for use, start within a minute or so. Cluster: special components (Hive, Trino, custom native libraries), long-lived interactive work, fine tuning, heavy constant use. Default to serverless and justify a cluster.

**Connectors**

Cloud Storage connector replaces HDFS: gs:// paths. Renames are copies for flat buckets, so use a table format or the committer recommended. BigQuery connector: reads through the Storage Read API, in parallel, with column and filter pushdown. Writing either direct (Storage Write API) or indirect (files, then a load job). Filter pushdown works for simple expressions: a UDF in the filter reads everything. Reading a view or query makes a temporary table and costs a query.

**Do not move data out of BigQuery without reason**

If the logic is SQL, run it in BigQuery. Reading 5 TB into Spark to join and write back has read cost, time and shuffle. Spark is for code, ML, formats, streaming and reuse.

**Sizing**

Like everywhere: task size 100 to 200 MB, cores, memory, spill. Secondary workers on spot for batch, no HDFS on them, at most about half of the workers for safety. Enhanced flexibility mode stores shuffle on primary workers so a lost spot does not repeat stages.

**Autoscaling policy**

Based on YARN pending memory. Set cooldown and graceful decommission, or running tasks die. For a short job fixed size is simpler.

**Lifecycle protection**

Max idle time and max age delete forgotten clusters. A cluster left for a month of 20 machines is a typical bill. With workflow templates or Airflow: create, run, delete with trigger rule all done so deletion occurs also after failure.

**Initialization actions**

Scripts run on every node at start. If they download from the internet, a failure of a mirror breaks production. Prefer a custom image or container with pinned versions.

**Security**

A service account per job, no external IPs (with Private Google Access), component gateway instead of open ports, encryption, personal authentication for shared clusters.

**History**

Persistent history server on Cloud Storage keeps Spark UI after deletion. Without it you cannot diagnose yesterday's failure. Simple and often forgotten.

**Migration from on-premises Hadoop**

Inventory, move data to Cloud Storage, metadata to a managed metastore or catalog, run jobs unchanged on clusters first, then modernize (Oozie to Airflow, Hive to BigQuery or Spark SQL), then delete. Lift, then improve, in that order.

**Forgotten cluster**

```python
nodes, hourly, hours_used_per_day = 20, 0.40, 3
always = nodes * hourly * 24 * 30
ephemeral = nodes * hourly * hours_used_per_day * 30
print(round(always), round(ephemeral), round(100 * (1 - ephemeral / always), 1))
```

**Output:** 5760 720 87.5. Illustrative price, with the percentage saved by deleting the cluster after use.

**Does the filter push down?**

```python
simple = {"=", ">", "<", ">=", "<=", "in", "is null", "and"}
def pushed(ops):
    return all(op in simple for op in ops)
print(pushed(["=", "and", ">="]), pushed(["=", "and", "python_udf"]))
```

**Output:** True False. A model of the rule: check the real scan node in the plan.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Cluster | EMR | Managed Service for Apache Spark clusters |
| Serverless | EMR Serverless, Glue | Managed Service for Apache Spark serverless |
| Storage | S3 | Cloud Storage |

## Examples

**Python: choose a deployment**

```python
def choose(custom_service, short_job):
    return "cluster" if custom_service else "serverless batch" if short_job else "compare both"

print(choose(False, True), choose(True, False))
```

**Output:** serverless batch cluster

**Python: estimate parallel waves**

```python
import math

partitions, slots, seconds = 400, 40, 20
print(math.ceil(partitions / slots) * seconds)
```

**Output:** 200 seconds with perfectly equal tasks and no overhead

**Python: preserve cluster independence**

```python
paths = {"input": "gs://bucket/raw/", "output": "gs://bucket/clean/"}
print(all(path.startswith("gs://") for path in paths.values()))
```

**Output:** True

**Submit serverless PySpark**

```text
gcloud dataproc batches submit pyspark gs://my-bucket/jobs/clean.py --region=europe-west1 --deps-bucket=gs://my-bucket
```

**Spark BigQuery connector**

```text
orders = spark.read.format("bigquery").load("project.sales.orders")
orders.groupBy("city").sum("total").show()
```

## Common Pitfalls

- Keeping data only on cluster disks
- Creating a permanent cluster for every small job
- Installing incompatible connectors

## Interview Questions

**1. Serverless or cluster?**

Serverless reduces operations. Clusters offer more customization and control.

**2. Why can commands still say dataproc?**

The product was renamed while APIs and CLI names remained.

**3. How do you make a job restartable?**

Use durable inputs, idempotent outputs and external state.

## Interview Answers in Depth

**Serverless Spark or a cluster on GCP?**

**Strong answer:** Serverless for independent batches with standard needs. A cluster for special components, steady heavy load or tuning. Ephemeral, with data in Cloud Storage and history persisted. I compare price and start time with a real job.

**Follow-up: what about constant streaming?** A long-lived job on a managed cluster, or Dataflow, with recovery tested.

**How do you migrate Hadoop to GCP?**

**Strong answer:** Data and metadata first, then jobs with minimal changes on ephemeral clusters, validation by counts and sums, orchestration, then modernization by value. Security mapped from Kerberos and Ranger to IAM and policies.

**Trap:** rebuilding a permanent cluster with HDFS.

**Reading BigQuery from Spark is slow. Why?**

**Strong answer:** Too many columns, filters not pushed, views materialized, few read streams, different region, or skew after. I read the plan, filter in SQL first, or do the work in BigQuery.

## Links

- Architecture: Driver, Executors, Cluster Manager
- Memory Management and Tuning
