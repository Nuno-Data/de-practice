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

## Links

- Architecture: Driver, Executors, Cluster Manager
- Memory Management and Tuning
